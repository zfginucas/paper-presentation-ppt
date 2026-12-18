#!/usr/bin/env python3
"""Objective programmatic Tier-A auditor and contact-sheet renderer for PPTX + PDF decks."""

import argparse
import glob
import json
import math
import os
import re
import sys
from xml.etree import ElementTree as ET

import fitz
from PIL import Image, ImageDraw
from pptx import Presentation

CJK_RE = re.compile(r"[\u4e00-\u9fff]")
FORBIDDEN_PATTERNS = [
    r"【\s*做了什么\s*】",
    r"【\s*核心结论\s*】",
    r"【\s*实验\s*】",
    r"【\s*结论\s*】",
    r"考[“\"「]",
]
SUPP_TITLE_RE = re.compile(r"(Fig\.?\s*S\d+|Figure\s*S\d+|Extended\s+Data|补充图|附图)", re.IGNORECASE)
A_NS = "{http://schemas.openxmlformats.org/drawingml/2006/main}"


def cjk_width_units(text):
    units = 0.0
    for ch in text.strip():
        units += 1.0 if ord(ch) > 127 else 0.55
    return units


def audit_run(run_dir, render_sheet=True):
    pptx_path = os.path.join(run_dir, "presentation.pptx")
    pdf_path = os.path.join(run_dir, "presentation.pdf")

    # Fallback: check if harness saved under a different filename; prefer matching pptx stem for pdf
    if not os.path.exists(pptx_path):
        cands = [p for p in glob.glob(os.path.join(run_dir, "*.pptx")) if not os.path.basename(p).startswith("~$")]
        if cands:
            pptx_path = cands[0]
    if not os.path.exists(pdf_path):
        stem_pdf = os.path.splitext(pptx_path)[0] + ".pdf" if os.path.exists(pptx_path) else ""
        if stem_pdf and os.path.exists(stem_pdf):
            pdf_path = stem_pdf
        else:
            cands = [p for p in glob.glob(os.path.join(run_dir, "*.pdf")) if os.path.basename(p).lower() != "source.pdf"]
            if cands:
                pdf_path = cands[0]

    res = {
        "run_dir": run_dir,
        "pptx_file": os.path.basename(pptx_path) if os.path.exists(pptx_path) else None,
        "pdf_file": os.path.basename(pdf_path) if os.path.exists(pdf_path) else None,
        "pptx_exists": os.path.exists(pptx_path),
        "pdf_exists": os.path.exists(pdf_path),
        "pptx_size_kb": round(os.path.getsize(pptx_path) / 1024, 1) if os.path.exists(pptx_path) else 0,
        "pdf_size_kb": round(os.path.getsize(pdf_path) / 1024, 1) if os.path.exists(pdf_path) else 0,
        "pptx_slides": 0,
        "pdf_pages": 0,
        "slide_count_synced": False,
        "slide_count_in_range": False,
        "aspect_16_9": False,
        "clean_delivery_dir": True,
        "stray_root_files": [],
        "cjk_runs_total": 0,
        "cjk_runs_with_ea": 0,
        "cjk_ea_font_ratio": 0.0,
        "forbidden_label_hits": 0,
        "supplemental_fig_hits": 0,
        "long_titles": [],
        "all_bold_long_body_paras": 0,
        "bullet_colon_paras": 0,
        "bullet_bold_leadin_only_paras": 0,
        "bullet_leadin_ratio": None,
        "total_images": 0,
        "slides_with_images": 0,
        "text_box_overlaps": 0,
        "hard_gates": {},
        "hard_gate_score": 0,
        "hard_gate_max": 10,
        "hard_pass": False,
    }

    # Check delivery dir cleanliness
    allowed_root = {"source.pdf", "presentation.pptx", "presentation.pdf", "run_meta.json", "_work"}
    if res["pptx_file"]:
        allowed_root.add(res["pptx_file"])
    if res["pdf_file"]:
        allowed_root.add(res["pdf_file"])
    stray = []
    if os.path.isdir(run_dir):
        for entry in os.listdir(run_dir):
            if entry not in allowed_root and not entry.startswith(".") and not entry.startswith("~$"):
                stray.append(entry)
    res["stray_root_files"] = stray
    res["clean_delivery_dir"] = (len(stray) == 0)

    # Audit PDF
    if res["pdf_exists"]:
        try:
            doc = fitz.open(pdf_path)
            res["pdf_pages"] = len(doc)
            if render_sheet and len(doc) > 0:
                render_contact_sheet(doc, os.path.join(run_dir, "_work", "contact_sheet.png"))
            doc.close()
        except Exception as e:
            res["pdf_error"] = str(e)

    # Audit PPTX
    if res["pptx_exists"]:
        try:
            prs = Presentation(pptx_path)
            res["pptx_slides"] = len(prs.slides)
            w_in = prs.slide_width / 914400.0
            h_in = prs.slide_height / 914400.0
            res["aspect_16_9"] = abs((w_in / max(h_in, 0.01)) - (16.0 / 9.0)) < 0.04

            for si, slide in enumerate(prs.slides, 1):
                slide_has_img = False
                title_candidates = []
                text_boxes = []

                for sh in slide.shapes:
                    # Picture check
                    if sh.shape_type == 13:  # PICTURE
                        res["total_images"] += 1
                        slide_has_img = True

                    if not sh.has_text_frame:
                        continue
                    tf = sh.text_frame
                    full_txt = tf.text.strip()
                    if not full_txt:
                        continue

                    left_in = sh.left / 914400.0
                    top_in = sh.top / 914400.0
                    width_in = sh.width / 914400.0
                    height_in = sh.height / 914400.0

                    # Track non-tiny textboxes (skip header/footer/decor) for overlap heuristic
                    if top_in > 0.80 and top_in < 7.05 and width_in > 0.8 and height_in > 0.35 and sh.shape_type == 17:
                        text_boxes.append((left_in, top_in, left_in + width_in, top_in + height_in))

                    # Check forbidden phrases & supplemental fig mentions
                    for pat in FORBIDDEN_PATTERNS:
                        res["forbidden_label_hits"] += len(re.findall(pat, full_txt))
                    if SUPP_TITLE_RE.search(full_txt) and top_in < 1.2:
                        res["supplemental_fig_hits"] += 1

                    # Inspect runs & paragraphs
                    max_pt = 0.0
                    for p in tf.paragraphs:
                        ptxt = p.text.strip()
                        if not ptxt:
                            continue
                        runs = [r for r in p.runs if r.text]
                        nonspace_chars = 0
                        bold_chars = 0
                        para_max_pt = 0.0

                        for r in runs:
                            rtxt = r.text
                            sz = r.font.size.pt if r.font.size else 11.0
                            para_max_pt = max(para_max_pt, sz)
                            max_pt = max(max_pt, sz)

                            if CJK_RE.search(rtxt):
                                res["cjk_runs_total"] += 1
                                rPr = r._r.find(f"{A_NS}rPr")
                                has_ea = False
                                if rPr is not None:
                                    ea = rPr.find(f"{A_NS}ea")
                                    if ea is not None and ea.get("typeface"):
                                        has_ea = True
                                if has_ea:
                                    res["cjk_runs_with_ea"] += 1

                            ns = len(rtxt.strip())
                            nonspace_chars += ns
                            if r.font.bold:
                                bold_chars += ns

                        # Detect all-bold long body/bullet paragraphs (exclude cover, top hero banner, bottom resource bar)
                        if si > 1 and top_in > 1.85 and top_in < 6.05 and para_max_pt < 13.5 and nonspace_chars >= 45:
                            if bold_chars / max(nonspace_chars, 1) > 0.90:
                                res["all_bold_long_body_paras"] += 1

                        # Check bullet bold lead-in only pattern
                        if si > 1 and ("：" in ptxt) and (ptxt.startswith("▸") or ptxt.startswith("•") or ptxt.startswith("- ")):
                            res["bullet_colon_paras"] += 1
                            lead, rest = ptxt.split("：", 1)
                            if len(rest.strip()) >= 8:
                                # Find whether rest characters are mostly non-bold and lead is bold
                                lead_bold, rest_nonbold = _check_leadin_split(runs)
                                if lead_bold and rest_nonbold:
                                    res["bullet_bold_leadin_only_paras"] += 1

                    if si > 1 and top_in < 0.85 and max_pt >= 15.0:
                        title_candidates.append((max_pt, width_in, full_txt.replace("\n", " ")))

                if slide_has_img:
                    res["slides_with_images"] += 1

                if title_candidates:
                    title_candidates.sort(key=lambda x: -x[0])
                    t_pt, t_w, t_txt = title_candidates[0]
                    # Approx chars per line for Chinese at t_pt inside t_w inches
                    est_cpl = (t_w * 72.0) / max(t_pt * 1.04, 1.0)
                    if cjk_width_units(t_txt) > est_cpl * 1.08 or "\n" in t_txt:
                        res["long_titles"].append({"slide": si, "title": t_txt, "width_units": round(cjk_width_units(t_txt), 1), "est_cpl": round(est_cpl, 1)})

                # Pairwise textbox overlap check
                for i in range(len(text_boxes)):
                    for j in range(i + 1, len(text_boxes)):
                        ax1, ay1, ax2, ay2 = text_boxes[i]
                        bx1, by1, bx2, by2 = text_boxes[j]
                        ix = max(0.0, min(ax2, bx2) - max(ax1, bx1))
                        iy = max(0.0, min(ay2, by2) - max(ay1, by1))
                        inter = ix * iy
                        min_area = min((ax2 - ax1) * (ay2 - ay1), (bx2 - bx1) * (by2 - by1))
                        if min_area > 0 and (inter / min_area) > 0.20:
                            res["text_box_overlaps"] += 1
        except Exception as e:
            res["pptx_error"] = str(e)

    res["slide_count_synced"] = (res["pptx_slides"] > 0 and res["pptx_slides"] == res["pdf_pages"])
    res["slide_count_in_range"] = (10 <= res["pptx_slides"] <= 14)
    res["cjk_ea_font_ratio"] = round(res["cjk_runs_with_ea"] / max(res["cjk_runs_total"], 1), 3)
    if res["bullet_colon_paras"] > 0:
        res["bullet_leadin_ratio"] = round(res["bullet_bold_leadin_only_paras"] / res["bullet_colon_paras"], 3)

    # 10 Objective Hard Gates (1 point each -> /10)
    gates = {
        "G1_both_files_exist": res["pptx_exists"] and res["pdf_exists"] and res["pdf_size_kb"] > 50,
        "G2_slide_count_synced": res["slide_count_synced"],
        "G3_slide_count_10_14": res["slide_count_in_range"],
        "G4_aspect_16_9": res["aspect_16_9"],
        "G5_clean_delivery_dir": res["clean_delivery_dir"],
        "G6_cjk_ea_font_ge_90pct": res["cjk_ea_font_ratio"] >= 0.90,
        "G7_zero_forbidden_labels": res["forbidden_label_hits"] == 0,
        "G8_zero_supp_fig_slides": res["supplemental_fig_hits"] == 0,
        "G9_single_line_titles": len(res["long_titles"]) == 0,
        "G10_no_allbold_body_and_rich_visuals": (res["all_bold_long_body_paras"] == 0) and (res["slides_with_images"] >= max(6, res["pptx_slides"] - 3)),
    }
    res["hard_gates"] = gates
    res["hard_gate_score"] = sum(1 for v in gates.values() if v)
    res["hard_gate_max"] = len(gates)
    res["hard_pass"] = all(gates.values())
    return res


def _check_leadin_split(runs):
    seen_colon = False
    lead_chars = 0
    lead_bold_chars = 0
    rest_chars = 0
    rest_nonbold_chars = 0
    for r in runs:
        t = r.text
        b = bool(r.font.bold)
        if not seen_colon and "：" in t:
            pre, post = t.split("：", 1)
            pre_clean = pre.replace("▸", "").replace("•", "").strip()
            lead_chars += len(pre_clean)
            if b:
                lead_bold_chars += len(pre_clean)
            rest_clean = post.strip()
            rest_chars += len(rest_clean)
            if not b:
                rest_nonbold_chars += len(rest_clean)
            seen_colon = True
        elif not seen_colon:
            c = t.replace("▸", "").replace("•", "").strip()
            lead_chars += len(c)
            if b:
                lead_bold_chars += len(c)
        else:
            c = t.strip()
            rest_chars += len(c)
            if not b:
                rest_nonbold_chars += len(c)
    lead_ok = (lead_chars > 0 and lead_bold_chars / lead_chars >= 0.8)
    rest_ok = (rest_chars > 0 and rest_nonbold_chars / rest_chars >= 0.8)
    return lead_ok, rest_ok


def render_contact_sheet(doc, out_png, cols=4, thumb_w=480):
    os.makedirs(os.path.dirname(out_png), exist_ok=True)
    n = len(doc)
    rows = math.ceil(n / cols)
    thumbs = []
    for i in range(n):
        pix = doc[i].get_pixmap(dpi=96)
        im = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
        tw = thumb_w
        th = int(tw * im.height / max(im.width, 1))
        im = im.resize((tw, th), Image.LANCZOS)
        thumbs.append(im)
    if not thumbs:
        return
    tw, th = thumbs[0].size
    pad = 14
    canvas = Image.new("RGB", (cols * tw + (cols + 1) * pad, rows * th + (rows + 1) * pad), (242, 245, 249))
    draw = ImageDraw.Draw(canvas)
    for idx, im in enumerate(thumbs):
        r, c = divmod(idx, cols)
        x = pad + c * (tw + pad)
        y = pad + r * (th + pad)
        canvas.paste(im, (x, y))
        draw.rectangle([x - 1, y - 1, x + tw, y + th], outline=(190, 200, 215), width=2)
    canvas.save(out_png)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("run_dir")
    ap.add_argument("--no-sheet", action="store_true")
    args = ap.parse_args()
    out = audit_run(os.path.abspath(args.run_dir), render_sheet=not args.no_sheet)
    print(json.dumps(out, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
