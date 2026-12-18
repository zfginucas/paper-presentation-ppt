#!/usr/bin/env python3
"""Run deterministic Tier-A programmatic audit across all 24 benchmark runs and save CSV/JSON."""

import csv
import json
import os
import sys

BENCH_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(BENCH_ROOT, "eval"))
from audit_deck import audit_run  # noqa: E402

HARNESSES = ["agy", "codex", "claude"]
CONDITIONS = ["no_skill", "with_skill"]


def main():
    papers = json.load(open(os.path.join(BENCH_ROOT, "papers.json"), encoding="utf-8"))
    results_dir = os.path.join(BENCH_ROOT, "results")
    os.makedirs(results_dir, exist_ok=True)

    rows = []
    for p in papers:
        pid = p["id"]
        for h in HARNESSES:
            for c in CONDITIONS:
                run_dir = os.path.join(BENCH_ROOT, "runs", pid, f"{h}__{c}")
                meta_path = os.path.join(run_dir, "run_meta.json")
                meta = json.load(open(meta_path, encoding="utf-8")) if os.path.exists(meta_path) else {}
                aud = audit_run(run_dir, render_sheet=True)
                rec = {
                    "paper_id": pid,
                    "paper_short": p["short_name"],
                    "domain": p["domain"],
                    "venue": p["venue"],
                    "harness": h,
                    "model": meta.get("model", h),
                    "condition": c,
                    "status": meta.get("status", "unknown"),
                    "elapsed_sec": meta.get("elapsed_sec", None),
                    "pptx_slides": aud["pptx_slides"],
                    "pdf_pages": aud["pdf_pages"],
                    "slide_count_synced": aud["slide_count_synced"],
                    "slide_count_in_range": aud["slide_count_in_range"],
                    "aspect_16_9": aud["aspect_16_9"],
                    "clean_delivery_dir": aud["clean_delivery_dir"],
                    "cjk_ea_font_ratio": aud["cjk_ea_font_ratio"],
                    "forbidden_label_hits": aud["forbidden_label_hits"],
                    "supplemental_fig_hits": aud["supplemental_fig_hits"],
                    "long_titles_count": len(aud["long_titles"]),
                    "all_bold_long_body_paras": aud["all_bold_long_body_paras"],
                    "bullet_colon_paras": aud["bullet_colon_paras"],
                    "bullet_leadin_ratio": aud["bullet_leadin_ratio"],
                    "total_images": aud["total_images"],
                    "slides_with_images": aud["slides_with_images"],
                    "img_slide_ratio": round(aud["slides_with_images"] / max(aud["pptx_slides"], 1), 3),
                    "text_box_overlaps": aud["text_box_overlaps"],
                    "hard_gate_score": aud["hard_gate_score"],
                    "hard_gate_max": aud["hard_gate_max"],
                    "hard_pass": aud["hard_pass"],
                    "hard_gates": aud["hard_gates"],
                    "pptx_size_kb": aud["pptx_size_kb"],
                    "pdf_size_kb": aud["pdf_size_kb"],
                }
                rows.append(rec)

    out_json = os.path.join(results_dir, "audit_summary.json")
    with open(out_json, "w", encoding="utf-8") as f:
        json.dump(rows, f, indent=2, ensure_ascii=False)

    out_csv = os.path.join(results_dir, "audit_summary.csv")
    flat_keys = [k for k in rows[0].keys() if k != "hard_gates"]
    with open(out_csv, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=flat_keys)
        w.writeheader()
        for r in rows:
            w.writerow({k: r[k] for k in flat_keys})

    print(f"Audited {len(rows)} runs -> {out_json}")
    print(f"{'Paper':<14} {'Harn':<6} {'Cond':<10} {'Sld':>3} {'ImgSld':>6} {'EA%':>5} {'Lead%':>6} {'AllB':>4} {'Ov':>2} {'Gate':>5} {'Time':>6}")
    print("-" * 82)
    for r in rows:
        lead = f"{r['bullet_leadin_ratio']*100:5.1f}" if r["bullet_leadin_ratio"] is not None else "  n/a"
        tstr = f"{r['elapsed_sec']:5.0f}s" if r["elapsed_sec"] is not None else "  n/a"
        print(
            f"{r['paper_id']:<14} {r['harness']:<6} {r['condition']:<10} "
            f"{r['pptx_slides']:>3} {r['slides_with_images']:>3}/{r['pptx_slides']:<2} "
            f"{r['cjk_ea_font_ratio']*100:5.0f} {lead:>6} {r['all_bold_long_body_paras']:>4} "
            f"{r['text_box_overlaps']:>2} {r['hard_gate_score']:>2}/10 {tstr:>6}"
        )


if __name__ == "__main__":
    main()
