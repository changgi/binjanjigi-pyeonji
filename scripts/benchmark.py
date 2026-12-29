#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""benchmark.py — 가상 한글 편지 3통 · 빈칸 12곳으로 before(단순 규칙) vs after(빈칸지기 로직)를 실측한다.

    python3 scripts/benchmark.py              # 7회 반복 → reports/benchmark.json
    python3 scripts/benchmark.py --gate --no-write

숫자는 이 스크립트의 출력에서만 나온다. 내부 시나리오 실측이며 실사용자 수가 아니다.
소요 시간은 TIME_MODEL(가정)로 계산한 모델값이다.
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))

import engine_py as eng  # noqa: E402

TIME_MODEL = {
    "before": [
        {"label": "빈칸 12곳 문맥 찾아 읽기 (12 × 90초)", "seconds": 12 * 90},
        {"label": "옛 표기·사전 확인 (12 × 45초)", "seconds": 12 * 45},
        {"label": "한 곳씩 판단해 적기 (12 × 15초)", "seconds": 12 * 15},
    ],
    "after": [
        {"label": "빈칸 12곳 눌러 후보·근거 확인 (12 × 12초)", "seconds": 12 * 12},
        {"label": "읽기 돋보기로 원문 훑기 · 정리", "seconds": 36},
    ],
    "note": "곳별 초는 가정한 모델값이다(실제 후손이 읽는 시간을 초시계로 잰 값 아님).",
}
REPEAT = 7


def load_data():
    return json.loads((ROOT / "data" / "letters.json").read_text(encoding="utf-8"))


def run_once(data):
    blanks = data["blanks"]
    ev = eng.evaluate(blanks, k=3)
    rows = []
    for b in blanks:
        rows.append({
            "id": b["id"], "gold": b["gold"], "rank": eng.rank_of_gold(b),
            "top3": eng.top_k(b, 3),
            "top1_hit": eng.rank_of_gold(b) == 1, "top3_hit": b["gold"] in eng.top_k(b, 3),
            "evidence": eng.sorted_candidates(b)[0]["evidence_type"], "expert_evidence": b["expert_evidence"],
            "evidence_hit": eng.sorted_candidates(b)[0]["evidence_type"] == b["expert_evidence"],
            "before_guess": eng.BASELINE_GUESS, "before_hit": b["gold"] == eng.BASELINE_GUESS,
        })
    return {"eval": ev, "rows": rows}


def secs(key):
    return sum(x["seconds"] for x in TIME_MODEL[key])


def build_report():
    data = load_data()
    runs = [run_once(data) for _ in range(REPEAT)]
    first = runs[0]
    identical = all(r == first for r in runs)
    a, b = first["eval"]["after"], first["eval"]["before"]
    bsec, asec = secs("before"), secs("after")
    report = {
        "schema": "benchmark-report.v1",
        "project": "binjanjigi-pyeonji",
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "meta": {
            "letters": data["meta"]["letters"], "blanks": data["meta"]["blanks"],
            "candidates_per_blank": 3, "repeat_runs": REPEAT, "identical_across_runs": identical,
            "note": "가상 편지 3통·빈칸 12곳 내부 실측 — 실사용자 수 아님. 소요 시간은 TIME_MODEL 가정에 따른 모델값. 고증 아님.",
        },
        "systems": {
            "before": {
                "label": "단순 규칙 — 문맥 없이 현대어 최빈 조사 '이' 하나로 채워 본다",
                "top_k_hits": b["top_k_hits"], "top_k_recall_pct": b["top_k_recall_pct"],
                "top1_hits": b["top1_hits"], "top1_recall_pct": b["top1_recall_pct"],
                "mrr": b["mrr"], "evidence_hits": b["evidence_hits"], "evidence_pct": b["evidence_pct"],
                "time_sec": bsec, "time_min": round(bsec / 60.0, 1),
            },
            "after": {
                "label": "빈칸지기 — 빈칸 클릭 → 후보 3안·근거 유형·신뢰도·읽기 돋보기",
                "top_k_hits": a["top_k_hits"], "top_k_recall_pct": a["top_k_recall_pct"],
                "top1_hits": a["top1_hits"], "top1_recall_pct": a["top1_recall_pct"],
                "mrr": a["mrr"], "evidence_hits": a["evidence_hits"], "evidence_pct": a["evidence_pct"],
                "time_sec": asec, "time_min": round(asec / 60.0, 1),
            },
        },
        "deltas": {
            "top_k_gain_pct": round(a["top_k_recall_pct"] - b["top_k_recall_pct"], 1),
            "top1_gain_pct": round(a["top1_recall_pct"] - b["top1_recall_pct"], 1),
            "mrr_gain": round(a["mrr"] - b["mrr"], 3),
            "time_saved_sec": bsec - asec,
            "time_saved_min": round((bsec - asec) / 60.0, 1),
            "time_reduction_pct": round(100.0 * (bsec - asec) / bsec, 1),
            "time_ratio": round(bsec / asec, 1),
        },
        "time_model": TIME_MODEL,
        "rows": first["rows"],
    }
    return report


def gate_checks(report):
    b, a, d = report["systems"]["before"], report["systems"]["after"], report["deltas"]
    checks = [
        ("편지 3통 · 빈칸 12곳", report["meta"]["letters"] == 3 and report["meta"]["blanks"] == 12,
         f"{report['meta']['letters']}통 · {report['meta']['blanks']}곳"),
        ("after top-3 12/12", a["top_k_hits"] == 12, f"{a['top_k_hits']}/12"),
        ("after top-1 9/12", a["top1_hits"] == 9, f"{a['top1_hits']}/12"),
        ("after 근거 12/12", a["evidence_hits"] == 12, f"{a['evidence_hits']}/12"),
        ("before < after 재현율", b["top_k_recall_pct"] < a["top_k_recall_pct"], f"{b['top_k_recall_pct']}% < {a['top_k_recall_pct']}%"),
        ("7회 동일 · 시간 30.0 → 3.0분", report["meta"]["identical_across_runs"] and b["time_min"] == 30.0 and a["time_min"] == 3.0,
         f"{b['time_min']} → {a['time_min']}분"),
    ]
    ok = all(c[1] for c in checks)
    for name, passed, ev in checks:
        print(("PASS  " if passed else "FAIL  ") + name + (f" — {ev}" if ev else ""))
    print(f"게이트 {sum(1 for c in checks if c[1])}/{len(checks)} · " + ("PASS" if ok else "FAIL"))
    return ok


def print_table(report):
    b, a = report["systems"]["before"], report["systems"]["after"]
    print(f"\n가상 편지 {report['meta']['letters']}통 · 빈칸 {report['meta']['blanks']}곳 · {report['meta']['repeat_runs']}회 반복 · 동일 {report['meta']['identical_across_runs']}")
    print(f"{'시스템':<52}{'top-3 재현율':>12}{'top-1':>9}{'MRR':>8}{'근거 적중':>9}{'소요':>9}")
    for s in (b, a):
        print(f"{s['label']:<52}{s['top_k_recall_pct']:>10}%{s['top1_recall_pct']:>8}%{s['mrr']:>8}{s['evidence_pct']:>8}%{s['time_min']:>7}분")
    d = report["deltas"]
    print(f"\ntop-3 재현율 {d['top_k_gain_pct']}%p 향상 · top-1 {d['top1_gain_pct']}%p · MRR {d['mrr_gain']} · 시간 {d['time_saved_min']}분 절약({d['time_reduction_pct']}% 단축, {d['time_ratio']}배)")
    print("※ 가상 편지 내부 실측, 실사용자 수 아님. 시간은 TIME_MODEL 가정 모델값. 고증 아님.")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--gate", action="store_true")
    ap.add_argument("--no-write", action="store_true")
    args = ap.parse_args()
    report = build_report()
    if not args.no_write:
        out = ROOT / "reports" / "benchmark.json"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(report, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print(f"wrote {out}")
    print_table(report)
    if args.gate:
        return 0 if gate_checks(report) else 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
