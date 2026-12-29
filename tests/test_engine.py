# -*- coding: utf-8 -*-
"""tests/test_engine.py — 빈칸지기 평가 엔진 단위 시험 (python3 -m unittest)."""
from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import engine_py as eng  # noqa: E402

DATA = json.loads((ROOT / "data" / "letters.json").read_text(encoding="utf-8"))
BLANKS = DATA["blanks"]
LETTERS = DATA["letters"]


class TestData(unittest.TestCase):
    def test_letters_and_blanks(self):
        self.assertEqual(DATA["meta"]["letters"], 3)
        self.assertEqual(DATA["meta"]["blanks"], 12)
        self.assertEqual(len(LETTERS), 3)
        self.assertEqual(len(BLANKS), 12)

    def test_four_blanks_per_letter_marker(self):
        for L in LETTERS:
            text = "\n".join(L["paragraphs"])
            ids = [b["id"] for b in BLANKS if b["letter"] == L["id"]]
            self.assertEqual(len(ids), 4, L["id"])
            for i in ids:
                self.assertIn("⟦" + i + "⟧", text, i)

    def test_each_blank_has_three_candidates(self):
        for b in BLANKS:
            self.assertEqual(len(b["candidates"]), 3, b["id"])
            self.assertEqual([c["rank"] for c in b["candidates"]], [1, 2, 3], b["id"])
            for c in b["candidates"]:
                self.assertIn(c["evidence_type"], eng.EVIDENCE_TYPES)
                self.assertIn(c["confidence"], eng.CONFIDENCE)
                self.assertTrue(c["evidence"], b["id"])

    def test_gold_in_top3(self):
        for b in BLANKS:
            self.assertIn(b["gold"], eng.top_k(b, 3), b["id"])

    def test_rank_distribution(self):
        ranks = [eng.rank_of_gold(b) for b in BLANKS]
        self.assertEqual(ranks.count(1), 9)
        self.assertEqual(ranks.count(2), 2)
        self.assertEqual(ranks.count(3), 1)

    def test_blank_sentence_has_box(self):
        for b in BLANKS:
            self.assertIn("□", b["sentence"], b["id"])

    def test_all_gold_single_syllable(self):
        for b in BLANKS:
            self.assertEqual(len(b["gold"]), 1, b["id"])


class TestEvaluate(unittest.TestCase):
    def test_metrics(self):
        ev = eng.evaluate(BLANKS)
        a, b = ev["after"], ev["before"]
        self.assertEqual(a["top_k_hits"], 12)
        self.assertEqual(a["top_k_recall_pct"], 100.0)
        self.assertEqual(a["top1_hits"], 9)
        self.assertEqual(a["top1_recall_pct"], 75.0)
        self.assertEqual(a["mrr"], 0.861)
        self.assertEqual(a["evidence_hits"], 12)
        self.assertEqual(b["top_k_hits"], 0)
        self.assertEqual(b["top_k_recall_pct"], 0.0)
        self.assertEqual(b["mrr"], 0.0)

    def test_sorted_candidates_by_rank(self):
        b = {"candidates": [{"rank": 3, "text": "c"}, {"rank": 1, "text": "a"}, {"rank": 2, "text": "b"}]}
        self.assertEqual(eng.sorted_candidates(b)[0]["text"], "a")
        self.assertEqual(eng.top_k(b, 2), ["a", "b"])

    def test_rank_of_gold_missing(self):
        self.assertIsNone(eng.rank_of_gold({"candidates": [{"rank": 1, "text": "x"}], "gold": "y"}))

    def test_evidence_type_top1_matches_expert(self):
        for b in BLANKS:
            self.assertEqual(eng.sorted_candidates(b)[0]["evidence_type"], b["expert_evidence"], b["id"])

    def test_principles_present(self):
        self.assertGreaterEqual(len(DATA["meta"]["principles"]), 3)
        self.assertTrue(any("덮지 않는다" in p for p in DATA["meta"]["principles"]))


if __name__ == "__main__":
    unittest.main()
