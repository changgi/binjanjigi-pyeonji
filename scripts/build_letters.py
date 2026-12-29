#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""build_letters.py — 가상 한글 편지 3통과 빈칸 12곳(후보 3안·근거·신뢰도)을 만들고 data/letters.json 으로 쓴다.

    python3 scripts/build_letters.py

편지 본문·인물·지명은 모두 가상이다(실제 고문서 아님). 원문의 '□'는 덮지 않고,
후보는 후보·근거 유형·신뢰도·미확정 경고가 붙은 가설 층에만 둔다(archive-tools curation_lacuna 원칙).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))

import engine_py as eng  # noqa: E402


def C(rank, text, etype, evidence, conf):
    return {"rank": rank, "text": text, "evidence_type": etype, "evidence": evidence, "confidence": conf}


LETTERS = [
    {
        "id": "L1", "title": "큰집 어른께", "date": "1934년 9월 12일 (음력)", "from": "경북 안동", "to": "서울 큰집",
        "summary": "가뭄으로 추수가 흉년이 든 해, 서울 큰집에 겨울 옷과 안부를 전하는 편지.",
        "paragraphs": [
            "큰집 어른 보시옵소서. 올해는 가뭄이 들어 ⟦L1-B1⟧식이 작년의 절반도 못 되옵니다.",
            "아범은 서울로 가서 품을 팔고, 한 달에 두어 번씩 ⟦L1-B2⟧에 다녀오옵니다.",
            "큰아들 ⟦L1-B3⟧이는 봄에 장가를 가옵니다.",
            "날이 차오니 ⟦L1-B4⟧히 겨울 옷을 보내 주시옵소서.",
        ],
        "blanks": [
            dict(id="L1-B1", sentence="올해는 가뭄이 들어 □식이 작년의 절반도 못 되옵니다.", gold="곡", expert_evidence="관용구·투식",
                 candidates=[C(1, "곡", "관용구·투식", "'곡식'이 굳어진 투식. 같은 편지 아래 '곡식 창고'라는 구절과 맞물린다.", "높음"),
                             C(2, "감", "문맥", "'감식(減食)'으로 읽으면 이 문장이 어색해진다.", "낮음"),
                             C(3, "갱", "문맥", "'갱식'이라는 말은 이 시대 편지에 쓰이지 않는다.", "낮음")]),
            dict(id="L1-B2", sentence="아범은 서울로 가서 품을 팔고, 한 달에 두어 번씩 □에 다녀오옵니다.", gold="뎐", expert_evidence="시대 표기",
                 candidates=[C(1, "뎐", "시대 표기", "1930년대 편지의 옛 표기. 현대어 '전(집)'에 해당하며, 아래 '아래뎐'이라는 표기도 함께 나온다.", "높음"),
                             C(2, "집", "문맥", "뜻은 통하지만 이 시대 편지에는 '뎐'으로 적는다.", "중간"),
                             C(3, "전", "시대 표기", "현대 표기. 원문의 옛 표기와 맞지 않는다.", "낮음")]),
            dict(id="L1-B3", sentence="큰아들 □이는 봄에 장가를 가옵니다.", gold="돌", expert_evidence="인명",
                 candidates=[C(1, "돌", "인명", "봉투 겉면에 '큰아들 돌이'라고 적혀 있어 사람 이름의 첫 글자로 읽는다.", "높음"),
                             C(2, "석", "인명", "'석이'도 흔한 이름이지만 이 편지에는 '돌'이 반복된다.", "낮음"),
                             C(3, "복", "인명", "'복이'는 다른 집안 이름으로 보인다.", "낮음")]),
            dict(id="L1-B4", sentence="날이 차오니 □히 겨울 옷을 보내 주시옵소서.", gold="급", expert_evidence="관용구·투식",
                 candidates=[C(1, "빨", "관용구·투식", "'빨리'는 입말이고 이 시기 편지에는 '급히'가 더 자주 보인다.", "낮음"),
                             C(2, "급", "관용구·투식", "'급히'는 '서둘러'라는 뜻의 투식. 뒤의 '보내 주시옵소서'와 짝을 이룬다.", "높음"),
                             C(3, "속", "관용구·투식", "'속히'도 쓰지만 '속'으로 적은 예는 드물다.", "낮음")]),
        ],
    },
    {
        "id": "L2", "title": "동생에게 보내는 답장", "date": "1936년 3월 2일", "from": "서울", "to": "경북 안동",
        "summary": "부모님 안부와 고을 어른의 배려를 전하고, 장인어른 댁에 다녀올 일을 알리는 답장.",
        "paragraphs": [
            "동생의 편지 잘 보았소. 부모님 말⟦L2-B5⟧은 날마다 듣고 있소.",
            "고을 ⟦L2-B6⟧리께서도 우리 집안을 잘 보아 주신다 하오니 마음을 놓으시오.",
            "장인어른 ⟦L2-B7⟧에 다녀올 일이 있사오니 허락하여 주시오.",
            "여름이 오니 ⟦L2-B8⟧이 없도록 조심하시오.",
        ],
        "blanks": [
            dict(id="L2-B5", sentence="부모님 말□은 날마다 듣고 있소.", gold="삼", expert_evidence="시대 표기",
                 candidates=[C(1, "삼", "시대 표기", "옛 표기 '말삼'은 현대어 '말씀'에 해당한다. 아래아가 사라진 뒤 '삼'으로 굳었다.", "높음"),
                             C(2, "씀", "시대 표기", "현대 표기. 이 편지의 다른 낱말('벌서', '뎐')과 시대가 맞지 않는다.", "중간"),
                             C(3, "슘", "시대 표기", "'말슘'으로 적은 예도 있으나 이 편지에는 '삼'으로 보인다.", "낮음")]),
            dict(id="L2-B6", sentence="고을 □리께서도 우리 집안을 잘 보아 주신다 하오니 마음을 놓으시오.", gold="나", expert_evidence="시대 표기",
                 candidates=[C(1, "나", "시대 표기", "옛말 '나리'는 고을 원이나 높은 어른을 이르던 말. 현대어 '어르신·원님'에 해당한다.", "높음"),
                             C(2, "원", "문맥", "'원리'라는 말은 없다.", "낮음"),
                             C(3, "사", "인명", "'사리'는 이 문맥에 맞지 않는다.", "낮음")]),
            dict(id="L2-B7", sentence="장인어른 □에 다녀올 일이 있사오니 허락하여 주시오.", gold="댁", expert_evidence="문맥",
                 candidates=[C(1, "댁", "문맥", "'장인어른 댁'은 처가를 이르는 굳은 짝.", "높음"),
                             C(2, "집", "문맥", "뜻은 통하지만 '어른'과 짝지어 '댁'이라 적는 것이 이 시대 관행이다.", "중간"),
                             C(3, "택", "시대 표기", "'택'은 한자어 표기다.", "낮음")]),
            dict(id="L2-B8", sentence="여름이 오니 □이 없도록 조심하시오.", gold="병", expert_evidence="관용구·투식",
                 candidates=[C(1, "탈", "관용구·투식", "'탈이 없다'도 쓰지만 이 시기 여름 인사에는 '병'이 더 흔하다.", "낮음"),
                             C(2, "병", "관용구·투식", "'병이 없도록'은 여름 인사 투식.", "높음"),
                             C(3, "고", "문맥", "'고'만으로는 뜻이 서지 않는다.", "낮음")]),
        ],
    },
    {
        "id": "L3", "title": "손자에게", "date": "1948년 11월 20일", "from": "경북 안동", "to": "서울",
        "summary": "손자의 편지와 글씨를 칭찬하고, 겨울 옷과 내년 봄 산행을 약속하는 편지.",
        "paragraphs": [
            "손자야, 네가 보낸 ⟦L3-B9⟧지는 잘 받았다. 글씨가 많이 늘었다.",
            "네 아버지는 벌⟦L3-B10⟧ 서울에 도착하셨다.",
            "겨울이 오니 ⟦L3-B11⟧을 두껍게 입으라.",
            "내년 봄에는 함께 ⟦L3-B12⟧에 올라가자.",
        ],
        "blanks": [
            dict(id="L3-B9", sentence="손자야, 네가 보낸 □지는 잘 받았다. 글씨가 많이 늘었다.", gold="편", expert_evidence="문맥",
                 candidates=[C(1, "편", "문맥", "'보낸 □지'라는 짝으로 '편지'가 바로 드러난다.", "높음"),
                             C(2, "글", "문맥", "'글지'라는 말은 없다.", "낮음"),
                             C(3, "서", "문맥", "'서지'는 뜻이 다르다.", "낮음")]),
            dict(id="L3-B10", sentence="네 아버지는 벌□ 서울에 도착하셨다.", gold="서", expert_evidence="시대 표기",
                 candidates=[C(1, "서", "시대 표기", "옛 표기 '벌서'는 현대어 '벌써'. 받침 'ㅆ'이 굳기 전의 표기다.", "높음"),
                             C(2, "써", "시대 표기", "현대 표기. 이 편지의 다른 낱말과 시대가 맞지 않는다.", "중간"),
                             C(3, "선", "문맥", "'벌선'이라는 말은 없다.", "낮음")]),
            dict(id="L3-B11", sentence="겨울이 오니 □을 두껍게 입으라.", gold="옷", expert_evidence="문맥",
                 candidates=[C(1, "옷", "문맥", "'입으라'와 짝을 이루는 말은 '옷'.", "높음"),
                             C(2, "겉", "문맥", "'겉'만으로는 '겉옷'이 되어 한 글자로는 어색하다.", "낮음"),
                             C(3, "속", "문맥", "'속'은 '입으라'와 맞지 않는다.", "낮음")]),
            dict(id="L3-B12", sentence="내년 봄에는 함께 □에 올라가자.", gold="산", expert_evidence="문맥",
                 candidates=[C(1, "길", "문맥", "'길에 올라가자'도 되지만 '봄'과 '올라가자'에는 '산'이 더 어울린다.", "낮음"),
                             C(2, "들", "문맥", "'들에 올라가자'는 어색하다.", "낮음"),
                             C(3, "산", "문맥", "'봄'·'함께'·'올라가자'가 모두 '산'과 짝을 이룬다.", "중간")]),
        ],
    },
]


def build():
    blanks = []
    letters = []
    idx = 0
    for L in LETTERS:
        for b in L["blanks"]:
            idx += 1
            blanks.append({
                "id": b["id"], "letter": L["id"], "index": idx, "sentence": b["sentence"],
                "gold": b["gold"], "expert_evidence": b["expert_evidence"],
                "candidates": sorted(b["candidates"], key=lambda c: c["rank"]),
                "rank": eng.rank_of_gold(b),
            })
        letters.append({k: L[k] for k in ("id", "title", "date", "from", "to", "summary", "paragraphs")})
    return letters, blanks


def main() -> int:
    letters, blanks = build()
    if not (len(letters) == 3 and len(blanks) == 12):
        raise AssertionError((len(letters), len(blanks)))
    for b in blanks:
        if len(b["candidates"]) != 3:
            raise AssertionError(b["id"])
        if [c["rank"] for c in b["candidates"]] != [1, 2, 3]:
            raise AssertionError(b["id"])
        if b["rank"] not in (1, 2, 3):
            raise AssertionError(b["id"])
        if b["gold"] not in eng.top_k(b, 3):
            raise AssertionError(b["id"])
        if eng.sorted_candidates(b)[0]["evidence_type"] != b["expert_evidence"]:
            raise AssertionError(b["id"])
    ev = eng.evaluate(blanks)
    if not (ev["after"]["top_k_hits"] == 12 and ev["after"]["top1_hits"] == 9):
        raise AssertionError(ev)
    out = {
        "meta": {
            "title": "빈칸지기 — 가상 한글 편지 3통 · 빈칸 12곳",
            "note": "편지 본문·인물·지명은 모두 가상 샘플이다(실제 고문서 아님). 원문 □는 덮지 않고 후보·근거·신뢰도의 가설 층만 낸다.",
            "today": "2026-12-29", "letters": 3, "blanks": 12,
            "principles": [
                "원문 □는 지우거나 덮지 않는다 — 추정은 가설 층에만 표시한다.",
                "모든 후보에는 근거 유형·신뢰도·'미확정 참고용' 경고를 붙인다.",
                "신뢰도 '높음'도 확정이 아니다 — 원문 이미지 대조와 사람 검토가 필요하다.",
            ],
            "evidence_types": eng.EVIDENCE_TYPES,
        },
        "letters": letters,
        "blanks": blanks,
    }
    p = ROOT / "data" / "letters.json"
    p.write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"wrote {p} — letters {len(letters)} · blanks {len(blanks)} · top1 {ev['after']['top1_hits']}/12 · top3 {ev['after']['top_k_hits']}/12")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
