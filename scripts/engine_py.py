# -*- coding: utf-8 -*-
"""빈칸지기 — 빈칸(□) 추정 평가 엔진 (Python).

브라우저의 src/engine.js 와 같은 규칙이다. 원칙은 archive-tools 의 curation_lacuna 에서
가져왔다 — 원문 □는 절대 덮지 않고, 후보·근거 유형·신뢰도·미확정 경고를 붙인 가설 층만 낸다.
"""
from __future__ import annotations

EVIDENCE_TYPES = ["관용구·투식", "시대 표기", "문맥", "인명"]
CONFIDENCE = ["높음", "중간", "낮음"]
BASELINE_GUESS = "이"  # Before — 문맥 없이 현대어 최빈 조사 하나로 채워 본다


def sorted_candidates(blank):
    return sorted(blank["candidates"], key=lambda c: c["rank"])


def top_k(blank, k=3):
    return [c["text"] for c in sorted_candidates(blank)[:k]]


def rank_of_gold(blank):
    for c in sorted_candidates(blank):
        if c["text"] == blank["gold"]:
            return c["rank"]
    return None


def evaluate(blanks, k=3):
    """top-k 재현율 · top-1 재현율 · MRR · 근거 유형 적중 · Before(단순 규칙) 지표."""
    n = len(blanks)
    topk = sum(1 for b in blanks if b["gold"] in top_k(b, k))
    top1 = sum(1 for b in blanks if rank_of_gold(b) == 1)
    mrr = sum(1.0 / rank_of_gold(b) for b in blanks if rank_of_gold(b)) / n if n else 0.0
    evid = sum(1 for b in blanks if sorted_candidates(b)[0]["evidence_type"] == b["expert_evidence"])
    # Before: 문맥 없이 '이' 하나만 제시
    base_hits = sum(1 for b in blanks if b["gold"] == BASELINE_GUESS)
    base_evid = sum(1 for b in blanks if b["expert_evidence"] == "관용구·투식" and BASELINE_GUESS == b["gold"])
    return {
        "n": n,
        "after": {
            "top_k_hits": topk, "top_k_recall_pct": round(100.0 * topk / n, 1),
            "top1_hits": top1, "top1_recall_pct": round(100.0 * top1 / n, 1),
            "mrr": round(mrr, 3), "evidence_hits": evid, "evidence_pct": round(100.0 * evid / n, 1),
        },
        "before": {
            "top_k_hits": base_hits, "top_k_recall_pct": round(100.0 * base_hits / n, 1),
            "top1_hits": base_hits, "top1_recall_pct": round(100.0 * base_hits / n, 1),
            "mrr": round(1.0 * base_hits / n, 3), "evidence_hits": base_evid,
            "evidence_pct": round(100.0 * base_evid / n, 1),
        },
    }
