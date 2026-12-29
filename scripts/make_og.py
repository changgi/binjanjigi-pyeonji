#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""make_og.py — 공유 카드(OG 이미지 1200×630)를 Chromium 으로 그려 docs/screenshots/og-cover.png 로 저장한다."""
from __future__ import annotations

from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "screenshots" / "og-cover.png"

HTML = """<!doctype html><html lang="ko"><head><meta charset="utf-8"><style>
* { box-sizing: border-box; margin: 0; padding: 0; }
body { width: 1200px; height: 630px; background: #f8f2e4; color: #241c12;
  font-family: "Noto Sans CJK KR", "Noto Sans KR", sans-serif; padding: 52px 64px 44px;
  display: flex; flex-direction: column; justify-content: space-between; border-left: 22px solid #8c3b22; }
.eyebrow { display: inline-block; background: #3a2f22; color: #f8f2e4; font-weight: 800; font-size: 24px;
  padding: 8px 18px; border-radius: 999px; letter-spacing: .02em; width: fit-content; }
h1 { font-family: "Noto Serif CJK KR", "Noto Serif KR", serif; font-size: 56px; line-height: 1.24; letter-spacing: -.02em; margin-top: 26px; }
h1 em { font-style: normal; color: #8c3b22; }
.sub { font-size: 29px; font-weight: 700; color: #5a4a35; margin-top: 18px; }
.nums { display: flex; gap: 16px; margin-top: 22px; }
.num { background: #fffbf0; border: 2px solid #d3c3a3; border-radius: 16px; padding: 12px 20px; }
.num b { display: block; font-family: "Noto Serif CJK KR", serif; font-size: 38px; color: #3a2f22; }
.num span { font-size: 21px; color: #44514b; font-weight: 700; }
.foot { display: flex; justify-content: space-between; font-size: 22px; color: #44514b; font-weight: 700; }
</style></head><body>
<div>
  <div class="eyebrow">AI 불씨 타산지석 3호 · 고문서 빈칸 읽기</div>
  <h1>30년 묵은 한글 편지의 빈칸 12자,<br><em>3분에 읽다</em> — 빈칸지기</h1>
  <p class="sub">이재훈(72세)이 □ 단추를 누르면 후보 3안·근거(문맥·시대 표기·인명)·신뢰도가 나옵니다.</p>
  <div class="nums">
    <div class="num"><b>30분 → 3분</b><span>읽기 소요</span></div>
    <div class="num"><b>0.0% → 100.0%</b><span>top-3 재현율 (12곳)</span></div>
    <div class="num"><b>top-1 75.0%</b><span>MRR 0.861</span></div>
  </div>
</div>
<div class="foot"><span>changgi.github.io/binjanjigi-pyeonji</span><span>가상 편지 내부 실측 · 실사용자 수 아님 · 고증 아님</span></div>
</body></html>"""


def main() -> int:
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        b = p.chromium.launch(args=["--no-sandbox", "--disable-dev-shm-usage", "--disable-gpu"])
        pg = b.new_page(viewport={"width": 1200, "height": 630}, device_scale_factor=1)
        pg.set_content(HTML, wait_until="load")
        pg.wait_for_timeout(300)
        pg.screenshot(path=str(OUT), clip={"x": 0, "y": 0, "width": 1200, "height": 630})
        b.close()
    print("wrote", OUT, OUT.stat().st_size, "bytes")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
