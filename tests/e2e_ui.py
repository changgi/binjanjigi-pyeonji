#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""tests/e2e_ui.py — 빈칸지기 화면을 실제 Chromium 으로 몰고 확인한다.

    python3 tests/e2e_ui.py --base http://127.0.0.1:8803 [--shots docs/screenshots]
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import engine_py as eng  # noqa: E402


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", default="http://127.0.0.1:8803")
    ap.add_argument("--shots", default="")
    ap.add_argument("--json", default="")
    args = ap.parse_args()
    base = args.base.rstrip("/")
    shots = Path(args.shots) if args.shots else None
    if shots:
        shots.mkdir(parents=True, exist_ok=True)

    data = json.loads((ROOT / "data" / "letters.json").read_text(encoding="utf-8"))
    blanks = data["blanks"]
    results = []

    def note(ok, name, detail=""):
        results.append({"ok": bool(ok), "name": name, "detail": detail})
        print(("PASS  " if ok else "FAIL  ") + name + (f" — {detail}" if detail else ""))

    with sync_playwright() as p:
        browser = p.chromium.launch(args=["--no-sandbox", "--disable-dev-shm-usage", "--disable-gpu"])
        ctx = browser.new_context(viewport={"width": 1366, "height": 900}, device_scale_factor=1)
        page = ctx.new_page()
        errors = []
        page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
        page.on("pageerror", lambda e: errors.append("pageerror: " + str(e)))
        page.goto(base + "/", wait_until="networkidle")

        note(page.locator("h1").count() == 1, "h1 하나", str(page.locator("h1").count()))
        note(page.locator(".tab").count() == 3, "편지 탭 3개", str(page.locator(".tab").count()))
        note(page.locator(".blank-btn").count() == 4, "첫 편지 빈칸 4곳", str(page.locator(".blank-btn").count()))
        title = page.locator("h1").inner_text()
        note("빈칸 12자" in title and "빈칸지기" in title, "제목 일치", title[:24])

        # JS ↔ Python: 12곳 후보 순위 일치
        js_out = page.evaluate("(blanks) => blanks.map(b => window.BinjanEngine.topK(b, 3))", blanks)
        bad = [b["id"] for b, j in zip(blanks, js_out) if j != eng.top_k(b, 3)]
        note(len(bad) == 0, "JS ↔ Python 후보 12곳 일치", ",".join(bad) or "12/12")

        # 빈칸 클릭 → 후보 3안
        page.locator('.blank-btn[data-blank="L1-B1"]').click()
        page.wait_for_timeout(150)
        kicker = page.locator("#detail-kicker").inner_text()
        n = page.locator(".cand").count()
        cands = page.locator(".cand-text").all_inner_texts()
        evid = page.locator(".cand .chip").first.inner_text()
        note("빈칸 1 / 12" in kicker and n == 3 and cands == ["곡", "감", "갱"], "L1-B1 후보 3안", f"{kicker} · {cands}")
        note("관용구·투식" in evid and "신뢰도" in page.locator(".cand .chip.conf").first.inner_text(), "근거 유형·신뢰도 칩", evid)
        note(page.locator(".blank-btn.active").count() == 1, "활성 빈칸 표시", str(page.locator(".blank-btn.active").count()))
        if shots:
            page.screenshot(path=str(shots / "01-desktop-hero.png"))
            page.locator("#detail").scroll_into_view_if_needed()
            page.wait_for_timeout(150)
            page.screenshot(path=str(shots / "02-desktop-blank-detail.png"))

        # 직접 넣어 보기
        page.fill("#guess-input", "곡")
        page.click("#guess-btn")
        page.wait_for_timeout(100)
        g1 = page.locator("#guess-result").inner_text()
        page.fill("#guess-input", "황")
        page.click("#guess-btn")
        page.wait_for_timeout(100)
        g2 = page.locator("#guess-result").inner_text()
        note("1순위" in g1 and "없는 글자" in g2, "직접 넣어 보기 맞춤/틀림", f"{g1} / {g2}")

        # 2번째 빈칸: 2순위 정답 확인(L1-B4 '급')
        page.locator('.blank-btn[data-blank="L1-B4"]').click()
        page.wait_for_timeout(120)
        cands4 = page.locator(".cand-text").all_inner_texts()
        note(cands4 == ["빨", "급", "속"], "L1-B4 후보(정답 2순위)", str(cands4))

        # 편지 탭 전환
        page.locator("#tab-L2").click()
        page.wait_for_timeout(150)
        note(page.locator("#letter-title").inner_text() == "동생에게 보내는 답장" and page.locator(".blank-btn").count() == 4, "편지 2 전환", page.locator("#letter-title").inner_text())
        page.locator('.blank-btn[data-blank="L2-B5"]').click()
        page.wait_for_timeout(120)
        note(page.locator("#detail-kicker").inner_text().startswith("빈칸 5 / 12"), "빈칸 번호 이어짐", page.locator("#detail-kicker").inner_text())
        if shots:
            page.screenshot(path=str(shots / "03-desktop-letter2.png"))

        # 3번째 편지: 3순위 정답 L3-B12 '산'
        page.locator("#tab-L3").click()
        page.wait_for_timeout(120)
        page.locator('.blank-btn[data-blank="L3-B12"]').click()
        page.wait_for_timeout(120)
        cands12 = page.locator(".cand-text").all_inner_texts()
        note(cands12 == ["길", "들", "산"], "L3-B12 후보(정답 3순위)", str(cands12))
        if shots:
            page.screenshot(path=str(shots / "04-desktop-letter3.png"))

        # 읽기 돋보기
        page.click("#zoom-in")
        page.wait_for_timeout(100)
        z1 = page.locator("#zoom-label").inner_text()
        fs1 = page.evaluate("parseFloat(getComputedStyle(document.getElementById('letter-body')).fontSize)")
        page.locator("#zoom-range").fill("40")
        page.locator("#zoom-range").dispatch_event("input")
        page.wait_for_timeout(100)
        z2 = page.locator("#zoom-label").inner_text()
        fs2 = page.evaluate("parseFloat(getComputedStyle(document.getElementById('letter-body')).fontSize)")
        note("30px" in z1 and fs1 == 30 and "40px" in z2 and fs2 == 40, "읽기 돋보기 28→30→40px", f"{fs1} → {fs2}")
        if shots:
            page.screenshot(path=str(shots / "05-desktop-zoom40.png"))

        # 12곳 한눈에
        page.click("#btn-all")
        page.wait_for_timeout(120)
        rows = page.locator("#allblanks-body tr").count()
        note(rows == 12 and page.locator("#allblanks-panel").is_visible(), "빈칸 12곳 표", str(rows))
        if shots:
            page.locator("#allblanks-panel").scroll_into_view_if_needed()
            page.wait_for_timeout(100)
            page.screenshot(path=str(shots / "06-desktop-allblanks.png"))

        # 모바일
        for w in (390, 375):
            mctx = browser.new_context(viewport={"width": w, "height": 844}, device_scale_factor=1)
            mp = mctx.new_page()
            merr = []
            mp.on("pageerror", lambda e: merr.append(str(e)))
            mp.goto(base + "/", wait_until="networkidle")
            mp.locator(".blank-btn").first.click()
            mp.wait_for_timeout(200)
            sw = mp.evaluate("document.documentElement.scrollWidth")
            cw = mp.evaluate("document.documentElement.clientWidth")
            note(sw <= cw, f"{w}px 가로 넘침 0", f"scrollWidth={sw} clientWidth={cw}")
            small = mp.evaluate(
                """() => {
                  const out = [];
                  document.querySelectorAll('button, a.btn, .tab, input[type=range], .blank-btn').forEach(el => {
                    const r = el.getBoundingClientRect();
                    if (r.width > 0 && r.height > 0 && r.height < 44) out.push((el.id || el.className || el.textContent.slice(0, 8)) + ':' + Math.round(r.height));
                  });
                  return out;
                }"""
            )
            note(len(small) == 0, f"{w}px 터치 대상 44px 이상", ",".join(small[:4]) or "0건")
            fs = mp.evaluate("parseFloat(getComputedStyle(document.getElementById('letter-body')).fontSize)")
            note(fs >= 24, f"{w}px 편지 글씨 24px 이상", f"{fs}px")
            note(len(merr) == 0, f"{w}px 페이지 오류 0", ",".join(merr))
            if shots and w == 390:
                mp.screenshot(path=str(shots / "07-mobile-390-letter.png"))
                mp.locator("#detail").scroll_into_view_if_needed()
                mp.wait_for_timeout(150)
                mp.screenshot(path=str(shots / "08-mobile-390-detail.png"))
            mctx.close()

        note(len(errors) == 0, "콘솔 오류 0", ",".join(errors[:3]))
        browser.close()

    passed = sum(1 for r in results if r["ok"])
    summary = {"passed": passed, "total": len(results), "all_ok": passed == len(results), "results": results}
    print(f"\n{passed}/{len(results)} 통과")
    if args.json:
        Path(args.json).write_text(json.dumps(summary, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return 0 if summary["all_ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
