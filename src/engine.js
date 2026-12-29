/* 빈칸지기 — 빈칸(□) 추정 평가 엔진 (브라우저용, 외부 호출 없음).
 * scripts/engine_py.py 와 같은 규칙이다. 원문 □는 덮지 않고 가설 층만 다룬다.
 */
(function (global) {
  "use strict";

  const EVIDENCE_TYPES = ["관용구·투식", "시대 표기", "문맥", "인명"];
  const CONFIDENCE = ["높음", "중간", "낮음"];

  function sortedCandidates(blank) {
    return blank.candidates.slice().sort((a, b) => a.rank - b.rank);
  }

  function topK(blank, k) {
    return sortedCandidates(blank).slice(0, k === undefined ? 3 : k).map((c) => c.text);
  }

  function rankOf(blank, text) {
    const c = sortedCandidates(blank).find((x) => x.text === text);
    return c ? c.rank : null;
  }

  /** 직접 넣어 본 글자 확인 — 맞으면 몇 번째 후보인지, 아니면 null. 원문은 바꾸지 않는다. */
  function guess(blank, text) {
    const t = (text || "").trim();
    if (!t) return { ok: false, rank: null };
    const r = rankOf(blank, t);
    return { ok: r !== null, rank: r };
  }

  function confidenceClass(conf) {
    return conf === "높음" ? "high" : (conf === "중간" ? "mid" : "low");
  }

  global.BinjanEngine = { EVIDENCE_TYPES, CONFIDENCE, sortedCandidates, topK, rankOf, guess, confidenceClass };
})(window);
