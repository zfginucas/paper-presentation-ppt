# `paper-presentation-ppt`: Cross-Harness Skill & 24-Run Benchmark for Academic Lab-Meeting PPTs

A portable agent skill (`SKILL.md` + design tokens + lock-safe PDF export & QA helper) that guides coding agents across **Antigravity (AGY)**, **Codex (`gpt-6.3-astra`, max)**, and **Claude Code (`deepseek-flash[1m]`, max)** to turn any research paper PDF into a tight, visually polished, editable Chinese journal-club presentation (`.pptx` + synchronized `.pdf`).

---

## Headline Benchmark Results (4 Domains × 3 Harnesses × 2 Conditions = 24 Full Decks)

To test out-of-distribution generalization beyond the paper used during skill development (*Devo*, bioRxiv 2026), we evaluated **4 unseen open-access arXiv papers** spanning **Computational Biology**, **Machine Learning**, **3D Computer Vision**, and **Robotics** under a strict **two-wave zero-leakage protocol** (Wave 1 ran all 12 `no_skill` baselines with the skill completely uninstalled from all global harness directories; Wave 2 installed the identical `paper-presentation-ppt` v1.0 skill across all 3 harnesses).

![Cross-Harness Benchmark Summary](benchmark/results/figures/fig1_before_after_scores.png)

### Aggregate Before vs. After Table

| Harness (Model) | Condition | Mean Slides *(Target 10–14)* | In-Range Rate | CJK `<a:ea>` Font Fix | Raster Visual Slide % | Textbox Overlaps | Tier-A Hard Gates (/10) | Tier-B Visual & Scientific Rubric (/20) | **Qualified Pass (≥16/20)** | Mean Wall Time |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Antigravity (AGY)** | Baseline (`no_skill`) | 15.5 | 0/4 | 25.0% | 75.9% | 1 | 7.25 | 12.00 | **0/4 (0%)** | 1366s |
| **Antigravity (AGY)** | **`+ paper-presentation-ppt`** | **11.8** | **4/4** | **100.0%** | **89.6%** | **0** | **9.50** | **19.60** | **4/4 (100%)** | 1663s |
| **Codex** (`gpt-6.3-astra max`) | Baseline (`no_skill`) | 22.3 | 0/4 | 100.0% | 44.4% | 2 | 8.00 | 10.50 | **0/4 (0%)** | 1116s |
| **Codex** (`gpt-6.3-astra max`) | **`+ paper-presentation-ppt`** | **12.5** | **4/4** | **100.0%** | 67.3%\* | **0** | **9.25** | **18.95** | **4/4 (100%)** | 1199s |
| **Claude Code** (`deepseek-flash[1m] max`) | Baseline (`no_skill`) | 18.5 | 0/4 | 100.0% | 33.4% | 2 | 8.00 | 10.00 | **0/4 (0%)** | 1223s† |
| **Claude Code** (`deepseek-flash[1m] max`) | **`+ paper-presentation-ppt`** | **11.8** | **4/4** | **100.0%** | **89.2%** | **0** | **9.75** | **18.65** | **4/4 (100%)** | **1101s (-10%)** |
| **Overall Pooled (n = 12 vs 12)** | Baseline → **`+ Skill`** | **18.75 → 12.00** | **0% → 100%** | **75% → 100%** | **50.7% → 81.5%** | **5 → 0** | **7.75 → 9.50** | **10.83 → 19.07 (+8.24)** | **0/12 → 12/12 (100%)** | 1235s → 1321s |

*\*Note on Codex raster slide ratio: Codex builds P04 (end-to-end training flow), P05 (ablations), and P06 (4×4 mechanism matrix) using 100% editable native PowerPoint vector shapes/tables rather than raster PNGs, so raster-only image counters understate its true visual coverage (~92% visual slides).*  
*†Note on Claude Code baseline: `ml_mamba` hit the 1500s timeout during final wrap-up after writing both `.pptx` and `.pdf`; with the skill installed, all 4 Claude Code runs completed cleanly and averaged 10% faster.*

---

## Complete 24-Run Matrix & Qualitative Before/After Showcase

![24-Run Benchmark Matrix](benchmark/results/figures/fig2_heatmap_24runs.png)

![Qualitative Before vs After Showcase](benchmark/results/figures/fig3_visual_comparison_gallery.png)

### Key Scientific Takeaways

1. **Zero-to-100% Consistency Across Harnesses & Domains**: Without the skill, **0/12** decks met lab-meeting standards—every harness produced bloated 15–24 slide dumps with dry text bio cards, multi-page formula sprawl, filler Q&A slides, and (for AGY) missing `<a:ea typeface="Microsoft YaHei"/>` XML nodes causing silent `SimSun` font fallback. With `paper-presentation-ppt`, **12/12 (100%)** decks across Biology, ML, 3D Vision, and Robotics converged cleanly to **11–14 slides**, **0 textbox overlaps**, **100% `<a:ea>` compliance**, and **18.2–19.8 / 20** rubric scores.
2. **Distinct Harness Strengths Revealed**:
   - **Antigravity (AGY)** achieved the highest overall polish (**19.60/20**), proactively fetching and visually auditing researcher portraits—even catching a landscape photo on Bowen Jing's homepage (*AlphaFlow*) and a cartoon avatar on Jianyuan Wang's homepage (*VGGT*) and replacing them per the skill's portrait verification rule.
   - **Codex (`gpt-6.3-astra max`)** excelled at **native PowerPoint vector construction** (**18.95/20**), building P02/P04/P05/P06 as crisp, natively editable slides with verified researcher portraits & institutional logos.
   - **Claude Code (`deepseek-flash[1m] max`)** saw the **largest relative jump** (**10.00 → 18.65 / 20**, **3/4 strict 10/10** hard-gate passes, and **10% faster runtime**), jumping from only 4–9 images per 17–20 slide baseline deck to 89.2% visual slide density and 100% (`147/147`) bold-lead-in-only bullet hygiene, while cleanly following the skill's circular monogram fallback when external portraits were not verified.

---

## Test Papers (100% Open-Access arXiv, Unseen During Skill Design)

| ID | Paper | Domain | Venue | arXiv | Generated `+Skill` PDFs (Browse Directly) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `bio_alphaflow` | *AlphaFold Meets Flow Matching for Generating Protein Ensembles* | Computational Biology | ICML 2024 | [2402.04845](https://arxiv.org/abs/2402.04845) | [AGY](benchmark/results/decks/bio_alphaflow__agy__with_skill.pdf) · [Codex](benchmark/results/decks/bio_alphaflow__codex__with_skill.pdf) · [Claude](benchmark/results/decks/bio_alphaflow__claude__with_skill.pdf) |
| `ml_mamba` | *Mamba: Linear-Time Sequence Modeling with Selective State Spaces* | Machine Learning | COLM 2024 | [2312.00752](https://arxiv.org/abs/2312.00752) | [AGY](benchmark/results/decks/ml_mamba__agy__with_skill.pdf) · [Codex](benchmark/results/decks/ml_mamba__codex__with_skill.pdf) · [Claude](benchmark/results/decks/ml_mamba__claude__with_skill.pdf) |
| `cv_vggt` | *VGGT: Visual Geometry Grounded Transformer* | Computer Vision (3D) | CVPR 2025 Best Paper | [2503.11651](https://arxiv.org/abs/2503.11651) | [AGY](benchmark/results/decks/cv_vggt__agy__with_skill.pdf) · [Codex](benchmark/results/decks/cv_vggt__codex__with_skill.pdf) · [Claude](benchmark/results/decks/cv_vggt__claude__with_skill.pdf) |
| `rob_pi0` | *$\pi_0$: A Vision-Language-Action Flow Model for General Robot Control* | Robotics / Embodied AI | RSS 2025 | [2410.24164](https://arxiv.org/abs/2410.24164) | [AGY](benchmark/results/decks/rob_pi0__agy__with_skill.pdf) · [Codex](benchmark/results/decks/rob_pi0__codex__with_skill.pdf) · [Claude](benchmark/results/decks/rob_pi0__claude__with_skill.pdf) |

All **24 full-deck contact sheets** (`no_skill` and `with_skill`) are browsable in [`benchmark/results/contact_sheets/`](benchmark/results/contact_sheets/), and raw per-run metrics are in [`benchmark/results/full_scoreboard.csv`](benchmark/results/full_scoreboard.csv).

---

## What's Inside the Skill (`skill/paper-presentation-ppt/`)

```text
skill/paper-presentation-ppt/
├── SKILL.md                                 # Deck blueprint, storytelling/title/typography rules, QA loop
├── references/
│   └── design_and_code_patterns.md          # 16:9 palette, python-pptx <a:ea> & dual-narrative helpers, Matplotlib rules
└── scripts/
    └── export_pdf_and_qa.py                 # Cross-process lock-safe PowerPoint COM -> PDF + 150 DPI QA renderer (LibreOffice fallback)
```

### Core Design Standards Encoded in `SKILL.md`
- **Tight ~12-slide arc (`10–14` slides)**: Cover → Author/Institution/Prior-Work visual graph (no dry bio cards) → Fig 1 overview → **Single-page end-to-end training computation flow** → Training recipe & ablations → **4×4 Train-vs-Infer mechanism comparison** → **1 Main Fig = 1 Slide** (Hero Panels only, zero Supplemental Figures) → Summary & honest boundaries.
- **Readable factual prose**: Plain single-line factual titles (no metaphors/slang); unified 2-part bulleted boxes (no `【做了什么】` or `考“...”` prefixes) with story-driven Experiment → 1-to-1 Conclusion mapping; **bold ONLY the `小标题：` lead-in, regular weight for all body text**.
- **Engineering reliability**: Mandatory `<a:ea typeface="Microsoft YaHei"/>` XML injection, `PyMuPDF (fitz)` PDF parsing (compatible with harnesses/hooks that block binary PDF reads), lock-safe PowerPoint COM export, and mandatory 150 DPI visual QA before delivery.

---

## Quick Install (AGY, Claude Code, Codex)

Copy [`skill/paper-presentation-ppt`](skill/paper-presentation-ppt) into your harness's global skills folder:

```powershell
# Antigravity (AGY)
Copy-Item -Recurse -Force ".\skill\paper-presentation-ppt" "$env:USERPROFILE\.agents\skills\paper-presentation-ppt"

# Claude Code
Copy-Item -Recurse -Force ".\skill\paper-presentation-ppt" "$env:USERPROFILE\.claude\skills\paper-presentation-ppt"

# Codex
Copy-Item -Recurse -Force ".\skill\paper-presentation-ppt" "$env:USERPROFILE\.codex\skills\paper-presentation-ppt"
```

Prerequisites: Python 3.10+ with `python-pptx`, `PyMuPDF`, `Pillow`, `matplotlib`, and either Microsoft PowerPoint (`comtypes` on Windows) or LibreOffice (`soffice`).

---

## Reproducing the Benchmark

```bash
# 1. Download the 4 open-access arXiv benchmark PDFs
python benchmark/runners/download_papers.py

# 2. Run an isolated Codex or Claude Code trial
python benchmark/runners/run_trial.py --paper cv_vggt --harness codex --condition with_skill
python benchmark/runners/run_trial.py --paper cv_vggt --harness claude --condition with_skill

# 3. Audit all runs programmatically & regenerate charts
python benchmark/eval/run_full_audit.py
python benchmark/eval/generate_report_assets.py
```

## License

MIT License — see [LICENSE](LICENSE).
