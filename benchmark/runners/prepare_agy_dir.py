#!/usr/bin/env python3
"""Prepare isolated run directories for AGY subagent trials."""

import json
import os
import shutil
import sys

BENCH_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def prepare(paper_id, condition):
    papers = {p["id"]: p for p in json.load(open(os.path.join(BENCH_ROOT, "papers.json"), encoding="utf-8"))}
    paper = papers[paper_id]
    src_pdf = os.path.join(BENCH_ROOT, "papers", paper["filename"])
    run_dir = os.path.join(BENCH_ROOT, "runs", paper_id, f"agy__{condition}")
    if os.path.exists(run_dir):
        shutil.rmtree(run_dir)
    os.makedirs(os.path.join(run_dir, "_work"), exist_ok=True)
    shutil.copy2(src_pdf, os.path.join(run_dir, "source.pdf"))
    print(run_dir)


if __name__ == "__main__":
    for pid in sys.argv[2:]:
        prepare(pid, sys.argv[1])
