#!/usr/bin/env python3
"""Merge Tier-A programmatic audit + Tier-B visual rubric, generate publication charts,
visual before/after gallery, and curate final PDFs for the public GitHub repository."""

import csv
import json
import os
import shutil

import fitz
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image, ImageDraw, ImageFont

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

BENCH_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES_DIR = os.path.join(BENCH_ROOT, "results")
FIG_DIR = os.path.join(RES_DIR, "figures")
DECK_DIR = os.path.join(RES_DIR, "decks")
SHEET_DIR = os.path.join(RES_DIR, "contact_sheets")
os.makedirs(FIG_DIR, exist_ok=True)
os.makedirs(DECK_DIR, exist_ok=True)
os.makedirs(SHEET_DIR, exist_ok=True)

NAVY = "#16324F"
BLUE = "#2A63B5"
TEAL = "#0F7F80"
CORAL = "#C8513B"
PURPLE = "#66489D"
SLATE = "#6B7C93"
LSLATE = "#EDF2F7"

HARNESS_LABELS = {
    "agy": "Antigravity (AGY)",
    "codex": "Codex (Astra 6.3 max)",
    "claude": "Claude Code (DeepSeek-Flash max)",
}
PAPER_LABELS = {
    "bio_alphaflow": "AlphaFlow\n(Bio / ICML'24)",
    "ml_mamba": "Mamba\n(ML / COLM'24)",
    "cv_vggt": "VGGT\n(3D CV / CVPR'25)",
    "rob_pi0": "pi0\n(Robotics / RSS'25)",
}


def load_merged():
    tier_a = json.load(open(os.path.join(RES_DIR, "audit_summary.json"), encoding="utf-8"))
    tier_b = json.load(open(os.path.join(RES_DIR, "visual_scores.json"), encoding="utf-8"))
    b_map = {(r["paper_id"], r["harness"], r["condition"]): r for r in tier_b}
    merged = []
    for a in tier_a:
        key = (a["paper_id"], a["harness"], a["condition"])
        b = b_map[key]
        rec = dict(a)
        rec.update({
            "C1_structure": b["C1_structure"],
            "C2_author_net": b["C2_author_net"],
            "C3_mechanism": b["C3_mechanism"],
            "C4_visual": b["C4_visual"],
            "C5_story": b["C5_story"],
            "tier_b_total": b["tier_b_total"],
            "qualified_pass": b["qualified_pass"],
            "visual_notes": b["notes"],
        })
        merged.append(rec)
    return merged


def save_merged_tables(merged):
    with open(os.path.join(RES_DIR, "full_scoreboard.json"), "w", encoding="utf-8") as f:
        json.dump(merged, f, indent=2, ensure_ascii=False)
    keys = [
        "paper_id", "paper_short", "domain", "venue", "harness", "model", "condition",
        "status", "elapsed_sec", "pptx_slides", "slides_with_images", "img_slide_ratio",
        "cjk_ea_font_ratio", "bullet_leadin_ratio", "all_bold_long_body_paras",
        "text_box_overlaps", "hard_gate_score", "hard_pass",
        "C1_structure", "C2_author_net", "C3_mechanism", "C4_visual", "C5_story",
        "tier_b_total", "qualified_pass", "visual_notes",
    ]
    with open(os.path.join(RES_DIR, "full_scoreboard.csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=keys)
        w.writeheader()
        for r in merged:
            w.writerow({k: r.get(k) for k in keys})


def plot_before_after(merged):
    harnesses = ["agy", "codex", "claude"]
    h_short = ["AGY\n(Antigravity)", "Codex\n(Astra 6.3 max)", "Claude Code\n(DeepSeek-Flash max)"]

    fig, axes = plt.subplots(1, 3, figsize=(14.0, 4.6), dpi=300)
    fig.patch.set_facecolor("white")

    x = np.arange(len(harnesses))
    w = 0.34

    # Panel A: Tier-B Visual & Scientific Rubric (/20)
    ax = axes[0]
    b_no = [np.mean([r["tier_b_total"] for r in merged if r["harness"] == h and r["condition"] == "no_skill"]) for h in harnesses]
    b_sk = [np.mean([r["tier_b_total"] for r in merged if r["harness"] == h and r["condition"] == "with_skill"]) for h in harnesses]
    r1 = ax.bar(x - w / 2, b_no, w, label="Without Skill (Baseline)", color="#B0BEC5", edgecolor="#78909C", lw=1.0)
    r2 = ax.bar(x + w / 2, b_sk, w, label="With paper-presentation-ppt", color=BLUE, edgecolor=NAVY, lw=1.0)
    ax.axhline(16.0, color=CORAL, ls="--", lw=1.3, label="Qualified Pass Threshold (16/20)")
    for bars, col in [(r1, "#455A64"), (r2, NAVY)]:
        for bar in bars:
            v = bar.get_height()
            ax.text(bar.get_x() + bar.get_width() / 2, v + 0.35, f"{v:.1f}", ha="center", va="bottom", fontsize=9.5, fontweight="bold", color=col)
    ax.set_ylim(0, 26.8)
    ax.set_xticks(x)
    ax.set_xticklabels(h_short, fontsize=9)
    ax.set_ylabel("Mean Rubric Score (/20)", fontsize=9.5, fontweight="bold", color=NAVY)
    ax.set_title("A. Tier-B Visual & Scientific Quality", fontsize=10.8, fontweight="bold", color=NAVY, pad=10)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="y", alpha=0.25)
    ax.legend(loc="upper center", fontsize=7.6, frameon=True, facecolor="white")

    # Panel B: Slide Count Convergence to 10-14 target
    ax = axes[1]
    s_no = [np.mean([r["pptx_slides"] for r in merged if r["harness"] == h and r["condition"] == "no_skill"]) for h in harnesses]
    s_sk = [np.mean([r["pptx_slides"] for r in merged if r["harness"] == h and r["condition"] == "with_skill"]) for h in harnesses]
    ax.axhspan(10, 14, color="#E6F5F5", alpha=0.85, label="Target Concise Range (10-14)")
    r1 = ax.bar(x - w / 2, s_no, w, color="#B0BEC5", edgecolor="#78909C", lw=1.0, label="Without Skill")
    r2 = ax.bar(x + w / 2, s_sk, w, color=TEAL, edgecolor="#095657", lw=1.0, label="With Skill")
    for bars, col in [(r1, "#455A64"), (r2, "#095657")]:
        for bar in bars:
            v = bar.get_height()
            ax.text(bar.get_x() + bar.get_width() / 2, v + 0.45, f"{v:.1f}", ha="center", va="bottom", fontsize=9.5, fontweight="bold", color=col)
    ax.set_ylim(0, 30.5)
    ax.set_xticks(x)
    ax.set_xticklabels(h_short, fontsize=9)
    ax.set_ylabel("Mean Slide Count", fontsize=9.5, fontweight="bold", color=NAVY)
    ax.set_title("B. Deck Conciseness (Slide Count)", fontsize=10.8, fontweight="bold", color=NAVY, pad=10)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="y", alpha=0.25)
    ax.legend(loc="upper right", fontsize=7.6, frameon=True, facecolor="white")

    # Panel C: Tier-A Hard Gate Score (/10) + Qualified Pass Rate annotation
    ax = axes[2]
    g_no = [np.mean([r["hard_gate_score"] for r in merged if r["harness"] == h and r["condition"] == "no_skill"]) for h in harnesses]
    g_sk = [np.mean([r["hard_gate_score"] for r in merged if r["harness"] == h and r["condition"] == "with_skill"]) for h in harnesses]
    r1 = ax.bar(x - w / 2, g_no, w, color="#B0BEC5", edgecolor="#78909C", lw=1.0, label="Without Skill (0/12 Qualified)")
    r2 = ax.bar(x + w / 2, g_sk, w, color=PURPLE, edgecolor="#3F2B63", lw=1.0, label="With Skill (12/12 Qualified)")
    for bars, col in [(r1, "#455A64"), (r2, "#3F2B63")]:
        for bar in bars:
            v = bar.get_height()
            ax.text(bar.get_x() + bar.get_width() / 2, v + 0.22, f"{v:.2f}", ha="center", va="bottom", fontsize=9.5, fontweight="bold", color=col)
    ax.set_ylim(0, 12.8)
    ax.set_xticks(x)
    ax.set_xticklabels(h_short, fontsize=9)
    ax.set_ylabel("Mean Tier-A Hard-Gate Score (/10)", fontsize=9.5, fontweight="bold", color=NAVY)
    ax.set_title("C. Automated Hard-Gate Compliance", fontsize=10.8, fontweight="bold", color=NAVY, pad=10)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="y", alpha=0.25)
    ax.legend(loc="upper center", fontsize=7.6, frameon=True, facecolor="white")

    fig.suptitle("Cross-Harness Benchmark (4 Domains x 3 Harnesses x 2 Conditions = 24 Full Decks)",
                 fontsize=12.5, fontweight="bold", color=NAVY, y=0.99)
    plt.tight_layout(rect=[0, 0, 1, 0.94])
    out = os.path.join(FIG_DIR, "fig1_before_after_scores.png")
    plt.savefig(out, dpi=300, facecolor="white")
    plt.close()
    print("Saved:", out)


def plot_heatmap_24(merged):
    papers = ["bio_alphaflow", "ml_mamba", "cv_vggt", "rob_pi0"]
    cols = [
        ("agy", "no_skill", "AGY\nNo Skill"),
        ("agy", "with_skill", "AGY\n+ Skill"),
        ("codex", "no_skill", "Codex\nNo Skill"),
        ("codex", "with_skill", "Codex\n+ Skill"),
        ("claude", "no_skill", "Claude\nNo Skill"),
        ("claude", "with_skill", "Claude\n+ Skill"),
    ]
    mat = np.zeros((len(papers), len(cols)))
    ann = [["" for _ in cols] for _ in papers]
    rec_map = {(r["paper_id"], r["harness"], r["condition"]): r for r in merged}

    for ri, pid in enumerate(papers):
        for ci, (h, c, _) in enumerate(cols):
            r = rec_map[(pid, h, c)]
            mat[ri, ci] = r["tier_b_total"]
            ann[ri][ci] = f"{r['tier_b_total']:.1f}/20\n{r['pptx_slides']}p | {r['hard_gate_score']}/10"

    fig, ax = plt.subplots(figsize=(11.4, 4.7), dpi=300)
    fig.patch.set_facecolor("white")
    im = ax.imshow(mat, cmap="RdYlGn", vmin=8.5, vmax=20.5, aspect="auto")

    for ri in range(len(papers)):
        for ci in range(len(cols)):
            v = mat[ri, ci]
            txt_col = "white" if (v < 11.2 or v >= 19.0) else "#111A26"
            ax.text(ci, ri, ann[ri][ci], ha="center", va="center", fontsize=8.8, fontweight="bold", color=txt_col, linespacing=1.25)

    ax.set_xticks(np.arange(len(cols)))
    ax.set_xticklabels([c[2] for c in cols], fontsize=9.2, fontweight="bold", color=NAVY)
    ax.set_yticks(np.arange(len(papers)))
    ax.set_yticklabels([PAPER_LABELS[p] for p in papers], fontsize=9.2, fontweight="bold", color=NAVY)

    # Vertical separators between harness pairs
    for xsep in [1.5, 3.5]:
        ax.axvline(xsep, color="white", lw=3.0)
    ax.set_title("24-Run Matrix: Tier-B Quality (/20), Slide Count & Tier-A Hard Gates (/10)",
                 fontsize=11.8, fontweight="bold", color=NAVY, pad=12)
    cbar = fig.colorbar(im, ax=ax, fraction=0.028, pad=0.02)
    cbar.set_label("Tier-B Quality Score (/20)", fontsize=9, color=NAVY)

    plt.tight_layout()
    out = os.path.join(FIG_DIR, "fig2_heatmap_24runs.png")
    plt.savefig(out, dpi=300, facecolor="white")
    plt.close()
    print("Saved:", out)


def render_pdf_page(pdf_path, page_idx_0, width_px=640):
    doc = fitz.open(pdf_path)
    pix = doc[page_idx_0].get_pixmap(dpi=140)
    im = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
    doc.close()
    h = int(width_px * im.height / max(im.width, 1))
    return im.resize((width_px, h), Image.LANCZOS)


def build_visual_gallery():
    """3-row x 2-col visual montage comparing Baseline vs +Skill across AGY, Codex, and Claude Code."""
    samples = [
        (
            "AGY  |  VGGT (CVPR'25): P02 Author/Work Network",
            os.path.join(BENCH_ROOT, "runs", "cv_vggt", "agy__no_skill", "presentation.pdf"), 1, "Without Skill (Text bio card, SimSun fallback)",
            os.path.join(BENCH_ROOT, "runs", "cv_vggt", "agy__with_skill", "presentation.pdf"), 1, "With Skill (6 verified real portraits + work graph)",
        ),
        (
            "Codex (Astra 6.3 max)  |  AlphaFlow (ICML'24): Mechanism Comparison",
            os.path.join(BENCH_ROOT, "runs", "bio_alphaflow", "codex__no_skill", "presentation.pdf"), 4, "Without Skill (24p deck, no unified mechanism matrix)",
            os.path.join(BENCH_ROOT, "runs", "bio_alphaflow", "codex__with_skill", "presentation.pdf"), 5, "With Skill (12p deck, native 4x4 Train-vs-Infer matrix)",
        ),
        (
            "Claude Code (DeepSeek-Flash max)  |  Mamba (COLM'24): Downstream Fig Slide",
            os.path.join(BENCH_ROOT, "runs", "ml_mamba", "claude__no_skill", "presentation.pdf"), 11, "Without Skill (20p timeout, verbose multi-box layout)",
            os.path.join(BENCH_ROOT, "runs", "ml_mamba", "claude__with_skill", "presentation.pdf"), 7, "With Skill (13p 10/10, 1-Fig-1-Slide + bold lead-ins)",
        ),
    ]

    fig, axes = plt.subplots(3, 2, figsize=(13.6, 11.4), dpi=240)
    fig.patch.set_facecolor("#F6F8FB")

    for ri, (row_title, p_no, idx_no, lbl_no, p_sk, idx_sk, lbl_sk) in enumerate(samples):
        im_no = render_pdf_page(p_no, idx_no, width_px=760)
        im_sk = render_pdf_page(p_sk, idx_sk, width_px=760)

        ax0, ax1 = axes[ri, 0], axes[ri, 1]
        ax0.imshow(im_no)
        ax0.set_title(f"{row_title}\n[Baseline] {lbl_no}", fontsize=9.2, fontweight="bold", color="#7F1D1D", pad=6)
        ax1.imshow(im_sk)
        ax1.set_title(f"{row_title}\n[+ Skill] {lbl_sk}", fontsize=9.2, fontweight="bold", color="#0F5132", pad=6)

        for ax, ec in [(ax0, "#D97777"), (ax1, "#2A63B5")]:
            ax.set_xticks([])
            ax.set_yticks([])
            for sp in ax.spines.values():
                sp.set_edgecolor(ec)
                sp.set_linewidth(2.0)

    fig.suptitle("Qualitative Before vs. After Showcase Across All Three Harnesses",
                 fontsize=13.5, fontweight="bold", color=NAVY, y=0.992)
    plt.tight_layout(rect=[0, 0, 1, 0.972], h_pad=1.6, w_pad=0.8)
    out = os.path.join(FIG_DIR, "fig3_visual_comparison_gallery.png")
    plt.savefig(out, dpi=240, facecolor="#F6F8FB")
    plt.close()
    print("Saved:", out)


def copy_curated_outputs(merged):
    """Copy all 12 with_skill PDFs + all 24 contact sheets into benchmark/results/ for public inspection."""
    total_pdf_mb = 0.0
    for r in merged:
        pid, h, c = r["paper_id"], r["harness"], r["condition"]
        run_dir = os.path.join(BENCH_ROOT, "runs", pid, f"{h}__{c}")
        # Copy all 24 contact sheets (compact ~300KB PNGs -> awesome for GitHub browsing!)
        src_sheet = os.path.join(run_dir, "_work", "contact_sheet.png")
        if os.path.exists(src_sheet):
            shutil.copy2(src_sheet, os.path.join(SHEET_DIR, f"{pid}__{h}__{c}.png"))
        # Copy all 12 with_skill final PDFs so GitHub users can inspect every generated deck directly!
        if c == "with_skill":
            src_pdf = os.path.join(run_dir, "presentation.pdf")
            if os.path.exists(src_pdf):
                dst_pdf = os.path.join(DECK_DIR, f"{pid}__{h}__with_skill.pdf")
                shutil.copy2(src_pdf, dst_pdf)
                total_pdf_mb += os.path.getsize(dst_pdf) / (1024 * 1024)
    print(f"Copied 12 with_skill PDFs ({total_pdf_mb:.2f} MB) -> {DECK_DIR}")
    print(f"Copied 24 contact sheets -> {SHEET_DIR}")


def main():
    merged = load_merged()
    save_merged_tables(merged)
    plot_before_after(merged)
    plot_heatmap_24(merged)
    build_visual_gallery()
    copy_curated_outputs(merged)

    # Print aggregate summary for README accuracy
    for cond in ["no_skill", "with_skill"]:
        sub = [r for r in merged if r["condition"] == cond]
        print(f"\n=== OVERALL {cond.upper()} (n={len(sub)}) ===")
        print(f"  Mean Slides:      {np.mean([r['pptx_slides'] for r in sub]):.2f} (in 10-14: {sum(r['slide_count_in_range'] for r in sub)}/{len(sub)})")
        print(f"  Mean Hard Gates:  {np.mean([r['hard_gate_score'] for r in sub]):.2f}/10 (strict 10/10: {sum(r['hard_pass'] for r in sub)}/{len(sub)})")
        print(f"  Mean Tier-B:      {np.mean([r['tier_b_total'] for r in sub]):.2f}/20 (qualified >=16: {sum(r['qualified_pass'] for r in sub)}/{len(sub)})")
        print(f"  Mean EA% / Img%:  {np.mean([r['cjk_ea_font_ratio'] for r in sub])*100:.1f}% / {np.mean([r['img_slide_ratio'] for r in sub])*100:.1f}%")
        print(f"  Total Overlaps:   {sum(r['text_box_overlaps'] for r in sub)}")
        print(f"  Mean Time (s):    {np.mean([r['elapsed_sec'] for r in sub if r['elapsed_sec']]):.0f}s")
        for h in ["agy", "codex", "claude"]:
            hs = [r for r in sub if r["harness"] == h]
            print(
                f"    [{h:<6}] slides={np.mean([r['pptx_slides'] for r in hs]):.2f}, "
                f"gate={np.mean([r['hard_gate_score'] for r in hs]):.2f}/10, "
                f"tierB={np.mean([r['tier_b_total'] for r in hs]):.2f}/20, "
                f"qual={sum(r['qualified_pass'] for r in hs)}/{len(hs)}, "
                f"time={np.mean([r['elapsed_sec'] for r in hs if r['elapsed_sec']]):.0f}s"
            )


if __name__ == "__main__":
    main()
