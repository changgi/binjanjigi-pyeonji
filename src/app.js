/* 빈칸지기 — 화면 애플리케이션. 외부 호출 없음: data/letters.json 만 읽는다. */
(function () {
  "use strict";
  const E = window.BinjanEngine;
  const $ = (id) => document.getElementById(id);

  const state = { data: null, letters: [], blanks: [], byId: {}, letterId: null, activeBlank: null };

  function blankById(id) { return state.byId[id]; }

  function renderTabs() {
    const tabs = $("letter-tabs");
    tabs.textContent = "";
    for (const L of state.letters) {
      const b = document.createElement("button");
      b.type = "button";
      b.className = "tab";
      b.setAttribute("role", "tab");
      b.setAttribute("aria-selected", String(L.id === state.letterId));
      b.id = "tab-" + L.id;
      b.textContent = L.id.replace("L", "편지 ") + " · " + L.title + " (" + L.date.split(" ")[0] + ")";
      b.addEventListener("click", () => selectLetter(L.id));
      tabs.appendChild(b);
    }
  }

  function selectLetter(id) {
    state.letterId = id;
    state.activeBlank = null;
    renderTabs();
    renderLetter();
    closeDetail();
  }

  function renderLetter() {
    const L = state.letters.find((x) => x.id === state.letterId);
    if (!L) return;
    $("letter-date").textContent = L.date;
    $("letter-title").textContent = L.title;
    $("letter-meta").textContent = L.from + " → " + L.to + " · 가상 편지";
    $("letter-summary").textContent = L.summary;
    const body = $("letter-body");
    body.textContent = "";
    for (const para of L.paragraphs) {
      const p = document.createElement("p");
      const parts = para.split(/⟦([^⟧]+)⟧/);
      for (let i = 0; i < parts.length; i++) {
        if (i % 2 === 0) {
          if (parts[i]) p.appendChild(document.createTextNode(parts[i]));
        } else {
          const id = parts[i];
          const bl = blankById(id);
          const btn = document.createElement("button");
          btn.type = "button";
          btn.className = "blank-btn";
          btn.dataset.blank = id;
          btn.setAttribute("aria-label", "빈칸 " + bl.index + " — 후보 보기");
          btn.setAttribute("aria-pressed", "false");
          btn.textContent = "□";
          btn.addEventListener("click", () => openBlank(id));
          p.appendChild(btn);
        }
      }
      body.appendChild(p);
    }
  }

  function markActive(id) {
    document.querySelectorAll(".blank-btn").forEach((b) => {
      const on = b.dataset.blank === id;
      b.classList.toggle("active", on);
      b.setAttribute("aria-pressed", String(on));
    });
  }

  function closeDetail() {
    $("detail-empty").hidden = false;
    $("detail-body").hidden = true;
    markActive(null);
    $("guess-result").textContent = "";
  }

  function openBlank(id) {
    const bl = blankById(id);
    if (!bl) return;
    state.activeBlank = id;
    markActive(id);
    $("detail-empty").hidden = true;
    $("detail-body").hidden = false;
    $("detail-kicker").textContent = "빈칸 " + bl.index + " / " + state.blanks.length + " · " + bl.id;
    $("detail-sentence").textContent = bl.sentence;
    const ol = $("cands");
    ol.textContent = "";
    for (const c of E.sortedCandidates(bl)) {
      const li = document.createElement("li");
      li.className = "cand";
      const head = document.createElement("div");
      head.className = "cand-head";
      const rank = document.createElement("span");
      rank.className = "cand-rank";
      rank.textContent = c.rank + "순위";
      const txt = document.createElement("span");
      txt.className = "cand-text";
      txt.textContent = c.text;
      const chips = document.createElement("span");
      chips.className = "chips";
      const ev = document.createElement("span");
      ev.className = "chip";
      ev.textContent = "근거 · " + c.evidence_type;
      const cf = document.createElement("span");
      cf.className = "chip conf " + E.confidenceClass(c.confidence);
      cf.textContent = "신뢰도 " + c.confidence;
      chips.appendChild(ev);
      chips.appendChild(cf);
      head.appendChild(rank);
      head.appendChild(txt);
      head.appendChild(chips);
      li.appendChild(head);
      const p = document.createElement("p");
      p.className = "cand-evidence";
      p.textContent = c.evidence;
      li.appendChild(p);
      ol.appendChild(li);
    }
    $("guess-result").textContent = "";
    $("guess-input").value = "";
  }

  function renderAllBlanks() {
    const tb = $("allblanks-body");
    tb.textContent = "";
    for (const bl of state.blanks) {
      const top = E.sortedCandidates(bl)[0];
      const tr = document.createElement("tr");
      const cells = [
        String(bl.index),
        bl.letter.replace("L", "편지 ") + " · " + bl.sentence,
        top.text,
        top.evidence_type,
        top.confidence,
      ];
      cells.forEach((v, i) => {
        const td = document.createElement(i === 0 ? "th" : "td");
        if (i === 0) td.scope = "row";
        td.textContent = v;
        if (i >= 2) td.style.textAlign = "center";
        tr.appendChild(td);
      });
      tr.querySelectorAll("td")[0].style.textAlign = "left";
      tb.appendChild(tr);
    }
  }

  function setZoom(v) {
    const val = Math.min(44, Math.max(22, v));
    $("zoom-range").value = String(val);
    $("letter-body").style.setProperty("--letter-size", val + "px");
    $("zoom-label").textContent = "읽기 돋보기 — 편지 글씨 " + val + "px";
  }

  function bind() {
    $("zoom-range").addEventListener("input", (ev) => setZoom(parseInt(ev.target.value, 10)));
    $("zoom-out").addEventListener("click", () => setZoom(parseInt($("zoom-range").value, 10) - 2));
    $("zoom-in").addEventListener("click", () => setZoom(parseInt($("zoom-range").value, 10) + 2));
    $("btn-all").addEventListener("click", () => {
      const panel = $("allblanks-panel");
      const open = panel.hidden;
      panel.hidden = !open;
      $("btn-all").setAttribute("aria-expanded", String(open));
      $("btn-all").textContent = open ? "빈칸 12곳 접기" : "빈칸 12곳 한눈에 보기";
    });
    $("guess-btn").addEventListener("click", () => {
      const bl = blankById(state.activeBlank);
      if (!bl) return;
      const r = E.guess(bl, $("guess-input").value);
      const out = $("guess-result");
      if (!r.ok) out.textContent = "후보 3안에 없는 글자입니다. 근거를 다시 살펴보세요.";
      else out.textContent = "후보 " + r.rank + "순위에 있는 글자입니다. 근거를 확인해 보세요.";
      out.className = "guess-result " + (r.ok ? "ok" : "no");
    });
    $("guess-input").addEventListener("keydown", (ev) => {
      if (ev.key === "Enter") { ev.preventDefault(); $("guess-btn").click(); }
    });
  }

  async function init() {
    bind();
    try {
      const res = await fetch("data/letters.json");
      state.data = await res.json();
    } catch (err) {
      $("letter-summary").textContent = "편지를 불러오지 못했습니다: " + err;
      return;
    }
    state.letters = state.data.letters;
    state.blanks = state.data.blanks;
    state.byId = {};
    for (const b of state.blanks) state.byId[b.id] = b;
    renderAllBlanks();
    setZoom(28);
    selectLetter(state.letters[0].id);
    window.__binjan = { state, openBlank, selectLetter, setZoom };
  }

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init);
  else init();
})();
