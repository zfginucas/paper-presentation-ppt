#!/usr/bin/env python3
"""Lock-safe PPTX -> PDF export and 150 DPI QA slide renderer.

Uses Microsoft PowerPoint COM on Windows (with a cross-process temp lockfile so
concurrent agents never collide on POWERPNT.EXE), falling back to LibreOffice
soffice on Linux/macOS or systems without PowerPoint.
"""

import os
import shutil
import subprocess
import sys
import tempfile
import time


def acquire_lock(lock_path, timeout_sec=180):
    deadline = time.time() + timeout_sec
    while True:
        try:
            fd = os.open(lock_path, os.O_CREAT | os.O_EXCL | os.O_RDWR)
            os.write(fd, f"{os.getpid()} {time.time()}\n".encode("utf-8"))
            return fd
        except FileExistsError:
            # Break stale locks older than 5 minutes
            try:
                if time.time() - os.path.getmtime(lock_path) > 300:
                    os.remove(lock_path)
                    continue
            except OSError:
                pass
            if time.time() > deadline:
                raise TimeoutError(f"Timed out waiting for export lock: {lock_path}")
            time.sleep(1.5)


def release_lock(fd, lock_path):
    try:
        os.close(fd)
    except OSError:
        pass
    try:
        os.remove(lock_path)
    except OSError:
        pass


def export_via_powerpoint(pptx_path, pdf_out):
    import comtypes
    import comtypes.client

    comtypes.CoInitialize()
    pp = None
    created = False
    was_open = False
    try:
        try:
            pp = comtypes.client.GetActiveObject("PowerPoint.Application")
            for pres in pp.Presentations:
                if os.path.normcase(os.path.abspath(pres.FullName)) == os.path.normcase(pptx_path):
                    was_open = True
                    break
        except Exception:
            pp = None

        if pp is None:
            pp = comtypes.client.CreateObject("PowerPoint.Application")
            pp.Visible = 1
            created = True

        deck = pp.Presentations.Open(pptx_path, ReadOnly=True, WithWindow=False)
        try:
            deck.SaveAs(pdf_out, 32)  # 32 = ppSaveAsPDF
        finally:
            if not was_open:
                deck.Close()
    finally:
        if created and pp is not None:
            try:
                pp.Quit()
            except Exception:
                pass
        comtypes.CoUninitialize()


def export_via_libreoffice(pptx_path, pdf_out):
    soffice = shutil.which("soffice") or shutil.which("libreoffice")
    if not soffice:
        raise RuntimeError("Neither PowerPoint COM nor LibreOffice soffice is available.")
    out_dir = os.path.dirname(pdf_out)
    subprocess.run(
        [soffice, "--headless", "--convert-to", "pdf", "--outdir", out_dir, pptx_path],
        check=True,
    )
    generated = os.path.join(out_dir, os.path.splitext(os.path.basename(pptx_path))[0] + ".pdf")
    if os.path.normcase(os.path.abspath(generated)) != os.path.normcase(os.path.abspath(pdf_out)):
        shutil.move(generated, pdf_out)


def render_qa(pdf_out, qa_dir, dpi=150):
    import fitz

    os.makedirs(qa_dir, exist_ok=True)
    doc = fitz.open(pdf_out)
    n = len(doc)
    for i in range(n):
        out_png = os.path.join(qa_dir, f"slide_{i + 1:02d}.png")
        doc[i].get_pixmap(dpi=dpi).save(out_png)
    doc.close()
    return n


def main():
    if len(sys.argv) < 3:
        print("Usage: export_pdf_and_qa.py <input.pptx> <output.pdf> [qa_dir] [dpi]")
        sys.exit(2)

    pptx_path = os.path.abspath(sys.argv[1])
    pdf_out = os.path.abspath(sys.argv[2])
    qa_dir = os.path.abspath(sys.argv[3]) if len(sys.argv) >= 4 else None
    dpi = int(sys.argv[4]) if len(sys.argv) >= 5 else 150

    if not os.path.exists(pptx_path):
        raise FileNotFoundError(f"PPTX not found: {pptx_path}")
    os.makedirs(os.path.dirname(pdf_out), exist_ok=True)

    lock_path = os.path.join(tempfile.gettempdir(), "paper_ppt_com_export.lock")
    fd = acquire_lock(lock_path)
    try:
        if sys.platform == "win32":
            try:
                export_via_powerpoint(pptx_path, pdf_out)
                backend = "PowerPoint COM"
            except Exception as e:
                print(f"PowerPoint COM failed ({e}); trying LibreOffice fallback...", file=sys.stderr)
                export_via_libreoffice(pptx_path, pdf_out)
                backend = "LibreOffice"
        else:
            export_via_libreoffice(pptx_path, pdf_out)
            backend = "LibreOffice"
    finally:
        release_lock(fd, lock_path)

    size_mb = os.path.getsize(pdf_out) / (1024 * 1024)
    if qa_dir:
        n_pages = render_qa(pdf_out, qa_dir, dpi=dpi)
        print(f"Exported {n_pages}-slide PDF ({size_mb:.2f} MB) via {backend} -> {pdf_out}; QA PNGs -> {qa_dir}")
    else:
        print(f"Exported PDF ({size_mb:.2f} MB) via {backend} -> {pdf_out}")


if __name__ == "__main__":
    main()
