#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""verify_doc_sync.py — reports/benchmark.json 의 숫자와 문서(README·BENCHMARK_REPORT·EVIDENCE·index.html)를 대조한다."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--gate", action="store_true")
    args = ap.parse_args()
    r = json.loads((ROOT / "reports" / "benchmark.json").read_text(encoding="utf-8"))
    b, a, d = r["systems"]["before"], r["systems"]["after"], r["deltas"]
    tokens = [
        f"{r['meta']['letters']}통", f"{r['meta']['blanks']}곳",
        f"{b['top_k_recall_pct']}%", f"{a['top_k_recall_pct']}%",
        f"{b['top1_recall_pct']}%", f"{a['top1_recall_pct']}%",
        f"{b['mrr']}", f"{a['mrr']}", f"{b['evidence_pct']}%", f"{a['evidence_pct']}%",
        f"{b['time_min']}분", f"{a['time_min']}분", f"{d['time_saved_min']}분",
        f"{d['time_reduction_pct']}%", f"{d['time_ratio']}배",
        f"{d['top_k_gain_pct']}%p", f"{d['top1_gain_pct']}%p",
        f"{a['top1_hits']}/{r['meta']['blanks']}", f"{a['top_k_hits']}/{r['meta']['blanks']}",
    ]
    problems = []
    for name in ("README.md", "BENCHMARK_REPORT.md", "EVIDENCE.md", "index.html"):
        text = (ROOT / name).read_text(encoding="utf-8")
        for tok in tokens:
            if tok not in text:
                problems.append(f"{name}: '{tok}' 없음")
    for p in problems:
        print("FAIL " + p)
    print(f"어긋남 {len(problems)}")
    if args.gate:
        return 1 if problems else 0
    return 0


if __name__ == "__main__":
    sys.exit(main())
