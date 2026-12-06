#!/usr/bin/env python3
"""Build a static, mobile-readable research site. No secrets. Estimates labeled."""
from __future__ import annotations

import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"


def esc(s) -> str:
    return html.escape(str(s), quote=True)


def wan(n, digits=1) -> str:
    """Format TWD as 萬元."""
    v = int(n) / 10000
    if abs(v - round(v)) < 1e-9:
        return f"{int(round(v))} 萬"
    fmt = f"{{:.{digits}f}} 萬".format(v)
    return fmt


def load(name):
    return json.loads((DATA / name).read_text())


def tag(kind: str) -> str:
    label = {"fact": "事實", "est": "估計", "rumor": "傳聞", "gap": "未驗證"}[kind]
    return f'<span class="tag tag-{kind}">{esc(label)}</span>'


def money_cell(n, est=True):
    sign = "" if int(n) >= 0 else "−"
    klass = "pos" if int(n) >= 0 else "neg"
    return f'<td class="num {klass}">{sign}{esc(wan(abs(int(n))))}{" <span class=est>估</span>" if est else ""}</td>'


def build_rank_rows(rows):
    out = []
    for r in rows:
        note = r.get("備註") or ""
        mismatch = r.get("備註") and "不符條件" in r["備註"]
        cls = ' class="muted-row"' if mismatch else ""
        out.append(
            "<tr{cls}>"
            '<td data-sort="{rank}">{rank}</td>'
            "<td>{name}</td>"
            '<td class="num" data-sort="{ai}">{ai}</td>'
            '<td class="num" data-sort="{rep}">{rep}</td>'
            '<td class="num" data-sort="{ov}">{ov}</td>'
            '<td class="num" data-sort="{core}">{core}</td>'
            '<td class="num" data-sort="{bud}">{bud}</td>'
            '<td class="num" data-sort="{pt}">{pt}</td>'
            '<td class="num" data-sort="{sea}">{sea}</td>'
            '<td class="num" data-sort="{dig}">{dig}</td>'
            '<td class="num total" data-sort="{tot}">{tot}</td>'
            "<td>{r1}</td>"
            "<td>{note}</td>"
            "</tr>".format(
                cls=cls,
                rank=esc(r["新排名"]),
                name=esc(r["方向"]),
                ai=esc(r["AI"]),
                rep=esc(r["回購"]),
                ov=esc(r["海外"]),
                core=esc(r["原三項"]),
                bud=esc(r["預算"]),
                pt=esc(r["兼職"]),
                sea=esc(r["星馬"]),
                dig=esc(r["數位"]),
                tot=esc(r["第二輪總分"]),
                r1=esc(r["第一輪排名"]),
                note=esc(note),
            )
        )
    return "\n".join(out)


def build_sources(sources):
    items = []
    for s in sources:
        links = []
        for i, u in enumerate(s["urls"], 1):
            label = "連結" if len(s["urls"]) == 1 else f"連結 {i}"
            links.append(f'<a href="{esc(u)}" rel="noopener noreferrer" target="_blank">{label}</a>')
        items.append(
            f'<li><span class="src-n">{s["n"]:02d}</span>'
            f'<span class="src-t">{esc(s["title"])}</span>'
            f'<span class="src-l">{" · ".join(links)}</span></li>'
        )
    return "\n".join(items)


def build_summary_table(summ):
    # group by direction
    order = []
    seen = set()
    for r in summ:
        if r["方向"] not in seen:
            seen.add(r["方向"])
            order.append(r["方向"])
    rows = []
    for d in order:
        for r in summ:
            if r["方向"] != d:
                continue
            turn = r["營運現金流首次轉正月份"]
            rows.append(
                "<tr>"
                f"<td>{esc(d)}</td>"
                f"<td>{esc(r['情境'])}</td>"
                f"{money_cell(r['M0啟動投入'])}"
                f"{money_cell(r['最大資金缺口(累計最低點)'])}"
                f"<td>{esc(turn)}</td>"
                f"{money_cell(r['M6累計現金'])}"
                "</tr>"
            )
    return "\n".join(rows)


HTML = """<!DOCTYPE html>
<html lang="zh-Hant">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="robots" content="noindex, nofollow">
  <meta name="googlebot" content="noindex, nofollow">
  <meta name="description" content="自用創業研究方向檢視頁。條件式研究，估計值已標示，不保證報酬。">
  <title>創業研究方向（自用檢視）</title>
  <style>
    :root {
      --bg: #f4efe6;
      --paper: #fffdf8;
      --ink: #1b1814;
      --muted: #5e574d;
      --line: #e6dccb;
      --accent: #8f3f27;
      --teal: #1d5a4c;
      --gold: #8a6a1a;
      --soft: #efe6d6;
      --shadow: 0 1px 2px rgba(27,24,20,.06);
      --radius: 14px;
      --max: 52rem;
    }
    * { box-sizing: border-box; }
    html { scroll-behavior: smooth; }
    body {
      margin: 0;
      background: var(--bg);
      color: var(--ink);
      font: 16px/1.65 "Iwanami Mincho", "Source Han Serif TC", "Noto Serif TC", "Songti TC", "PMingLiU", "PingFang TC", "Noto Sans TC", "Hiragino Sans", sans-serif;
      text-rendering: optimizeLegibility;
    }
    a { color: var(--teal); }
    a:hover { color: var(--accent); }
    header.top {
      background: var(--ink);
      color: #f7f1e6;
      padding: 0.85rem 1.1rem 0.95rem;
      position: sticky;
      top: 0;
      z-index: 20;
    }
    header.top .brand {
      display: flex;
      justify-content: space-between;
      align-items: baseline;
      gap: 1rem;
    }
    header.top h1 {
      font-size: 1.05rem;
      font-weight: 650;
      margin: 0;
      letter-spacing: .02em;
    }
    header.top .meta { font-size: .78rem; color: #d9d0c2; }
    nav {
      display: flex;
      flex-wrap: wrap;
      gap: .35rem .7rem;
      margin-top: .55rem;
    }
    nav a {
      color: #f0e6d6;
      text-decoration: none;
      font-size: .78rem;
      border-bottom: 1px solid transparent;
    }
    nav a:hover { border-bottom-color: #f0e6d6; color: #fff; }
    main { max-width: var(--max); margin: 0 auto; padding: 1.25rem 1.1rem 4rem; }
    .banner {
      background: #fff6e8;
      border: 1px solid #e8d3a8;
      border-radius: var(--radius);
      padding: 0.9rem 1rem;
      font-size: .92rem;
      margin: 1rem 0 1.4rem;
    }
    .banner strong { color: var(--accent); }
    h2 {
      font-size: 1.35rem;
      margin: 2.2rem 0 .7rem;
      letter-spacing: .01em;
      padding-top: .2rem;
    }
    h3 { font-size: 1.08rem; margin: 1.4rem 0 .45rem; }
    h4 { font-size: 1rem; margin: 1.1rem 0 .35rem; }
    p, li { font-family: "PingFang TC", "Noto Sans TC", "Hiragino Sans", "Microsoft JhengHei", sans-serif; }
    h1, h2, h3, h4 { font-family: "PingFang TC", "Noto Sans TC", "Hiragino Sans", sans-serif; }
    p { margin: .55rem 0; }
    .lede { font-size: 1.05rem; color: #2a2621; }
    .grid {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(9.6rem, 1fr));
      gap: .7rem;
    }
    .card {
      background: var(--paper);
      border: 1px solid var(--line);
      border-radius: var(--radius);
      padding: .85rem .95rem;
      box-shadow: var(--shadow);
    }
    .card .k { font-size: .75rem; color: var(--muted); }
    .card .v { font-size: .98rem; font-weight: 600; margin-top: .15rem; }
    .rank-cards { display: grid; gap: .9rem; }
    .rank-card { padding: 1rem 1.05rem 1.05rem; }
    .rank-card .who { display: flex; justify-content: space-between; align-items: baseline; gap: .6rem; }
    .rank-card .place { font-size: .8rem; color: var(--accent); font-weight: 650; letter-spacing: .06em; }
    .rank-card h3 { margin: .15rem 0 .4rem; font-size: 1.15rem; }
    .score { font-variant-numeric: tabular-nums; font-weight: 700; color: var(--teal); white-space: nowrap; }
    .chips { display: flex; flex-wrap: wrap; gap: .3rem; margin: .4rem 0 .55rem; }
    .chip {
      font-size: .75rem;
      background: var(--soft);
      border-radius: 999px;
      padding: .12rem .55rem;
      color: #3c362e;
    }
    .tag {
      display: inline-block;
      font-size: .7rem;
      font-weight: 650;
      letter-spacing: .06em;
      border-radius: 4px;
      padding: .05rem .35rem;
      vertical-align: .08em;
      margin-right: .15rem;
    }
    .tag-fact { background: #dceee8; color: #145246; }
    .tag-est { background: #f4e4c2; color: #6a4c00; }
    .tag-rumor { background: #ece7e0; color: #564c45; }
    .tag-gap { background: #f5dcd6; color: #7a2e1d; }
    .scroll {
      overflow-x: auto;
      -webkit-overflow-scrolling: touch;
      border: 1px solid var(--line);
      border-radius: var(--radius);
      background: var(--paper);
    }
    table {
      border-collapse: collapse;
      width: 100%;
      font-size: .82rem;
      font-family: "PingFang TC", "Noto Sans TC", sans-serif;
      font-variant-numeric: tabular-nums;
    }
    th, td { padding: .45rem .5rem; text-align: left; border-bottom: 1px solid var(--line); vertical-align: top; }
    th {
      background: #f7f0e4;
      font-weight: 650;
      position: sticky;
      top: 0;
      white-space: nowrap;
      cursor: pointer;
    }
    th[aria-sort="ascending"]::after { content: " ↑"; }
    th[aria-sort="descending"]::after { content: " ↓"; }
    td.num, th.num { text-align: right; }
    td.total { font-weight: 700; color: var(--teal); }
    tr.muted-row { color: #7a7368; }
    tbody tr:hover { background: #faf5eb; }
    .note { font-size: .9rem; color: var(--muted); }
    ul.plain { padding-left: 1.15rem; }
    ul.plain li { margin: .3rem 0; }
    .steps { counter-reset: step; padding: 0; list-style: none; }
    .steps li {
      margin: .55rem 0;
      padding-left: 2.1rem;
      position: relative;
    }
    .steps li::before {
      counter-increment: step;
      content: counter(step);
      position: absolute;
      left: 0; top: .1rem;
      width: 1.45rem; height: 1.45rem;
      border-radius: 50%;
      background: var(--ink);
      color: #f7f1e6;
      font-size: .75rem;
      display: flex; align-items: center; justify-content: center;
    }
    .placeholder {
      border: 1px dashed #c4a36a;
      background: #fff8ea;
      border-radius: var(--radius);
      padding: 1.2rem 1rem;
      text-align: center;
    }
    .placeholder .status {
      display: inline-block;
      background: #8a6a1a;
      color: #fff8ea;
      font-size: .78rem;
      font-weight: 700;
      letter-spacing: .12em;
      padding: .2rem .7rem;
      border-radius: 999px;
      margin-bottom: .5rem;
    }
    .chart-panel { padding: .9rem; }
    .chart-toolbar {
      display: flex; flex-wrap: wrap; gap: .5rem; align-items: center;
      margin-bottom: .7rem;
      font-family: "PingFang TC", "Noto Sans TC", sans-serif;
      font-size: .9rem;
    }
    .chart-toolbar select {
      font: inherit;
      padding: .3rem .45rem;
      border-radius: 8px;
      border: 1px solid var(--line);
      background: #fff;
      max-width: 100%;
    }
    .legend { display: flex; gap: .8rem; flex-wrap: wrap; font-size: .8rem; }
    .legend i { display: inline-block; width: .7rem; height: .7rem; border-radius: 50%; margin-right: .25rem; }
    .leg-opt { background: #1d5a4c; }
    .leg-base { background: #8f3f27; }
    .leg-pess { background: #6b6370; }
    svg.chart { width: 100%; height: auto; display: block; }
    .src-list { list-style: none; padding: 0; margin: 0; font-family: "PingFang TC","Noto Sans TC",sans-serif; font-size: .88rem; }
    .src-list li {
      display: grid;
      grid-template-columns: 2.1rem 1fr auto;
      gap: .4rem .6rem;
      padding: .45rem 0;
      border-bottom: 1px solid var(--line);
      align-items: start;
    }
    .src-n { color: var(--muted); font-variant-numeric: tabular-nums; }
    .src-l { white-space: nowrap; }
    footer {
      max-width: var(--max);
      margin: 0 auto;
      padding: 0 1.1rem 2.5rem;
      color: var(--muted);
      font-size: .82rem;
      font-family: "PingFang TC","Noto Sans TC",sans-serif;
    }
    .est { font-size: .7rem; color: var(--gold); font-weight: 650; }
    td.pos { color: var(--teal); }
    td.neg { color: var(--accent); }
    @media (max-width: 640px) {
      .src-list li { grid-template-columns: 2rem 1fr; }
      .src-l { grid-column: 2; }
      header.top h1 { font-size: .98rem; }
    }
    @media print {
      header.top { position: static; color: #000; background: #fff; }
      nav { display: none; }
      a { color: inherit; }
    }
  </style>
</head>
<body>
  <header class="top">
    <div class="brand">
      <h1>創業研究方向</h1>
      <div class="meta">自用檢視 · 2026-12-06 台北</div>
    </div>
    <nav aria-label="章節">
      <a href="#summary">結論</a>
      <a href="#criteria">條件與標準</a>
      <a href="#ranking">評分總表</a>
      <a href="#top3">前三名</a>
      <a href="#cashflow">現金流</a>
      <a href="#sea">星馬進入</a>
      <a href="#shared">共食策略</a>
      <a href="#sg-prices">新加坡售價帶</a>
      <a href="#risks">風險與缺口</a>
      <a href="#sources">來源</a>
    </nav>
  </header>

  <main>
    <p class="lede">這是依你提出的條件，對創業方向做的第二輪重排與深入分析，方便在手機上檢視。內容來自 2026-12-06 的研究稿，不是投資或創業承諾。</p>
    <div class="banner">
      <strong>請先讀這段。</strong>
      本頁是條件式研究，只供本人檢視。數字凡未經公開財報或官方原文核實的，一律標為""" + tag("est") + """。現金流是模型試算，取決於獲客成本與回購等假設，<strong>不保證報酬，也不保證能在半年內打平</strong>。""" + tag("fact") + """有公開來源；""" + tag("rumor") + """為媒體或二手整理，未經原始資料證實；""" + tag("gap") + """表示尚未查證。未對任何業者聯繫、註冊或付款。
    </div>

    <section id="summary">
      <h2>結論摘要</h2>
      <div class="rank-cards">
        <article class="card rank-card">
          <div class="who"><span class="place">第 1 名</span><span class="score">30／35</span></div>
          <h3>寵物機能保健品（非肉配方）</h3>
          <div class="chips"><span class="chip">回購證據最強</span><span class="chip">可全程電商</span><span class="chip">須走新加坡當地倉</span></div>
          <p>先做貓泌尿、腸胃或老犬關節等非肉配方。代工最低量約 1,000–3,000 盒，適合兼職，也最能用到科技背景（訂閱、留存、內容測試）。Shopee 新加坡自 2026-03-30 起禁止跨境寄送所有寵物食品 """ + tag("fact") + """，必須找新加坡進口商、把貨放當地倉。</p>
          <p>""" + tag("est") + """基準情境第 3 個月起「營運現金流」轉正，最大資金缺口約 74 萬元；悲觀情境半年內仍虧損，缺口約 82 萬元。</p>
        </article>
        <article class="card rank-card">
          <div class="who"><span class="place">第 2 名</span><span class="score">30／35</span></div>
          <h3>台灣茶冷泡茶包品牌</h3>
          <div class="chips"><span class="chip">啟動資金最低</span><span class="chip">星國零關稅</span><span class="chip">回購弱於寵物</span></div>
          <p>三支台灣特色茶的冷泡茶包，主打辦公室無糖冷泡。自有品牌代工約 2,000 包起。新加坡加工食品進口登記免費，ASTEP 零關稅。缺點是回購比寵物弱，茶葉出口趨勢下滑，要靠品牌與產品形式取勝。</p>
          <p>""" + tag("est") + """啟動投入約 33 萬元。基準情境第 5 個月營運轉正，最大缺口約 44 萬元；悲觀約 56 萬元。</p>
        </article>
        <article class="card rank-card">
          <div class="who"><span class="place">第 3 名</span><span class="score">28／35</span></div>
          <h3>台式乾拌麵（素食醬包）</h3>
          <div class="chips"><span class="chip">已有熱銷先例</span><span class="chip">單位經濟最薄</span><span class="chip">基準半年未打平</span></div>
          <p>素食醬包可避開肉品進口限制。新加坡已有台灣乾拌麵銷售先例、零關稅，但客單低、運費重。DTC 只靠廣告很難回本，較適合搭配通路或團購。</p>
          <p>""" + tag("est") + """基準情境 6 個月內營運未轉正，最大缺口約 66 萬元；悲觀約 81 萬元。</p>
        </article>
      </div>
      <p class="note">東南亞首站建議新加坡，第二站馬來西亞。三者最大資金缺口都在 100–300 萬元預算內，但半年內都還回收不了全部啟動投入（樂觀情境接近回本）。「半年營運打平」只有寵物在基準情境做得到、茶勉強做得到；關鍵是新客成本壓在 650 元以內、第二單回購率約 45%。以上皆為估計。</p>
    </section>

    <section id="criteria">
      <h2>你的條件與篩選標準</h2>
      <div class="grid">
        <div class="card"><div class="k">預算</div><div class="v">100–300 萬元</div></div>
        <div class="card"><div class="k">打平時間</div><div class="v">希望半年內營運打平、或至少現金流不失血</div></div>
        <div class="card"><div class="k">類型</div><div class="v">實體商品</div></div>
        <div class="card"><div class="k">模式</div><div class="v">B2C，做品牌</div></div>
        <div class="card"><div class="k">法規</div><div class="v">願意處理食品、食安與寵物食品</div></div>
        <div class="card"><div class="k">第一個海外市場</div><div class="v">東南亞</div></div>
        <div class="card"><div class="k">投入方式</div><div class="v">先兼職再轉全職</div></div>
        <div class="card"><div class="k">背景</div><div class="v">科技</div></div>
      </div>
      <h3>怎麼評分</h3>
      <p>保留第一輪三項核心標準（各 1–5 分，共 15 分），再加上四項本輪條件（各 1–5 分，共 20 分），<strong>滿分 35</strong>。同分時先比原三項，再比台灣優勢。B2B 與服務型方向不符本輪條件，保留分數但標註「不符條件」。</p>
      <ul class="plain">
        <li><strong>AI 影響</strong>（5 = 幾乎不受影響）：產品是否可被軟體取代，或因 AI 讓競爭者大量湧入、壓低毛利。</li>
        <li><strong>回購</strong>（5 = 高頻消耗，且有訂閱或高黏著證據）。</li>
        <li><strong>海外</strong>（5 = 法規門檻低、輕量常溫、有跨境成功案例）。</li>
        <li><strong>預算適配</strong>：能否在 100–300 萬元內完成首批與半年營運。</li>
        <li><strong>兼職可經營</strong>：每週 10–20 小時是否夠（代工＋3PL＋電商）。</li>
        <li><strong>星馬首站適配</strong>：新加坡與馬來西亞的法規、平台、關稅與物流。</li>
        <li><strong>數位槓桿</strong>：科技背景能否帶來訂閱、數據、內容測試或自動化優勢。</li>
      </ul>
      <p class="note">匯率僅供示意：1 新加坡幣約 24 元台幣、1 美元約 32 元台幣。第一輪以核心三項（滿分 15）篩了 20 個方向；第二輪依你的條件重排，共 22 個方向（含 2 個新增）。</p>
    </section>

    <section id="ranking">
      <h2>第二輪評分總表</h2>
      <p>共 22 個方向，滿分 35。點欄位名稱可排序。灰色列為不符本輪條件（B2B 或服務）但仍保留分數。</p>
      <div class="scroll">
        <table id="rank-table">
          <thead>
            <tr>
              <th data-key="0" data-type="num">新排名</th>
              <th data-key="1">方向</th>
              <th class="num" data-key="2" data-type="num">AI</th>
              <th class="num" data-key="3" data-type="num">回購</th>
              <th class="num" data-key="4" data-type="num">海外</th>
              <th class="num" data-key="5" data-type="num">原三項</th>
              <th class="num" data-key="6" data-type="num">預算</th>
              <th class="num" data-key="7" data-type="num">兼職</th>
              <th class="num" data-key="8" data-type="num">星馬</th>
              <th class="num" data-key="9" data-type="num">數位</th>
              <th class="num" data-key="10" data-type="num">總分</th>
              <th data-key="11">第一輪</th>
              <th data-key="12">備註</th>
            </tr>
          </thead>
          <tbody>
            __RANK_ROWS__
          </tbody>
        </table>
      </div>
      <h3>主要排名變化</h3>
      <ul class="plain">
        <li>手搖飲原料 B2B 由第 1 改列第 12：本輪只做 B2C 品牌。改以新增的「DIY 珍奶組」列第 6；回購較弱，且含奶粉在部分 Shopee 海外倉頭程渠道屬禁運 """ + tag("fact") + """，沖泡飲在新加坡需 Nutri-Grade 標示。</li>
        <li>寵物機能保健品由第 2 升至第 1：代工量低、可全程電商、訂閱適合用數據經營；扣分在新加坡不能跨境直寄寵物食品。</li>
        <li>台灣茶冷泡茶包由第 4 升至第 2：啟動資金最低、輕量常溫、兼職最容易。</li>
        <li>台式乾拌麵維持第 3，但單位經濟最薄。</li>
        <li>台式冷凍調理食品由第 5 降至第 21：冷鏈超出預算，且 Shopee 海外倉頭程禁運冷凍品。</li>
        <li>蒟蒻零食、痘痘貼上升，但回購或台灣優勢較弱，列為備選。</li>
      </ul>
    </section>

    <section id="top3">
      <h2>前三名詳細分析</h2>

      <h3>第 1 名：寵物機能保健品（非肉配方）</h3>
      <p>先做 1–2 支明確痛點的粉劑，例如貓泌尿道保健粉、犬貓腸胃益生菌粉（30 包／盒）；第二階段再加老犬關節軟嚼錠。避開肉類成分，以利新加坡進口（只需製造商不含肉聲明）。魚油是否被 AVS 視為「肉類」尚未查證。目標客群以 25–45 歲都會養貓族與高齡犬飼主為主，台灣先做，新加坡其次。訂閱可參考毛孩時代定期購（前兩期 92 折、第三期起 82 折、可跳過或取消）""" + tag("fact") + """。</p>
      <p>定價帶：單盒 NT$650–790（台灣）、S$32–39（新加坡）。對標毛孩時代專利泌尿道保健粉 30 包官網 NT$590、原價 NT$700，通路最低約 NT$449。模型假設平均每單約 1.3 盒、客單 NT$880 """ + tag("est") + """。代工廠常見粉劑、軟嚼錠等劑型；逢源生技成品最低約 1,000–3,000 盒（官網或搜尋摘要，二手）。單盒代工成本約 NT$130–180（含包材），需報價確認 """ + tag("est") + """。</p>
      <h4>啟動資金（M0，估計）</h4>
      <div class="scroll">
        <table>
          <thead><tr><th>項目</th><th class="num">金額</th></tr></thead>
          <tbody>
            <tr><td>配方與適口性測試</td><td class="num">8 萬</td></tr>
            <tr><td>檢驗費（重金屬、微生物、營養成分）</td><td class="num">6 萬</td></tr>
            <tr><td>包裝設計</td><td class="num">5 萬</td></tr>
            <tr><td>首批庫存（約 2,000 盒）</td><td class="num">40 萬</td></tr>
            <tr><td>攝影與影片</td><td class="num">4 萬</td></tr>
            <tr><td>公司與商標登記</td><td class="num">3 萬</td></tr>
            <tr><td>官網建置（含訂閱功能）</td><td class="num">3 萬</td></tr>
            <tr><td>新加坡進口夥伴與英文標示準備</td><td class="num">4 萬</td></tr>
            <tr><td><strong>合計</strong></td><td class="num"><strong>73 萬</strong></td></tr>
          </tbody>
        </table>
      </div>
      <p>加上半年營運資金缺口，基準情境最大資金需求約 74 萬元，悲觀約 82 萬元；建議預留 150 萬元（含新加坡公司或進口商費用與意外支出）""" + tag("est") + """。</p>
      <p>每單貢獻約 522 元（880 − 成本 200 − 物流 70 − 平台金流 88）。基準獲客成本 650 元，首單即虧，靠回購回本。基準回購（首購後第 1–5 個月仍下單）為 45%／33%／27%／23%／20%。兼職估每週 15–20 小時；出貨交 3PL。科技優勢在訂閱與 cohort 儀表板、廣告素材測試、LINE／WhatsApp 回購提醒。</p>
      <h4>本方向特有的新加坡步驟</h4>
      <ol class="steps">
        <li>不能跨境直寄寵物食品，必須先把貨送進新加坡當地倉（Shopee FBS 或 3PL）。</li>
        <li>由新加坡進口人每批申請 AVS CCP（S$22），附製造商不含肉聲明、成分表、發票、裝箱單、提單（AVS，2026-11-17 更新）""" + tag("fact") + """。</li>
        <li>進口登記對寵物食品屬選擇性，但需有 TradeNet 帳號或委託報關代理。</li>
        <li>首批建議 300–500 盒試水。</li>
      </ol>
      <p><strong>主要風險：</strong>不能宣稱治療；台灣已有毛孩時代等品牌，通路價可低到 NT$449；當地備貨的庫存與滯銷風險高於直寄；馬來西亞保健補充品登記門檻高；台灣屬 BSE「控制風險」，含肉產品進新加坡須事前核准，故先做非肉配方。</p>

      <h3>第 2 名：台灣茶冷泡茶包品牌</h3>
      <p>三支台灣特色茶冷泡茶包（如高山烏龍、東方美人、蜜香紅茶），15 入盒裝，主打辦公室無糖冷泡。客群為 25–40 歲上班族與無糖飲品族群，以及新加坡華人上班族與送禮。</p>
      <p>定價帶：NT$380–480／盒（台灣）、S$18–24（新加坡）。對標包含劉記茶業 15 入 NT$480、Te'Amo NT$380、京盛宇 NT$780、峨眉鄉農會 NT$155。模型客單 NT$800（約 1.8 盒）""" + tag("est") + """。自有品牌代工約 2,000 包起（官網或搜尋摘要，二手）。模型假設首批 3 支 × 4,000 包＝12,000 包（約 800 盒），單盒成本約 NT$110 """ + tag("est") + """。</p>
      <h4>啟動資金（M0，估計）</h4>
      <div class="scroll">
        <table>
          <thead><tr><th>項目</th><th class="num">金額</th></tr></thead>
          <tbody>
            <tr><td>選茶與打樣</td><td class="num">3 萬</td></tr>
            <tr><td>農藥殘留檢驗（3 支）</td><td class="num">2.5 萬</td></tr>
            <tr><td>包裝設計</td><td class="num">5 萬</td></tr>
            <tr><td>首批庫存（約 800 盒）</td><td class="num">8.8 萬</td></tr>
            <tr><td>攝影與影片</td><td class="num">4 萬</td></tr>
            <tr><td>公司與商標登記</td><td class="num">3 萬</td></tr>
            <tr><td>官網建置</td><td class="num">3 萬</td></tr>
            <tr><td>新加坡進口夥伴與英文標示準備</td><td class="num">4 萬</td></tr>
            <tr><td><strong>合計</strong></td><td class="num"><strong>33.3 萬</strong></td></tr>
          </tbody>
        </table>
      </div>
      <p>基準最大資金需求約 44 萬元、悲觀約 56 萬元；建議預留 100 萬元 """ + tag("est") + """。每單貢獻約 450 元，基準獲客成本 600 元。兼職可經營性最高，估每週 10–15 小時。無糖茶不需要 Nutri-Grade；加糖或調味茶要計算等級。茶包也可測試跨境直寄，但食品屬敏感貨，清關由誰當進口人仍待查證。</p>
      <p><strong>主要風險：</strong>茶葉出口 2024 年下滑約 15%；低價競品多，品牌溢價要靠故事與設計；農藥殘留標準因市場而異；拼配茶的產地標示有風險。</p>

      <h3>第 3 名：台式乾拌麵（素食醬包）</h3>
      <p>3 種口味素食乾拌麵（如麻醬、蔥油、椒麻），4 入／袋。素食醬可避開肉品進口限制，也方便之後評估進馬來西亞（清真另計）。客群為外食族、海外台灣人與華人、宵夜族。</p>
      <p>定價帶：NT$220–260／袋（台灣）、S$9–12（新加坡）。對標曾拌麵香蔥椒麻 4 入 PChome 售價 NT$178、原價 NT$248。模型客單 NT$720（約 3 袋）""" + tag("est") + """。可先用公版醬包小量測試，驗證後再做客製醬包（MOQ 約 1 萬片級）。模型假設 10,000 片 ≈ 2,500 袋，單袋成本約 NT$75 """ + tag("est") + """。</p>
      <h4>啟動資金（M0，估計）</h4>
      <div class="scroll">
        <table>
          <thead><tr><th>項目</th><th class="num">金額</th></tr></thead>
          <tbody>
            <tr><td>醬料配方開發</td><td class="num">6 萬</td></tr>
            <tr><td>營養標示與微生物檢驗</td><td class="num">3 萬</td></tr>
            <tr><td>包裝設計與印刷版</td><td class="num">6 萬</td></tr>
            <tr><td>首批庫存（約 2,500 袋）</td><td class="num">18.75 萬</td></tr>
            <tr><td>攝影與影片</td><td class="num">4 萬</td></tr>
            <tr><td>公司與商標登記</td><td class="num">3 萬</td></tr>
            <tr><td>官網建置</td><td class="num">3 萬</td></tr>
            <tr><td>新加坡進口夥伴與英文標示準備</td><td class="num">4 萬</td></tr>
            <tr><td><strong>合計</strong></td><td class="num"><strong>47.75 萬</strong></td></tr>
          </tbody>
        </table>
      </div>
      <p>每單貢獻約 333 元，基準獲客成本 500 元，單位經濟最薄。建議先找新加坡亞洲超市或台灣館寄售、團購，再上 Shopee 與 Lazada。兼職估每週 15–20 小時（破損客訴與通路洽談較多）。</p>
      <p><strong>主要風險：</strong>又重又低客單，只靠廣告很難回本；曾拌麵、KiKi、阿舍等已在新加坡；公版醬包差異化低，客製醬包起訂量高。</p>
    </section>

    <section id="cashflow">
      <h2>每月現金流與資金缺口</h2>
      <p>以下皆為 """ + tag("est") + """ 模型試算，不是預測，也不保證能達到。M0 是上市前準備（約 2–3 個月兼職完成開發與首批，現金一次付出）；M1–M3 只賣台灣，M4 起加新加坡。創辦人兼職不支薪。詳細假設見下方。</p>
      <div class="card chart-panel">
        <div class="chart-toolbar">
          <label>方向
            <select id="cf-dir"></select>
          </label>
          <div class="legend">
            <span><i class="leg-opt"></i>樂觀</span>
            <span><i class="leg-base"></i>基準</span>
            <span><i class="leg-pess"></i>悲觀</span>
          </div>
        </div>
        <h3 style="margin-top:0">累計現金（含 M0 啟動投入）</h3>
        <p class="note">曲線愈接近零，代表愈接近回本。低點就是最大資金缺口。單位：萬元。</p>
        <div id="chart-cum"></div>
        <h3>營運現金流（毛利口徑）</h3>
        <p class="note">營收 − 銷貨成本 − 物流平台費 − 廣告 − 固定費。未扣當月補貨付現。單位：萬元。</p>
        <div id="chart-ops"></div>
      </div>
      <h3>摘要（估計）</h3>
      <div class="scroll">
        <table>
          <thead>
            <tr>
              <th>方向</th><th>情境</th>
              <th class="num">M0 啟動投入</th>
              <th class="num">最大資金缺口</th>
              <th>營運現金流首次轉正</th>
              <th class="num">M6 累計現金</th>
            </tr>
          </thead>
          <tbody>
            __SUM_ROWS__
          </tbody>
        </table>
      </div>
      <h3>共通假設</h3>
      <ul class="plain">
        <li>新客 ＝ 廣告費 ÷ 獲客成本 ×（1＋自然流量比例）。自然流量：樂觀 25%、基準 15%、悲觀 5%。</li>
        <li>獲客成本：樂觀為基準 ×0.7、悲觀 ×1.45；新加坡為台灣的 1.25 倍。</li>
        <li>回購參考 Recharge 首兩次續訂各流失 24.1%、27.1% """ + tag("fact") + """，但一次性購買者也算在內，模型比例更低 """ + tag("est") + """。</li>
        <li>平台與金流：台灣混合 10%；新加坡 19%（當地倉佣金等，部分為二手整理）。新加坡另加落地成本。首店 6 個月免佣金未計入（保守）。</li>
        <li>首批 MOQ 在 M0 付現；庫存低於 1.5 個月用量時，以 MOQ 補貨並當月付現。</li>
        <li>未計：平台撥款延遲、退貨、匯損、新加坡公司設立費（待查）、商品責任險。</li>
      </ul>
    </section>

    <section id="sea">
      <h2>新加坡／馬來西亞進入條件</h2>
      <p>首站建議新加坡，第二站馬來西亞。泰國、菲律賓、越南、印尼本輪未深入查關稅與寵物食品規定，暫緩。</p>
      <div class="scroll">
        <table>
          <thead>
            <tr><th>國家</th><th>食品法規</th><th>寵物食品</th><th>平台</th><th>關稅與稅</th><th>結論</th></tr>
          </thead>
          <tbody>
            <tr>
              <td>新加坡</td>
              <td>低：加工食品進口登記免費、約 1 個工作天；需新加坡公司（ACRA／UEN）與每批進口許可（CCP）</td>
              <td>每批需 AVS 的 CCP（S$22）；非肉產品附製造商聲明與成分表；含肉須事前核准。Shopee 新加坡 2026-03-30 起禁止跨境寄送寵物食品，只能走當地倉</td>
              <td>Shopee 52%、Lazada 36%（2025，部分為二手）。TikTok Shop 本土店需新加坡公民（二手資料）</td>
              <td>ASTEP：台灣輸星全面零關稅；低價進口貨 9% GST</td>
              <td>首站</td>
            </tr>
            <tr>
              <td>馬來西亞</td>
              <td>中：標示用馬來文或英文，需馬國進口商；清真非強制但影響通路</td>
              <td>含動物原料或保健補充品需 DVS 核准、動物飼料局登記、每批 MAQIS 許可</td>
              <td>2025 年平台交易額 170 億美元、成長 47.6%；Shopee 53%、TikTok Shop 38%。外國人可設公司開 TikTok Shop 本土店</td>
              <td>無台馬 FTA；網購 RM500 以下低價貨 10% 銷售稅</td>
              <td>第二站</td>
            </tr>
          </tbody>
        </table>
      </div>
      <h3>為什麼先新加坡</h3>
      <ul class="plain">
        <li>""" + tag("fact") + """ ASTEP 自 2014-04-19 生效，新加坡對台灣所有進口產品零關稅。</li>
        <li>""" + tag("fact") + """ 加工食品（不含肉、魚、蔬果）進口登記免費、效期 1 年；每批貨需申請 CCP。以包裹寄送商業販售也視為進口。</li>
        <li>""" + tag("fact") + """ 新加坡人均所得 2024 年 90,689 美元（工商時報引駐星大使，2025-09-03）。</li>
        <li>""" + tag("rumor") + """ 新加坡平台電商 2025 年 59 億美元、年增 21%，Shopee 52%、Lazada 36%（媒體轉述）。東南亞整體平台電商 2025 年 1,576 億美元 """ + tag("fact") + """（Momentum Works，2026-04-14）。</li>
        <li>限制：寵物食品不能跨境直寄 """ + tag("fact") + """；TikTok Shop 本土店公民限制為二手資料；市場小（寵物約 89 萬隻，Euromonitor 經二手），量做大要接著進馬來西亞。</li>
      </ul>
      <h3>三個方向共通的進入步驟（約第 4–6 個月）</h3>
      <ol class="steps">
        <li>第 1–3 個月先在台灣上市驗證（官網＋蝦皮），確認回購率與獲客成本。</li>
        <li>第 3 個月決定進口人：找新加坡進口商或 3PL，或自設新加坡公司（外國人需當地居民董事，成本待查）。不建議借用他人帳號。</li>
        <li>確認產品可進口：食品用 SFA 分類；寵物產品準備「不含肉」聲明與成分表。</li>
        <li>做英文標籤；沖泡飲品計算 Nutri-Grade 等級。</li>
        <li>首批以空運或海運併貨送到新加坡 3PL 或 Shopee FBS，每批申請 CCP。</li>
        <li>上架 Shopee 新加坡（首店 6 個月免佣金、每月上限 500 單，2026-07-01 起）、Lazada 與官網。</li>
        <li>第 6 個月檢視新加坡獲客成本與回購，再決定是否加碼或啟動馬來西亞。</li>
      </ol>
    </section>

    <section id="shared">
      <h2>人寵共食策略</h2>
      <p>結論：共食值得做，但只適合作為寵物方向「第二階段的差異化與客單價工具」，不建議當開局主力。加入後寵物方向仍排第 1 名，總分仍是 30：數位槓桿 4→5（話題性），預算適配 5→4（多一條代工線與最低訂量）。</p>
      <h3>產品形式比較</h3>
      <div class="scroll">
        <table>
          <thead><tr><th>形式</th><th>適配度</th><th>理由</th></tr></thead>
          <tbody>
            <tr><td>A. 同款零食「人版＋寵物版」雙 SKU，合售「一起吃組」</td><td>高（建議）</td><td>兩邊各自合規、標示清楚；可放進現有訂閱當加購。人版在食品廠、寵物版在寵物食品廠生產。</td></tr>
            <tr><td>B. 單一產品標 human-grade 寵物零食</td><td>中</td><td>台灣食品工廠不得同時製造非食品；宣稱需有依據。</td></tr>
            <tr><td>C. 共享食材「一魚兩吃」</td><td>中低</td><td>故事性強，但水產進新加坡：人版與含肉寵物版都要核准來源。</td></tr>
            <tr><td>D. 共食餐盒訂閱（冷凍鮮食）</td><td>低</td><td>冷鏈超出 100–300 萬預算；Shopee 海外倉頭程禁運冷凍品；兼職難經營。</td></tr>
          </tbody>
        </table>
      </div>
      <h3>對回購、客單與資金缺口的影響（估計）</h3>
      <p>模型假設 M4 起平均客單由 NT$880 升至 NT$1,000，並另投入 25 萬元開發第二條線與首批。獲客成本假設降 10%，尚未驗證。回購率不調高（保守）。</p>
      <div class="scroll">
        <table>
          <thead>
            <tr>
              <th>情境</th>
              <th class="num">只做保健品：M6 營運現金流</th>
              <th class="num">加共食組：M6 營運現金流</th>
              <th class="num">只做保健品：最大缺口</th>
              <th class="num">加共食組：最大缺口</th>
            </tr>
          </thead>
          <tbody>
            <tr><td>樂觀</td><td class="num pos">20.1 萬 <span class="est">估</span></td><td class="num pos">27.1 萬 <span class="est">估</span></td><td class="num neg">−73 萬 <span class="est">估</span></td><td class="num neg">−73 萬 <span class="est">估</span></td></tr>
            <tr><td>基準</td><td class="num pos">5.5 萬 <span class="est">估</span></td><td class="num pos">9.5 萬 <span class="est">估</span></td><td class="num neg">−73.5 萬 <span class="est">估</span></td><td class="num neg">−89.2 萬 <span class="est">估</span></td></tr>
            <tr><td>悲觀</td><td class="num neg">−3.6 萬 <span class="est">估</span></td><td class="num neg">−1.6 萬 <span class="est">估</span></td><td class="num neg">−81.6 萬 <span class="est">估</span></td><td class="num neg">−103.8 萬 <span class="est">估</span></td></tr>
          </tbody>
        </table>
      </div>
      <p>共食組讓每月營運現金流變好，但最大資金缺口增加約 16–22 萬元；悲觀約 104 萬元，仍在 300 萬元預算內。建議等第 1–3 個月保健品回購數據達標再加。</p>
      <h3>法規重點</h3>
      <ul class="plain">
        <li>""" + tag("fact") + """ 台灣食安法第 10 條：食品工廠不得於同一廠址及廠房同時從事非食品之製造。寵物食品屬非食品，因此人版與寵物版必須分廠生產。</li>
        <li>""" + tag("fact") + """ 寵物食品目前由動物保護法管理（申報、標示、廣告不得誇大）。「寵物食品管理法」草案尚未成為法律（截至 2026-10-14，行政院版尚未送立法院）。</li>
        <li>""" + tag("gap") + """ 單一產品是否可同時標示為人類食品與寵物食品，在台灣與新加坡都尚未向主管機關確認。最穩妥是雙 SKU，各自標示。</li>
        <li>新加坡：人版歸 SFA、寵物版歸 AVS，雙 SKU 會走兩套許可。</li>
      </ul>
      <h3>安全控管（建議）</h3>
      <p>""" + tag("fact") + """ ASPCA 與 FDA 列出不應給寵物的人類食物，包括蔥蒜韭、葡萄、巧克力、咖啡因（含茶）、木糖醇等。因此第 2 名茶品牌不做共食延伸。寵物版不加鹽、不加糖；人版若要調味，用獨立調味包並標明「人用，請勿給寵物」。初期配方以狗為主或犬貓共用的極簡配方。短影音不得示範餵食人版，也不得做療效宣稱。</p>
      <h3>案例查證</h3>
      <ul class="plain">
        <li>日本森永製菓 2026-03-03 推出人與愛犬同款點心，食品工廠製造、獸醫監修 """ + tag("fact") + """（公司新聞稿）。</li>
        <li>美國 HumDog、TWOSHARE、ShareSnax、Dr. Goodpet 等小品牌商品頁存在，規模未公開。</li>
        <li>台灣妮妮家「2 EAT TOGETHER」官網有共食冷凍餐包 """ + tag("fact") + """，銷量不明。</li>
        <li>The Farmer's Dog 與 Ollie 的營收數字來自媒體或二手，屬 """ + tag("rumor") + """；Ollie 被 Agrolimen 收購為事實，估值與營收細節仍見於媒體。</li>
      </ul>
    </section>

    __SG_PRICES__

    <section id="risks">
      <h2>風險與尚未驗證的事項</h2>
      <h3>共同風險</h3>
      <ul class="plain">
        <li>AI 對實體消耗品的主要衝擊，不在被軟體取代，而在行銷內容變便宜、新品牌變多、廣告競價變貴，以及購物助理可能削弱品牌溢價。</li>
        <li>現金流高度依賴獲客成本與第二單回購。若 CAC 明显高于假設，或回購不到約 45%，半年打平會落空。</li>
        <li>新加坡需要當地進口人；公司設立與董事費用尚未查到。</li>
        <li>模型未計退貨、匯損、撥款延遲與保險。</li>
      </ul>
      <h3>資料缺口（尚未驗證）</h3>
      <ol class="plain">
        <li>代工報價與實際最低訂量只來自公開官網或搜尋摘要，單位成本為估計。</li>
        <li>新加坡公司設立、當地居民董事、3PL 擔任進口人的費用都還沒查到。</li>
        <li>Shopee 新加坡跨境直寄食品（茶、乾拌麵）是否需要賣家自備 SFA 登記、由誰擔任進口人，待確認。</li>
        <li>魚油等水產原料是否被 AVS 視為「肉類」，待確認。</li>
        <li>台灣與新加坡的實際獲客成本與回購率沒有公開數據；建議第 1–2 個月用 3–5 萬元廣告實測。</li>
        <li>泰、菲、越、印尼的關稅與寵物食品規定未深入查。</li>
        <li>新加坡的 Shopee 售價仍無法取得（要登入才看得到價格；Lazada 也被機器人驗證擋住）。替代資料見「新加坡售價帶」：以 Amazon.sg 為主、FairPrice 等公開零售價為輔，不能當成 Shopee 在地賣家的售價。</li>
        <li>單一產品同時標示為人類食品與寵物食品，在台灣與新加坡是否可行，需向主管機關確認；同時具備食品廠與寵物食品廠的台灣代工與 MOQ 尚未查到。</li>
        <li>部分數字（新加坡平台電商規模、TikTok Shop 公民限制、部分代工 MOQ）來自二手整理，已標註。</li>
      </ol>
    </section>

    <section id="sources">
      <h2>來源清單</h2>
      <p>第二輪共 77 項來源，其後另列 2026-12-06 售價帶補充來源。連結指向原始頁面，不代表本頁認可其全部內容。部分頁面可能更新或需另行開啟。</p>
      <ol class="src-list">
        __SOURCES__
      </ol>
      <h3>售價帶補充來源（2026-12-06）</h3>
      <ol class="src-list" start="78">
        __PRICE_SOURCES__
      </ol>
    </section>
  </main>
  <footer>
    <p>版本：第二輪，2026-12-06 台北。撰寫為自用研究。條件式研究，估計值已標示，不保證報酬。本頁設有 noindex，不供搜尋引擎收錄。</p>
  </footer>
  <script type="application/json" id="cf-data">__CF_JSON__</script>
  <script>
  (function(){
    const table = document.getElementById("rank-table");
    const heads = table.querySelectorAll("th");
    let state = { key: 0, dir: 1, type: "num" };
    heads.forEach((th) => {
      th.addEventListener("click", () => {
        const key = Number(th.dataset.key);
        const type = th.dataset.type || "text";
        if (state.key === key) state.dir *= -1;
        else { state.key = key; state.dir = type === "num" ? -1 : 1; state.type = type; }
        heads.forEach((h) => h.removeAttribute("aria-sort"));
        th.setAttribute("aria-sort", state.dir === 1 ? "ascending" : "descending");
        const rows = Array.from(table.tBodies[0].rows);
        rows.sort((a, b) => {
          const av = a.cells[key].getAttribute("data-sort") || a.cells[key].textContent.trim();
          const bv = b.cells[key].getAttribute("data-sort") || b.cells[key].textContent.trim();
          if (type === "num") {
            const an = parseFloat(av); const bn = parseFloat(bv);
            if (isNaN(an) && isNaN(bn)) return 0;
            if (isNaN(an)) return 1;
            if (isNaN(bn)) return -1;
            return (an - bn) * state.dir;
          }
          return av.localeCompare(bv, "zh-Hant") * state.dir;
        });
        rows.forEach((r) => table.tBodies[0].appendChild(r));
      });
    });

    const raw = JSON.parse(document.getElementById("cf-data").textContent);
    const dirs = [...new Set(raw.map((r) => r["方向"]))];
    const sel = document.getElementById("cf-dir");
    dirs.forEach((d) => {
      const o = document.createElement("option");
      o.value = d; o.textContent = d; sel.appendChild(o);
    });
    const colors = { "樂觀": "#1d5a4c", "基準": "#8f3f27", "悲觀": "#6b6370" };
    const months = ["M1","M2","M3","M4","M5","M6"];

    function seriesFor(dir, field) {
      const out = {};
      ["樂觀","基準","悲觀"].forEach((sc) => {
        out[sc] = months.map((m) => {
          const row = raw.find((r) => r["方向"]===dir && r["情境"]===sc && r["月份"]===m);
          return row ? Number(row[field]) / 10000 : null;
        });
      });
      return out;
    }

    function draw(el, series, title) {
      const W = 640, H = 260, p = {l:46, r:16, t:16, b:32};
      const vals = Object.values(series).flat().filter((v) => v != null);
      let min = Math.min(0, ...vals), max = Math.max(0, ...vals);
      if (min === max) { min -= 1; max += 1; }
      const pad = (max - min) * 0.08;
      min -= pad; max += pad;
      const x = (i) => p.l + (i) * (W - p.l - p.r) / (months.length - 1);
      const y = (v) => p.t + (max - v) * (H - p.t - p.b) / (max - min);
      const ticks = 5;
      let grid = "";
      for (let i = 0; i <= ticks; i++) {
        const v = min + (max - min) * i / ticks;
        const yy = y(v);
        grid += `<line x1="${p.l}" x2="${W-p.r}" y1="${yy}" y2="${yy}" stroke="#e6dccb"/>`;
        grid += `<text x="${p.l-6}" y="${yy+3}" text-anchor="end" font-size="10" fill="#5e574d">${v.toFixed(0)}</text>`;
      }
      let labels = months.map((m,i) => `<text x="${x(i)}" y="${H-10}" text-anchor="middle" font-size="11" fill="#5e574d">${m}</text>`).join("");
      const zero = (0 >= min && 0 <= max) ? `<line x1="${p.l}" x2="${W-p.r}" y1="${y(0)}" y2="${y(0)}" stroke="#1b1814" stroke-dasharray="3 3" stroke-width="1"/>` : "";
      let paths = "";
      for (const [name, arr] of Object.entries(series)) {
        const d = arr.map((v,i) => `${i?"L":"M"}${x(i).toFixed(1)},${y(v).toFixed(1)}`).join(" ");
        paths += `<path d="${d}" fill="none" stroke="${colors[name]}" stroke-width="2.2" stroke-linejoin="round" stroke-linecap="round"/>`;
        arr.forEach((v,i) => {
          paths += `<circle cx="${x(i)}" cy="${y(v)}" r="3" fill="${colors[name]}"/>`;
        });
      }
      el.innerHTML = `<svg class="chart" viewBox="0 0 ${W} ${H}" role="img" aria-label="${title}"><rect width="${W}" height="${H}" fill="#fffdf8"/>${grid}${zero}${paths}${labels}</svg>`;
    }

    function render() {
      const dir = sel.value;
      draw(document.getElementById("chart-cum"), seriesFor(dir, "累計現金(含M0啟動投入)"), "累計現金");
      draw(document.getElementById("chart-ops"), seriesFor(dir, "營運現金流(毛利口徑)"), "營運現金流");
    }
    sel.addEventListener("change", render);
    render();
  })();
  </script>
</body>
</html>
"""


def main():
    rankings = load("rankings.json")
    sources = load("sources.json")
    summ = load("summary.json")
    cf = load("cashflow.json")
    price_section = (ROOT / "fragments" / "sg-prices.html").read_text()
    page = (
        HTML.replace("__RANK_ROWS__", build_rank_rows(rankings))
        .replace("__SUM_ROWS__", build_summary_table(summ))
        .replace("__SOURCES__", build_sources(sources))
        .replace("__PRICE_SOURCES__", build_sources(load("price-sources.json")))
        .replace("__SG_PRICES__", price_section)
        .replace("__CF_JSON__", json.dumps(cf, ensure_ascii=False, separators=(",", ":")))
    )
    (ROOT / "index.html").write_text(page)
    (ROOT / "robots.txt").write_text("User-agent: *\nDisallow: /\n")
    (ROOT / "404.html").write_text(
        "<!DOCTYPE html><html lang='zh-Hant'><head><meta charset='utf-8'>"
        "<meta name='robots' content='noindex, nofollow'><meta name='viewport' content='width=device-width, initial-scale=1'>"
        "<title>頁面不存在</title></head><body style='font-family:sans-serif;padding:2rem'>"
        "<p>找不到這個頁面。</p><p><a href='./'>回到創業研究方向</a></p></body></html>\n"
    )
    (ROOT / "README.md").write_text(
        "# 創業研究方向（自用檢視）\n\n"
        "這是一份給本人檢視的靜態研究頁，發布於 GitHub Pages。\n\n"
        "- 網址：https://j84ngj864t-collab.github.io/startup-research/\n"
        "- 內容為條件式研究；估計值已標示，不保證報酬。\n"
        "- 已加上 `noindex` 與 `robots.txt`（`Disallow: /`）。\n"
        "- 請勿把密鑰或權杖寫進這個倉庫。\n"
    )
    print("wrote", ROOT / "index.html", "bytes", (ROOT / "index.html").stat().st_size)


if __name__ == "__main__":
    main()
