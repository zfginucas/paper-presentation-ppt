<p align="right"><a href="README.md">简体中文</a> | <strong>English</strong></p>

# `paper-presentation-ppt`: Cross-Harness Agent Skill & 24-Run Benchmark for Academic Lab-Meeting PPTs

A portable agent skill (`SKILL.md` + design tokens + cross-process lock-safe PDF export & QA script) that reliably guides coding agents across **Antigravity (AGY)**, **Codex (`gpt-6.3-astra`, max)**, and **Claude Code (`deepseek-flash[1m]`, max)** to transform research paper PDFs into concise, visually polished, editable Chinese journal-club decks (`.pptx` + synchronized `.pdf`).

---

## Headline Benchmark Results (4 Domains × 3 Harnesses × 2 Conditions = 24 Full Decks)

To evaluate out-of-distribution generalization beyond the development paper (*Devo*, bioRxiv 2026), we benchmarked **4 unseen open-access arXiv papers** spanning **Computational Biology**, **Machine Learning**, **3D Computer Vision**, and **Robotics** under a strict **two-wave zero-leakage protocol**:
- **Wave 1 (`no_skill` baseline, 12 runs)**: `paper-presentation-ppt` completely removed from all global harness skill directories; standardized Chinese lab-meeting prompt only.
- **Wave 2 (`with_skill` treatment, 12 runs)**: Identical `paper-presentation-ppt` v1.0 installed across AGY, Codex, and Claude Code in fresh isolated run directories.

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
| **Overall Pooled (n = 12 vs 12)** | **Baseline → `+ Skill`** | **18.75 → 12.00** | **0% → 100%** | **75% → 100%** | **50.7% → 81.5%** | **5 → 0** | **7.75 → 9.50** | **10.83 → 19.07 (+8.24)** | **0/12 → 12/12 (100%)** | 1235s → 1321s |

*\*Note on Codex raster ratio: Codex builds P04 (end-to-end training flow), P05 (ablations), and P06 (4×4 mechanism matrix) directly as 100% editable native PowerPoint vector shapes/tables rather than raster PNGs, so raster-only image counters understate its true visual slide coverage (~92%).*  
*†Note on Claude Code baseline: `ml_mamba` hit the 1500s timeout during final wrap-up after exporting both `.pptx` and `.pdf`; with the skill installed, all 4 Claude Code runs finished cleanly and averaged 10% faster.*

![24-Run Benchmark Matrix](benchmark/results/figures/fig2_heatmap_24runs.png)

---

## Real Slide Rendering Comparisons (Baseline vs. `+ Skill`)

All four comparison galleries below are rendered directly from the generated `presentation.pdf` files across all **4 papers**, **3 harnesses**, and **4 core slide archetypes**.

### Gallery 1: P02 Author, Institution & Prior-Work Relationship Network
![Gallery 1: Author Network](benchmark/results/figures/fig3_gallery_author_network.png)

### Gallery 2: P04 Single-Page End-to-End Training Flow & P06 4×4 Train-vs-Infer Mechanism Comparison
![Gallery 2: Training Flow & Mechanism Comparison](benchmark/results/figures/fig4_gallery_training_and_mechanism.png)

### Gallery 3: Downstream `1 Main Fig = 1 Slide` & Bold-Lead-In-Only Dual Narrative Box
![Gallery 3: Downstream Tasks](benchmark/results/figures/fig5_gallery_downstream_tasks.png)

### Gallery 4: Same Paper Across All Three Harnesses (`+ Skill` Side-by-Side)
![Gallery 4: Cross-Harness Style Comparison](benchmark/results/figures/fig6_gallery_cross_harness_same_paper.png)

---

## Key Takeaways

1. **0% → 100% Reliability Lift Across Domains & Harnesses**: Without the skill, **0/12** runs met lab-meeting standards—every harness produced bloated 15–24 slide dumps with dry text bio cards, multi-page formula sprawl, filler Q&A slides, and (on AGY) missing `<a:ea typeface="Microsoft YaHei"/>` XML nodes causing silent `SimSun` fallback. With `paper-presentation-ppt`, **12/12 (100%)** converged to **11–14 slides**, **0 textbox overlaps**, **100% `<a:ea>` compliance**, and **18.2–19.8 / 20** visual/scientific rubric scores.
2. **Distinct Harness Profiles Under the Same Skill**:
   - **Antigravity (AGY) (`19.60/20`)**: Strongest visual polish & portrait verification rigor—actively inspected fetched headshots, catching a landscape image on Bowen Jing's homepage (*AlphaFlow*) and a cartoon avatar on Jianyuan Wang's homepage (*VGGT*) and replacing them per the skill's verification rule.
   - **Codex (`gpt-6.3-astra max`, `18.95/20`)**: Excels at **native PowerPoint vector construction**, building P02/P04/P05/P06 as crisp, natively editable slides with verified portraits & institutional logos.
   - **Claude Code (`deepseek-flash[1m] max`, `18.65/20`, top hard-gate avg `9.75/10`)**: Achieved the **largest relative jump** (`+8.65` Tier-B pts, **3/4 strict 10/10** hard-gate passes, and **10% faster runtime**), rising from 4–9 images per 17–20 slide baseline deck to 89.2% visual slide density and 100% (`147/147`) bold-lead-in-only bullet hygiene.

---

## Test Papers & Direct Preview of All 24 Generated PDFs (`+ Skill` vs. Baseline)

| ID | Paper | Domain | Venue | arXiv | `+Skill` PDFs | `Baseline (No Skill)` PDFs |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `bio_alphaflow` | *AlphaFold Meets Flow Matching for Generating Protein Ensembles* | Computational Biology | ICML 2024 | [2402.04845](https://arxiv.org/abs/2402.04845) | [AGY](benchmark/results/decks/bio_alphaflow__agy__with_skill.pdf) · [Codex](benchmark/results/decks/bio_alphaflow__codex__with_skill.pdf) · [Claude](benchmark/results/decks/bio_alphaflow__claude__with_skill.pdf) | [AGY](benchmark/results/decks/bio_alphaflow__agy__no_skill.pdf) · [Codex](benchmark/results/decks/bio_alphaflow__codex__no_skill.pdf) · [Claude](benchmark/results/decks/bio_alphaflow__claude__no_skill.pdf) |
| `ml_mamba` | *Mamba: Linear-Time Sequence Modeling with Selective State Spaces* | Machine Learning | COLM 2024 | [2312.00752](https://arxiv.org/abs/2312.00752) | [AGY](benchmark/results/decks/ml_mamba__agy__with_skill.pdf) · [Codex](benchmark/results/decks/ml_mamba__codex__with_skill.pdf) · [Claude](benchmark/results/decks/ml_mamba__claude__with_skill.pdf) | [AGY](benchmark/results/decks/ml_mamba__agy__no_skill.pdf) · [Codex](benchmark/results/decks/ml_mamba__codex__no_skill.pdf) · [Claude](benchmark/results/decks/ml_mamba__claude__no_skill.pdf) |
| `cv_vggt` | *VGGT: Visual Geometry Grounded Transformer* | Computer Vision (3D) | CVPR 2025 Best Paper | [2503.11651](https://arxiv.org/abs/2503.11651) | [AGY](benchmark/results/decks/cv_vggt__agy__with_skill.pdf) · [Codex](benchmark/results/decks/cv_vggt__codex__with_skill.pdf) · [Claude](benchmark/results/decks/cv_vggt__claude__with_skill.pdf) | [AGY](benchmark/results/decks/cv_vggt__agy__no_skill.pdf) · [Codex](benchmark/results/decks/cv_vggt__codex__no_skill.pdf) · [Claude](benchmark/results/decks/cv_vggt__claude__no_skill.pdf) |
| `rob_pi0` | *$\pi_0$: A Vision-Language-Action Flow Model for General Robot Control* | Robotics / Embodied AI | RSS 2025 | [2410.24164](https://arxiv.org/abs/2410.24164) | [AGY](benchmark/results/decks/rob_pi0__agy__with_skill.pdf) · [Codex](benchmark/results/decks/rob_pi0__codex__with_skill.pdf) · [Claude](benchmark/results/decks/rob_pi0__claude__with_skill.pdf) | [AGY](benchmark/results/decks/rob_pi0__agy__no_skill.pdf) · [Codex](benchmark/results/decks/rob_pi0__codex__no_skill.pdf) · [Claude](benchmark/results/decks/rob_pi0__claude__no_skill.pdf) |

Browse all **24 full-deck contact sheets** in [`benchmark/results/contact_sheets/`](benchmark/results/contact_sheets/) and full per-run metrics in [`benchmark/results/full_scoreboard.csv`](benchmark/results/full_scoreboard.csv).

---

## Quick Install (AGY, Claude Code, Codex)

```powershell
# Antigravity (AGY)
Copy-Item -Recurse -Force ".\skill\paper-presentation-ppt" "$env:USERPROFILE\.agents\skills\paper-presentation-ppt"

# Claude Code
Copy-Item -Recurse -Force ".\skill\paper-presentation-ppt" "$env:USERPROFILE\.claude\skills\paper-presentation-ppt"

# Codex
Copy-Item -Recurse -Force ".\skill\paper-presentation-ppt" "$env:USERPROFILE\.codex\skills\paper-presentation-ppt"
```

Prerequisites: Python 3.10+ (`python-pptx`, `PyMuPDF`, `Pillow`, `matplotlib`) and either Microsoft PowerPoint (`comtypes` on Windows) or LibreOffice (`soffice`).

## Reproducing the Benchmark

```bash
python benchmark/runners/download_papers.py
python benchmark/runners/run_trial.py --paper cv_vggt --harness codex --condition with_skill
python benchmark/runners/run_trial.py --paper cv_vggt --harness claude --condition with_skill
python benchmark/eval/run_full_audit.py
python benchmark/eval/generate_report_assets.py
```

## License

MIT License — see [LICENSE](LICENSE).
