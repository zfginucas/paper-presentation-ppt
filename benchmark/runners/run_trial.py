#!/usr/bin/env python3
"""Run a single isolated benchmark trial on Codex (gpt-6.3-astra, max) or Claude Code (deepseek-flash[1m], max)."""

import argparse
import json
import os
import shutil
import subprocess
import sys
import time

BENCH_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO_ROOT = os.path.dirname(BENCH_ROOT)


def prepare_run_dir(paper_id, harness, condition):
    papers = {p["id"]: p for p in json.load(open(os.path.join(BENCH_ROOT, "papers.json"), encoding="utf-8"))}
    if paper_id not in papers:
        raise KeyError(f"Unknown paper_id: {paper_id}")
    paper = papers[paper_id]
    src_pdf = os.path.join(BENCH_ROOT, "papers", paper["filename"])
    if not os.path.exists(src_pdf):
        raise FileNotFoundError(f"Missing paper PDF: {src_pdf}")

    run_dir = os.path.join(BENCH_ROOT, "runs", paper_id, f"{harness}__{condition}")
    if os.path.exists(run_dir):
        shutil.rmtree(run_dir)
    os.makedirs(os.path.join(run_dir, "_work"), exist_ok=True)
    shutil.copy2(src_pdf, os.path.join(run_dir, "source.pdf"))
    return paper, run_dir


def build_prompt(condition, harness):
    prompt_file = os.path.join(
        BENCH_ROOT, "prompts",
        "prompt_with_skill.md" if condition == "with_skill" else "prompt_baseline.md",
    )
    txt = open(prompt_file, encoding="utf-8").read().strip()
    if condition == "with_skill":
        if harness == "claude":
            skill_dir = os.path.expanduser(r"~\.claude\skills\paper-presentation-ppt")
        elif harness == "codex":
            skill_dir = os.path.expanduser(r"~\.codex\skills\paper-presentation-ppt")
        else:
            skill_dir = os.path.expanduser(r"~\.agents\skills\paper-presentation-ppt")
        txt += (
            f"\n\n补充路径提示：技能目录位于 `{skill_dir}`，"
            f"请优先读取其中的 `SKILL.md`、`references/design_and_code_patterns.md`，"
            f"并调用 `{os.path.join(skill_dir, 'scripts', 'export_pdf_and_qa.py')}` 导出同步 PDF 与质检图。"
        )
    return txt


def run_trial(paper_id, harness, condition, timeout_sec=1500):
    paper, run_dir = prepare_run_dir(paper_id, harness, condition)
    prompt = build_prompt(condition, harness)
    work_dir = os.path.join(run_dir, "_work")
    prompt_out = os.path.join(work_dir, "prompt.txt")
    with open(prompt_out, "w", encoding="utf-8") as f:
        f.write(prompt)

    stdout_log = os.path.join(work_dir, "harness_stdout.log")
    stderr_log = os.path.join(work_dir, "harness_stderr.log")
    final_msg = os.path.join(work_dir, "final_message.txt")

    if harness == "codex":
        codex_exe = shutil.which("codex.cmd") or shutil.which("codex.ps1") or shutil.which("codex")
        if not codex_exe:
            raise RuntimeError("codex CLI not found on PATH")
        if codex_exe.lower().endswith(".ps1"):
            cmd = [
                "pwsh", "-NoProfile", "-File", codex_exe,
                "exec",
                "-m", "gpt-6.3-astra",
                "-c", "model_reasoning_effort=max",
                "--dangerously-bypass-approvals-and-sandbox",
                "--skip-git-repo-check",
                "--ephemeral",
                "-C", run_dir,
                "--json",
                "-o", final_msg,
                "-",
            ]
        else:
            cmd = [
                codex_exe, "exec",
                "-m", "gpt-6.3-astra",
                "-c", "model_reasoning_effort=max",
                "--dangerously-bypass-approvals-and-sandbox",
                "--skip-git-repo-check",
                "--ephemeral",
                "-C", run_dir,
                "--json",
                "-o", final_msg,
                "-",
            ]
        model_label = "gpt-6.3-astra (max)"
    elif harness == "claude":
        claude_exe = shutil.which("claude")
        if not claude_exe:
            raise RuntimeError("claude CLI not found on PATH")
        cmd = [
            claude_exe,
            "-p",
            "--permission-mode", "bypassPermissions",
            "--model", "opus",
            "--effort", "max",
            "--no-session-persistence",
            "--output-format", "json",
        ]
        model_label = "deepseek-flash[1m] (max)"
    else:
        raise ValueError(f"Unsupported CLI harness: {harness}")

    t0 = time.time()
    status = "ok"
    returncode = None
    try:
        with open(stdout_log, "wb") as fo, open(stderr_log, "wb") as fe:
            proc = subprocess.run(
                cmd,
                input=prompt.encode("utf-8"),
                cwd=run_dir,
                stdout=fo,
                stderr=fe,
                timeout=timeout_sec,
            )
            returncode = proc.returncode
            if returncode != 0:
                status = f"exit_{returncode}"
    except subprocess.TimeoutExpired:
        status = "timeout"
        returncode = -1
    elapsed = round(time.time() - t0, 1)

    meta = {
        "paper_id": paper_id,
        "paper_title": paper["title"],
        "domain": paper["domain"],
        "venue": paper["venue"],
        "harness": harness,
        "model": model_label,
        "condition": condition,
        "status": status,
        "returncode": returncode,
        "elapsed_sec": elapsed,
        "timestamp": time.strftime("%Y-%m-%dT%H:%M:%S"),
    }
    with open(os.path.join(run_dir, "run_meta.json"), "w", encoding="utf-8") as f:
        json.dump(meta, f, indent=2, ensure_ascii=False)

    print(f"[{paper_id} | {harness} | {condition}] status={status} elapsed={elapsed}s dir={run_dir}")
    return meta


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--paper", required=True)
    ap.add_argument("--harness", required=True, choices=["codex", "claude"])
    ap.add_argument("--condition", required=True, choices=["no_skill", "with_skill"])
    ap.add_argument("--timeout", type=int, default=1500)
    args = ap.parse_args()
    run_trial(args.paper, args.harness, args.condition, timeout_sec=args.timeout)


if __name__ == "__main__":
    main()
