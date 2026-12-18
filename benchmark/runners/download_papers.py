#!/usr/bin/env python3
"""Download and verify the 4 cross-domain open-access arXiv benchmark papers."""

import json
import os
import re
import urllib.request
import fitz

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAPERS_JSON = os.path.join(ROOT, "papers.json")
PAPERS_DIR = os.path.join(ROOT, "papers")
os.makedirs(PAPERS_DIR, exist_ok=True)


def download_pdf(url, dst):
    if os.path.exists(dst) and os.path.getsize(dst) > 50_000:
        return
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (paper-ppt-benchmark)"})
    for proxy in [None, "http://127.0.0.1:7890"]:
        try:
            if proxy:
                opener = urllib.request.build_opener(urllib.request.ProxyHandler({"http": proxy, "https": proxy}))
            else:
                opener = urllib.request.build_opener()
            with opener.open(req, timeout=60) as resp:
                data = resp.read()
            if data[:4] == b"%PDF":
                with open(dst, "wb") as f:
                    f.write(data)
                return
        except Exception as e:
            print(f"  Attempt (proxy={proxy}) failed for {url}: {e}")
    raise RuntimeError(f"Failed to download valid PDF from {url}")


def main():
    papers = json.load(open(PAPERS_JSON, encoding="utf-8"))
    for p in papers:
        dst = os.path.join(PAPERS_DIR, p["filename"])
        print(f"Downloading {p['id']} ({p['arxiv_id']})...")
        download_pdf(p["pdf_url"], dst)
        doc = fitz.open(dst)
        figs = sorted(set(
            int(m.group(1))
            for pg in doc
            for m in re.finditer(r"Figure\s+(\d+)[\.:]", pg.get_text())
        ))
        first_title = " ".join(doc[0].get_text().splitlines()[:4])
        print(f"  OK: {len(doc)} pages, {os.path.getsize(dst)/1024/1024:.2f} MB, main Figs={figs[:10]}")
        print(f"  Head: {first_title[:120]}")
        doc.close()


if __name__ == "__main__":
    main()
