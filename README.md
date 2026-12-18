<p align="right"><strong>简体中文</strong> | <a href="README_EN.md">English</a></p>

# `paper-presentation-ppt`：跨 Harness 组会文献汇报 PPT 技能与 24 组对照评测

一套可跨 **Antigravity (AGY)**、**Codex (`gpt-6.3-astra`, max)** 与 **Claude Code (`deepseek-flash[1m]`, max)** 通用的 Agent Skill（含 `SKILL.md`、16:9 版式代码模板与带并发文件锁的 PowerPoint COM 导出/质检脚本），用于将任意研究论文 PDF 稳定转化为结构紧凑、原理通透、排版精良的可编辑中文组会文献汇报（`.pptx` + 同步 `.pdf`）。

---

## 核心评测结果（4 篇跨领域未见论文 × 3 个 Harness × 有/无 Skill = 24 份完整成片）

为检验该 Skill 是否能泛化到开发期论文（*Devo*, bioRxiv 2026）之外的任意学科，我们挑选了 **4 篇不同领域、不同顶会的高影响力开放获取 arXiv 论文**（结构生物、机器学习、三维视觉、具身智能），采用严格的**两波次零泄露对照协议**：
- **Wave 1（无 Skill 基线对照组，12 组）**：在所有 Harness 的全局技能目录中彻底移除 `paper-presentation-ppt`，仅给标准化的中文组会汇报任务要求；
- **Wave 2（带 Skill 实验组，12 组）**：将完全相同的 `paper-presentation-ppt` v1.0 同步安装至 AGY、Codex 与 Claude Code，在同等隔离目录下重新生成。

![跨 Harness 定量评测汇总](benchmark/results/figures/fig1_before_after_scores.png)

### 汇总对比表（无 Skill vs 带 Skill）

| Harness（模型配置） | 实验条件 | 平均页数 *(目标 10–14)* | 10–14 页达标率 | 中文 `<a:ea>` 修复率 | 含光栅图页面占比 | 文本框重叠数 | Tier-A 硬门禁 (/10) | Tier-B 视觉与科研质量 (/20) | **合格率 (≥16/20)** | 平均耗时 |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Antigravity (AGY)** | 无 Skill 基线 | 15.5 | 0/4 | 25.0% | 75.9% | 1 | 7.25 | 12.00 | **0/4 (0%)** | 1366s |
| **Antigravity (AGY)** | **`+ paper-presentation-ppt`** | **11.8** | **4/4** | **100.0%** | **89.6%** | **0** | **9.50** | **19.60** | **4/4 (100%)** | 1663s |
| **Codex** (`gpt-6.3-astra max`) | 无 Skill 基线 | 22.3 | 0/4 | 100.0% | 44.4% | 2 | 8.00 | 10.50 | **0/4 (0%)** | 1116s |
| **Codex** (`gpt-6.3-astra max`) | **`+ paper-presentation-ppt`** | **12.5** | **4/4** | **100.0%** | 67.3%\* | **0** | **9.25** | **18.95** | **4/4 (100%)** | 1199s |
| **Claude Code** (`deepseek-flash[1m] max`) | 无 Skill 基线 | 18.5 | 0/4 | 100.0% | 33.4% | 2 | 8.00 | 10.00 | **0/4 (0%)** | 1223s† |
| **Claude Code** (`deepseek-flash[1m] max`) | **`+ paper-presentation-ppt`** | **11.8** | **4/4** | **100.0%** | **89.2%** | **0** | **9.75** | **18.65** | **4/4 (100%)** | **1101s (-10%)** |
| **全量汇总 (n = 12 vs 12)** | **无 Skill → `+ Skill`** | **18.75 → 12.00** | **0% → 100%** | **75% → 100%** | **50.7% → 81.5%** | **5 → 0** | **7.75 → 9.50** | **10.83 → 19.07 (+8.24)** | **0/12 → 12/12 (100%)** | 1235s → 1321s |

*\*注（Codex 含图率说明）：Codex 在 P04（端到端训练流）、P05（消融）和 P06（4×4 机制对比）上大量采用 **100% 可编辑的 PowerPoint 原生矢量图形与表格** 而非 PNG 位图，因此仅统计光栅图片的自动指标会低估其实际视觉覆盖度（实际视觉页占比约 92%）。*  
*†注（Claude Code 基线耗时说明）：无 Skill 基线中 `Mamba` 在 1500s 时触发超时（超时前已输出 `.pptx`/`.pdf`）；加载 Skill 后 4 篇均顺利完赛，且平均耗时反而比无 Skill 缩短 10%。*

![24 组完整评测热力图矩阵](benchmark/results/figures/fig2_heatmap_24runs.png)

---

## 实际 PPT 渲染效果对比图集（无 Skill vs 带 Skill）

以下 4 组对比图全部直接由真实生成的 `presentation.pdf` 渲染拼合，覆盖全部 **4 篇测试论文**、**3 个 Harness** 及 **4 类核心页面**。

### 对比 1：P02 作者、机构与代表作关系网（干巴巴文字履历卡 → 视觉谱系关系网）
![渲染对比 1：作者、机构与代表作关系网](benchmark/results/figures/fig3_gallery_author_network.png)

### 对比 2：P04 单页端到端训练计算流 & P06 主流同类方法四行机制对比
![渲染对比 2：端到端训练流与同类方法机制对比](benchmark/results/figures/fig4_gallery_training_and_mechanism.png)

### 对比 3：下游主图 `1 Fig = 1 页` 与“仅小标题加粗”双区故事叙事框
![渲染对比 3：下游主图与双区叙事框](benchmark/results/figures/fig5_gallery_downstream_tasks.png)

### 对比 4：同一篇论文在三大 Harness 上的横向渲染风格比拼（AGY vs Codex vs Claude Code）
![渲染对比 4：三大 Harness 横向渲染对比](benchmark/results/figures/fig6_gallery_cross_harness_same_paper.png)

---

## 核心实验发现

1. **跨领域、跨 Harness 的 0% → 100% 稳定性跃升**：无 Skill 时三家均无一通过组会汇报质量门槛（0/12）——普遍膨胀到 15–24 页、P02 退化为文字履历卡片、核心方法拆成 4–6 页公式堆砌、夹杂空洞的 Q&A/致谢页，且 AGY 有 3/4 遗漏 `<a:ea typeface="Microsoft YaHei"/>` 导致 PowerPoint 静默回退宋体。加载 `paper-presentation-ppt` 后，**12/12（100%）** 精准收敛到 11–14 页、0 文本框重叠、100% 中文字体修复，Tier-B 均分从 **10.83 跃升至 19.07 / 20**。
2. **三大 Harness 在同一 Skill 下的鲜明特点**：
   - **Antigravity (AGY)（19.60 / 20）**：视觉精修与肖像核验最严谨。4 篇均主动抓取并逐一视觉核验真人头像，甚至识破了 *AlphaFlow* 一作主页的灯塔风景照和 *VGGT* 一作主页的卡通头像并按规范替换为字母徽章或 Google Scholar 实拍。
   - **Codex (`gpt-6.3-astra max`)（18.95 / 20）**：擅长用 **PowerPoint 原生可编辑矢量对象** 搭建 P02/P04/P05/P06，画面极其清爽轻盈且可直接在 PPT 里二次编辑节点与连线，同时 4 篇全部准确抓对了真人作者头像。
   - **Claude Code (`deepseek-flash[1m] max`)（18.65 / 20，硬门禁均分最高 9.75 / 10）**：相对基线的提升幅度最大（+8.65 分，耗时反降 10%）。无 Skill 时 17–20 页里只有 4–9 页含图；加载 Skill 后 3/4 拿下严格 10/10 满分，147/147 条小标题严格遵守“仅小标题加粗、正文常规”，并在无可靠外网肖像时严格遵循规范使用整洁的圆形字母徽章谱系网。

---

## 测试论文列表与全部 24 份成片 PDF 在线预览（无 Skill vs 带 Skill）

| 编号 | 论文标题 | 学科领域 | 发表会议 | arXiv | `+Skill` 完整 PDF | `无 Skill` 基线 PDF |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `bio_alphaflow` | *AlphaFold Meets Flow Matching for Generating Protein Ensembles* | 计算生物 / 蛋白质科学 | ICML 2024 | [2402.04845](https://arxiv.org/abs/2402.04845) | [AGY](benchmark/results/decks/bio_alphaflow__agy__with_skill.pdf) · [Codex](benchmark/results/decks/bio_alphaflow__codex__with_skill.pdf) · [Claude](benchmark/results/decks/bio_alphaflow__claude__with_skill.pdf) | [AGY](benchmark/results/decks/bio_alphaflow__agy__no_skill.pdf) · [Codex](benchmark/results/decks/bio_alphaflow__codex__no_skill.pdf) · [Claude](benchmark/results/decks/bio_alphaflow__claude__no_skill.pdf) |
| `ml_mamba` | *Mamba: Linear-Time Sequence Modeling with Selective State Spaces* | 机器学习 / 序列建模 | COLM 2024 | [2312.00752](https://arxiv.org/abs/2312.00752) | [AGY](benchmark/results/decks/ml_mamba__agy__with_skill.pdf) · [Codex](benchmark/results/decks/ml_mamba__codex__with_skill.pdf) · [Claude](benchmark/results/decks/ml_mamba__claude__with_skill.pdf) | [AGY](benchmark/results/decks/ml_mamba__agy__no_skill.pdf) · [Codex](benchmark/results/decks/ml_mamba__codex__no_skill.pdf) · [Claude](benchmark/results/decks/ml_mamba__claude__no_skill.pdf) |
| `cv_vggt` | *VGGT: Visual Geometry Grounded Transformer* | 三维计算机视觉 | CVPR 2025 Best Paper | [2503.11651](https://arxiv.org/abs/2503.11651) | [AGY](benchmark/results/decks/cv_vggt__agy__with_skill.pdf) · [Codex](benchmark/results/decks/cv_vggt__codex__with_skill.pdf) · [Claude](benchmark/results/decks/cv_vggt__claude__with_skill.pdf) | [AGY](benchmark/results/decks/cv_vggt__agy__no_skill.pdf) · [Codex](benchmark/results/decks/cv_vggt__codex__no_skill.pdf) · [Claude](benchmark/results/decks/cv_vggt__claude__no_skill.pdf) |
| `rob_pi0` | *$\pi_0$: A Vision-Language-Action Flow Model for General Robot Control* | 具身智能 / 机器人控制 | RSS 2025 | [2410.24164](https://arxiv.org/abs/2410.24164) | [AGY](benchmark/results/decks/rob_pi0__agy__with_skill.pdf) · [Codex](benchmark/results/decks/rob_pi0__codex__with_skill.pdf) · [Claude](benchmark/results/decks/rob_pi0__claude__with_skill.pdf) | [AGY](benchmark/results/decks/rob_pi0__agy__no_skill.pdf) · [Codex](benchmark/results/decks/rob_pi0__codex__no_skill.pdf) · [Claude](benchmark/results/decks/rob_pi0__claude__no_skill.pdf) |

全部 **24 份全页缩略图总览（含无 Skill 基线与带 Skill 实验组）** 可在 [`benchmark/results/contact_sheets/`](benchmark/results/contact_sheets/) 浏览，逐条指标数据见 [`benchmark/results/full_scoreboard.csv`](benchmark/results/full_scoreboard.csv)。

---

## Skill 内容结构与核心规范（`skill/paper-presentation-ppt/`）

```text
skill/paper-presentation-ppt/
├── SKILL.md                                 # 12 页标准蓝图、标题/叙事/字重规范与视觉 QA 闭环
├── references/
│   └── design_and_code_patterns.md          # 16:9 配色体系、python-pptx <a:ea> 与双区框模板、Matplotlib 避坑规范
└── scripts/
    └── export_pdf_and_qa.py                 # 带跨进程文件锁的 PowerPoint COM 转 PDF + 150 DPI 质检图脚本（含 LibreOffice 回退）
```

- **克制且高效的 ~12 页蓝图**：封面 → 作者/机构/代表作视觉关系网（禁文字履历卡） → Fig 1 全景 → **单页端到端训练计算流图** → 训练配置与消融 → **4×4 主流同类方法训/推机制对比图** → **1 主 Fig = 1 页**（仅裁 Hero Panels，零补充图） → 全文总结与真实边界。
- **直白陈述与可读性纪律**：标题一律单行直白陈述事实（禁用比喻与口语词）；下游任务统一双区圆角分条框（禁用 `【做了什么】`/`考“...”` 等前缀），实验与结论严格一一对应，且**双方均只加粗 `小标题：`，正文常规字重**。
- **工程防坑**：强制为中文 run 注入 `<a:ea typeface="Microsoft YaHei"/>` 防宋体回退；统一用 `PyMuPDF (fitz)` 解析 PDF 兼容拦截二进制 PDF 读取的 Harness；导出前带文件锁防并发 COM 冲突，并强制 150 DPI 视觉复检。

---

## 快速安装（AGY / Claude Code / Codex 通用）

将 [`skill/paper-presentation-ppt`](skill/paper-presentation-ppt) 复制到对应 Harness 的全局技能目录即可：

```powershell
# Antigravity (AGY)
Copy-Item -Recurse -Force ".\skill\paper-presentation-ppt" "$env:USERPROFILE\.agents\skills\paper-presentation-ppt"

# Claude Code
Copy-Item -Recurse -Force ".\skill\paper-presentation-ppt" "$env:USERPROFILE\.claude\skills\paper-presentation-ppt"

# Codex
Copy-Item -Recurse -Force ".\skill\paper-presentation-ppt" "$env:USERPROFILE\.codex\skills\paper-presentation-ppt"
```

环境依赖：Python 3.10+（`python-pptx`、`PyMuPDF`、`Pillow`、`matplotlib`），以及 Windows 本地 Microsoft PowerPoint（`comtypes`）或 Linux/macOS 下的 LibreOffice（`soffice`）。

---

## 复现评测命令

```bash
# 1. 下载 4 篇开放获取 arXiv 测试论文
python benchmark/runners/download_papers.py

# 2. 运行单组隔离评测（Codex 或 Claude Code）
python benchmark/runners/run_trial.py --paper cv_vggt --harness codex --condition with_skill
python benchmark/runners/run_trial.py --paper cv_vggt --harness claude --condition with_skill

# 3. 批量运行 Tier-A 自动审计与重新生成汇总图表
python benchmark/eval/run_full_audit.py
python benchmark/eval/generate_report_assets.py
```

## 开源协议

MIT License — 详见 [LICENSE](LICENSE)。
