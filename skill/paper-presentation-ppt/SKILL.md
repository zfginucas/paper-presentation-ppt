---
name: paper-presentation-ppt
description: >-
  Builds concise, visually polished, editable Chinese lab-meeting academic paper presentation decks
  (.pptx + synchronized .pdf) from a research paper PDF. Works across Antigravity (AGY), Claude Code,
  and Codex. Use whenever the user asks to plan, create, revise, or export a literature-sharing /
  journal-club PPT (文献汇报、组会文献分享、论文PPT制作), especially for method/AI/science papers.
---

# Academic Paper Lab-Meeting PPT (`paper-presentation-ppt`)

Turn a research paper PDF into a tight, presentation-ready, editable 16:9 Chinese journal-club deck (`.pptx` + synchronized `.pdf`) engineered for live lab meetings.

## 1. Core Principles

1. **Mechanism & scientific story first — zero fluff**: Cut generic summaries, hollow transitions, and dry term dumps. Every slide must make clear *what problem/mechanism is shown*, *how it works*, and *what was proven*.
2. **Strict information density (10–14 slides, target ~12)**:
   - Default to **1 main Figure = 1 Slide** (merge multi-part figures cleanly onto one slide rather than splitting secondary probe panels across 2–3 dense slides).
   - **Never include Supplemental / Extended Data Figures** unless explicitly requested.
   - Within each main Figure, crop and show **only the high-impact, projector-legible Hero Panels**; drop tiny unreadable sub-panels and fold any essential secondary finding into one concise bullet.
3. **Clean deliverables**: Save the final editable `.pptx` and synchronized `.pdf` directly in the requested output directory. Put all intermediate scripts, crops, portraits, custom diagrams, and QA renders inside a `_work/` subfolder (never scatter helper files alongside final deliverables).

---

## 2. Standard Deck Blueprint (~12 Slides)

Adapt slide count cleanly (`10–14` slides) to match the paper's main figures (`Fig 1`–`Fig K`), keeping this exact progression:

| Slide | Section | Required Content |
| :--- | :--- | :--- |
| **P01** | **封面** | Original English title, concise Chinese subtitle, core authors & institutions, 3 clean agenda pills, and a right-side preview card with 1–2 iconic subfigures from Fig 1. |
| **P02** | **作者、机构与代表作关系网** | **Custom visual relationship graph (NO bio/education text cards!)**: verified author headshots (when web/image search is available; otherwise clean monogram avatars) + institutional badges/logos + mentorship/collaboration links + representative prior-work links showing how the team's lineage leads into this paper. Do **not** add a separate cluttered prior-works timeline slide. |
| **P03** | **Fig 1 框架全景** | Main Fig 1 panels + concise modeling paradigm card + mapping from Fig 1 tasks/claims to downstream figures (`Fig 2`–`Fig K`). |
| **P04** | **算法架构与端到端训练全流程** | **Single-page custom computation-flow diagram** (never split into 3–4 tedious formula pages). Trace macro dataflow end-to-end: **Inputs / data pairing → internal tensor/vector flow → outputs → loss functions → backprop updates (frozen vs trainable)**, plus key inference differences. |
| **P05** | **训练配置、实际范围与核心消融** | Training recipe & real compute cost; honest configuration table (e.g., shared weights vs per-task training/fine-tuning, data scale); custom clean visual summary of key ablation experiments. |
| **P06** | **主流同类方法机制对比** | **Custom 4-column × 4-row mechanism comparison diagram** (this paper vs 2–3 representative prior/baseline methods). Rows MUST be: **(1) 机制图解（训 vs 推）** with unmistakable visual schematics contrasting training vs inference mechanics, **(2) 训练机制（学什么）**, **(3) 推理机制（怎么预测/生成）**, **(4) 机制边界与突破**. Never replace real train/infer mechanics with shallow buzzword lists. |
| **P07–P(N-1)** | **下游任务逐图精讲（1 Fig = 1 页）** | Hero panels from each main Figure + **one unified 2-part bulleted narrative box** (Section 3). Focus on *how the method is applied, what scientific question it tests, key quantitative findings, and real boundaries*. |
| **P(N)** | **全文总结与能力边界** | One-sentence headline banner + 3 balanced columns: **(1) 核心方法为什么有效**, **(2) 下游实验验证了什么**, **(3) 真实局限与未来研究空间** + paper / code repo bar. |

*(If a paper has fewer than 4 main figures or is a pure theory/systems paper without 6 figures, collapse P07–P(N-1) cleanly to 1 slide per major experimental figure/table while keeping P01–P06 and P(N) intact.)*

---

## 3. Writing, Title & Typography Rules (Strictly Enforced)

### Slide Titles
- **Plain, factual, direct academic Chinese statements only** (陈述事实，直白清晰).
- **NO metaphors, personification, or slang** (avoid colloquial phrasing like `"掰"出`, `长残了`, `"拼"出`), and avoid opaque jargon stacking.
- Keep every title strictly on **one single line** (≤ ~30 Chinese characters at `19.5 pt` in 16:9 widescreen).

### Downstream Task Slides (`Fig 2`–`Fig K`): Unified 2-Part Bulleted Narrative Box
- **NO rigid square-bracket labels** (never write `【做了什么】`, `【核心结论】`, `【实验】`, `【结论】`) and **NO redundant framing wrappers** (never write `考“……”`, `怎么建模`, `怎么考`).
- **Merge experiment narrative and panel references** into one rounded box split by a subtle accent hairline:
  - **Part 1 (Experiment & Panels)**: 2–3 bullets (`▸`) with **clear story logic** — motivate the problem/background first, then state the experimental setup while naturally weaving panel labels (`（图 A）`, `（图 B、C）`).
  - **Part 2 (Conclusions & Boundaries)**: 2–3 bullets (`▸`) aligned **1-to-1** with Part 1 — deliver concrete findings, verified numbers from the paper, and honest failure modes/boundaries.
- **Mandatory Lead-In Typography (NO all-bold walls of text!)**:
  - Every bullet MUST begin with a short **mini-heading + full-width colon (`：`)** (e.g., `研究背景：`, `长期推演测试（图 B）：`, `核心突破：`, `能力边界：`).
  - **Bold ONLY the mini-heading (`小标题：`); ALL body text after `：` MUST be regular (non-bold) weight on BOTH Experiment and Conclusion sides.**
  - Visual hierarchy:
    - **Part 1 (Experiment)**: Slate `▸` + **Bold Navy** mini-heading + Regular dark-text body.
    - **Part 2 (Conclusion)**: Theme-accent `▸` + **Bold Theme-accent** mini-heading + Regular dark-text body.
- **Adaptive Box Orientation**:
  - 2 full-width figure rows on top → **bottom 2-column horizontal box** (`Left: Experiment | vertical hairline | Right: Conclusions`).
  - Figures on left (~70% width) → **right vertical sidebar** (`Top: Experiment — horizontal hairline — Bottom: Conclusions`).
  - Vertically center bullets (`MSO_ANCHOR.MIDDLE`) in each zone and tune `split_ratio` (`0.45–0.56`) for balanced whitespace.

---

## 4. Cross-Harness Execution & Verification Workflow

See [references/design_and_code_patterns.md](./references/design_and_code_patterns.md) for the exact palette, `python-pptx` helpers (`_set_ea_font`, `add_narrative_box`, `fit_image`), and Matplotlib CJK/mathtext rules.

1. **Extract Paper Content Safely via Python (`PyMuPDF / fitz`)**:
   - **Always** extract text and render pages from `.pdf` via Python `fitz` (do **not** invoke raw file-read tools directly on `.pdf` files, since some harnesses/API endpoints reject binary PDF blocks).
   - Verify every quantitative metric, dataset size, baseline setup, and limitation directly from the paper text/captions.
   - For P02 (authors & affiliations), verify exact institutional affiliations, mentorship links, and representative works via web search when available; if downloading portraits/logos, **visually inspect every portrait image** to prevent same-name mixups (if reliable portraits cannot be fetched offline, use clean circular monogram avatars rather than wrong photos).
2. **Precision Figure Cropping (`_work/crops/`)**:
   - Render main figure pages at 250–300 DPI and crop selected Hero Panels cleanly.
   - Visually inspect crops using your image-reading / vision tool (`read_file` / `Read` / `view_image` / `vision` MCP or CLI) to confirm zero stray axis slivers, clipped labels, or neighboring panel letters.
3. **Generate High-DPI Custom Diagrams (`_work/diagrams/`, 300 DPI)**:
   - Draw P02 (author/institution/work network), P04 (end-to-end training computation graph), P05 (ablation summary), and P06 (4-model mechanism comparison) in Matplotlib (`Microsoft YaHei` + mathtext; avoid missing Unicode subscripts or `\xrightarrow`).
   - Visually inspect every generated diagram PNG before embedding into PPTX.
4. **Build Editable `.pptx` & Synchronized `.pdf`**:
   - Attach `<a:ea typeface="Microsoft YaHei"/>` to **every** Chinese `python-pptx` run so PowerPoint never silently falls back to `SimSun`.
   - Run the bundled lock-safe export script to generate the synchronized `.pdf` and 150 DPI QA slide images:
     ```bash
     python "<skill_dir>/scripts/export_pdf_and_qa.py" "<output.pptx>" "<output.pdf>" "<_work/qa>"
     ```
5. **Mandatory Visual QA Pass (Never Skip!)**:
   - Visually inspect rendered slide PNGs (`_work/qa/slide_XX.png`) with your image-reading / vision tool (or inspect at minimum all custom-diagram slides and dense text/merged-figure slides).
   - Fix **every** defect found before finishing, re-run build + export, and re-verify fixed slides.

---

## 5. Pre-Delivery Checklist

- [ ] Both `<name>.pptx` and `<name>.pdf` exist in the delivery directory with identical slide count (`10–14`, target ~12); all helper files stay inside `_work/`.
- [ ] Every Chinese run has `<a:ea typeface="Microsoft YaHei"/>` set in XML.
- [ ] All slide titles are plain factual statements on a **single line** (zero metaphors, zero wrapping).
- [ ] P02 is a visual author/institution/work relationship graph (no bio text cards).
- [ ] P04 is a single-page end-to-end training computation flow diagram; P06 contrasts 3–4 methods across **机制图解（训 vs 推）/ 训练机制 / 推理机制 / 机制边界与突破**.
- [ ] Downstream slides follow **1 main Fig = 1 slide**, contain **zero Supplemental Figures**, use **zero `【做了什么】`/`考“...”` labels**, and bold **ONLY the `小标题：`** prefix on both experiment and conclusion bullets.
- [ ] Visual QA confirms zero text overflow/clipping, zero overlapping elements, and clean figure crop borders.
