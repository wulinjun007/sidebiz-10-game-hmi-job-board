# -*- coding: utf-8 -*-
"""SIDEBIZ · No.10 — 游戏 / HMI 设计岗位雷达 静态站点生成器。

设计语言：Apple keynote / bento slides，克制的动效，系统字体。
运行：python3 _gen_site.py  → 生成 index.html / report.md / samples/*.json
"""
import json, html, sys, re
from pathlib import Path
from collections import Counter
from datetime import date

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from _content import REPOS, EXCLUDED
from _sections import S, RISKS, MODELS, EXTRA

E = html.escape

# ---------------------------------------------------------------- icons ----
_ICON_BODY = {
    "gamepad": '<rect x="2.5" y="6.5" width="19" height="11" rx="5.5"/><path d="M7 10v4M5 12h4"/><circle cx="15.3" cy="11" r=".95" fill="currentColor" stroke="none"/><circle cx="17.8" cy="13.6" r=".95" fill="currentColor" stroke="none"/>',
    "hmi": '<rect x="2.5" y="4.5" width="19" height="12" rx="2.8"/><path d="M8 21h8M12 16.5V21"/><path d="M6.5 11.6h3l1.5-2.6 2 5.2 1.5-2.6h3"/>',
    "motion": '<path d="M3 12c3-7 6 7 9 0s6 7 9 0"/>',
    "cube": '<path d="M12 2.8 20 7.4v9.2L12 21.2 4 16.6V7.4L12 2.8Z"/><path d="M4 7.4 12 12l8-4.6M12 12v9.2"/>',
    "pen": '<path d="M12 19l7-7 3 3-7 7-3-3z"/><path d="M18 13l-1.5-7.5L2 2l3.5 14.5L13 18l5-5z"/><path d="M2 2l7.6 7.6"/><circle cx="11" cy="11" r="2"/>',
    "radar": '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1.3" fill="currentColor" stroke="none"/><path d="M12 12l6.4-6.4"/>',
    "arrow": '<path d="M7 17 17 7M8 7h9v9"/>',
    "arrow-down": '<path d="M12 5v14M6 13l6 6 6-6"/>',
    "check": '<path d="M20 6 9 17l-5-5"/>',
    "shield": '<path d="M12 3 5 6v6c0 4.4 3 7.6 7 9 4-1.4 7-4.6 7-9V6l-7-3Z"/><path d="m9 12 2 2 4-4"/>',
    "download": '<path d="M12 4v11M7.5 11.5 12 16l4.5-4.5M4.5 19.5h15"/>',
    "copy": '<rect x="8.5" y="8.5" width="11.5" height="11.5" rx="2.5"/><path d="M15.5 8.5V6A2.5 2.5 0 0 0 13 3.5H6A2.5 2.5 0 0 0 3.5 6v7A2.5 2.5 0 0 0 6 15.5h2.5"/>',
    "chevron": '<path d="m6 9 6 6 6-6"/>',
    "search": '<circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/>',
    "globe": '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c2.6 2.5 4 5.6 4 9s-1.4 6.5-4 9c-2.6-2.5-4-5.6-4-9s1.4-6.5 4-9Z"/>',
    "pin": '<path d="M12 21s-6.5-5.3-6.5-11a6.5 6.5 0 1 1 13 0c0 5.7-6.5 11-6.5 11Z"/><circle cx="12" cy="10" r="2.2"/>',
    "clock": '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3.2 2"/>',
    "filter": '<path d="M3 5h18l-7 8v6l-4-2v-4L3 5Z"/>',
    "layers": '<path d="M12 3 3 8l9 5 9-5-9-5Z"/><path d="m3 13 9 5 9-5"/><path d="m3 17.5 9 5 9-5" opacity=".45"/>',
    "target": '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1.2" fill="currentColor" stroke="none"/>',
    "lock": '<rect x="4.5" y="10.5" width="15" height="10" rx="2.5"/><path d="M8 10.5V7.5a4 4 0 0 1 8 0v3"/>',
    "spark": '<path d="M12 2.5 14.4 9l6.6.4-5.1 4.2 1.7 6.4L12 16.4 6.4 20l1.7-6.4L3 9.4 9.6 9 12 2.5Z"/>',
    "list": '<path d="M8 6h13M8 12h13M8 18h13M3.5 6h.01M3.5 12h.01M3.5 18h.01"/>',
}
def ico(name, cls=""):
    body = _ICON_BODY.get(name, _ICON_BODY["target"])
    c = f' class="{cls}"' if cls else ""
    return f'<svg{c} viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{body}</svg>'

# ----------------------------------------------------------------- data ----
repos = []
for i, r in enumerate(REPOS):
    name, sha, dt, stars, lic, fit, collab, track, maint, status, mech, borrow, where, ev, cmd, ctrl = r
    repos.append(dict(name=name, sha=sha, date=dt, stars=stars, lic=lic, fit=fit, collab=collab, track=track, maint=maint,
                      score=fit + collab + track + maint, status=status, mech=mech, borrow=borrow, where=where, ev=ev, cmd=cmd, ctrl=ctrl))
repos.sort(key=lambda x: (-x["score"], -x["stars"]))
for i, r in enumerate(repos, 1):
    r["rank"] = i
(ROOT / "samples" / "ranked-repos.json").write_text(json.dumps(repos, ensure_ascii=False, indent=1), encoding="utf-8")

FULL = json.loads((ROOT / "samples" / "full-shas.json").read_text(encoding="utf-8"))
T1 = json.loads((ROOT / "trials" / "t1_out.json").read_text(encoding="utf-8"))
T2 = json.loads((ROOT / "trials" / "t2_out.json").read_text(encoding="utf-8"))
T3 = json.loads((ROOT / "trials" / "t3_out.json").read_text(encoding="utf-8"))
T4 = json.loads((ROOT / "trials" / "t4_out.json").read_text(encoding="utf-8"))
JOBS = json.loads((ROOT / "samples" / "jobs.json").read_text(encoding="utf-8"))
REAL = [j for j in JOBS if not j["sample"]]
SAMP = [j for j in JOBS if j["sample"]]
SNAP = max(j["fetched_at"] for j in REAL)
SNAP_D = date(*map(int, SNAP[:10].split("-")))
ROUNDS = json.loads((ROOT / "iterations" / "rounds.json").read_text(encoding="utf-8"))
DESIGN_REFS = json.loads((ROOT / "samples" / "design-refs.json").read_text(encoding="utf-8"))
_EMOJI = re.compile("[\U0001F000-\U0001FAFF\u2600-\u27BF\uFE0F\u200D]")
for _r in DESIGN_REFS:
    _r["desc"] = re.sub(r"\s+", " ", _EMOJI.sub("", _r.get("desc") or "")).strip()
    if _r.get("lic") in ("NOASSERTION", "", None):
        _r["lic"] = "自定义许可"

keep = ["id","company","industry","title","category","seniority","location","first_published","updated","url","source","credibility","fetched_at","last_verified","sample","referral","group"]
(ROOT / "samples" / "jobs-data.js").write_text(
    "window.JOBS=" + json.dumps([{k: j.get(k, "") for k in keep} for j in JOBS], ensure_ascii=False) + ";window.SNAP=" + json.dumps(SNAP) + ";",
    encoding="utf-8")

DIRS = ["游戏交互/UI", "HMI/座舱 UX", "动效", "3D/技术美术", "产品/体验设计"]
CAT_META = {
    "游戏交互/UI": dict(icon="gamepad", color="#2997ff", lc="#0071e3"),
    "HMI/座舱 UX": dict(icon="hmi", color="#64d2ff", lc="#0a7ea4"),
    "动效": dict(icon="motion", color="#ff9f0a", lc="#b25000"),
    "3D/技术美术": dict(icon="cube", color="#30d158", lc="#1a8a3a"),
    "产品/体验设计": dict(icon="pen", color="#ff375f", lc="#d6336c"),
}
CO_META = {
    "Riot Games": ("#2997ff", "Ri"),
    "Scopely": ("#30d158", "Sc"),
    "Roblox": ("#ff9f0a", "Ro"),
    "Epic Games": ("#64d2ff", "Ep"),
    "Sony Interactive Entertainment": ("#ff375f", "So"),
    "Motional": ("#5e5ce6", "Mo"),
}
def co_meta(name):
    return CO_META.get(name, ("#8e8e93", name[:2]))

def age_of(j):
    y, m, d = map(int, j["updated"].split("-"))
    return (SNAP_D - date(y, m, d)).days
def status_of(j):
    a = age_of(j)
    return "下架" if a > 60 else "待复核" if a > 30 else "新" if a <= 7 else "有效"

CAT_N = Counter(j["category"] for j in REAL)
CO_N = Counter(j["company"] for j in REAL)
SEN_N = Counter(j["seniority"] for j in REAL)
ST_N = Counter(status_of(j) for j in REAL)
NEW7 = ST_N.get("新", 0)
GROUPS_N = len(set(j["group"] for j in REAL))
HMI_N = CAT_N.get("HMI/座舱 UX", 0)

def region_of(loc):
    if re.search(r"China|上海|北京|广州|深圳|杭州|成都", loc): return "中国"
    if "Multiple" in loc: return "多地"
    if re.search(r"United States|USA|Canada|California|Pennsylvania|Carolina|CA -|US -", loc): return "北美"
    if re.search(r"Spain|UK|Germany|France|Ireland", loc): return "欧洲"
    if re.search(r"Japan|Australia|Malaysia|Singapore|Korea", loc): return "亚太"
    if re.search(r"Brazil|Mexico", loc): return "拉美"
    return "其他"
REG_N = Counter(region_of(j["location"]) for j in REAL)
def country_of(loc):
    if re.search(r"China|上海|北京|广州|深圳|杭州|成都", loc): return "中国"
    if "Brazil" in loc: return "巴西"
    if "Mexico" in loc: return "墨西哥"
    if "Spain" in loc: return "西班牙"
    if re.search(r"Japan|Tokyo", loc): return "日本"
    if re.search(r"Australia|Sydney", loc): return "澳大利亚"
    if "Malaysia" in loc: return "马来西亚"
    if "Canada" in loc: return "加拿大"
    if re.search(r"United States|USA|San Mateo|Los Angeles|Pittsburgh|Culver City|Cary", loc): return "美国"
    if "Multiple" in loc: return "多地"
    return loc
COUNTRY_N = Counter(country_of(j["location"]) for j in REAL)
REG_COLORS = {"北美": ("#2997ff", "#0071e3"), "中国": ("#64d2ff", "#0a7ea4"), "亚太": ("#30d158", "#1a8a3a"),
              "欧洲": ("#ff375f", "#d6336c"), "拉美": ("#ff9f0a", "#b25000"), "多地": ("#a1a1a6", "#6e6e73")}

# -------------------------------------------------------------- helpers ----
def head_block(no, title, lead):
    return (f'<header class="sec-head reveal"><span class="sec-chip">{E(no)}</span><div>'
            f'<h2>{E(title)}</h2><p class="sec-lead">{E(lead)}</p></div></header>')

def sub(blocks, title):
    out, on = [], False
    for b in blocks:
        if b[0] == "h3":
            if on: break
            on = (b[1] == title); continue
        if on: out.append(b)
    return out

def block_by_type(blocks, kind):
    for b in blocks:
        if b[0] == kind: return b
    return None

def tbl(headers, rows, cls="", numbered=True):
    hd = ('<th class="n">#</th>' if numbered else "") + "".join(f"<th>{E(h)}</th>" for h in headers)
    body = ""
    for i, r in enumerate(rows):
        cells = "".join(f"<td>{c}</td>" for c in r)
        body += "<tr>" + (f'<td class="n">{i+1:02d}</td>' if numbered else "") + cells + "</tr>"
    return (f'<div class="tbl-wrap reveal"><div class="tscroll"><table class="tbl tbl-plain {cls}"><thead><tr>{hd}</tr></thead>'
            f'<tbody>{body}</tbody></table></div></div>')

def render_blocks(blocks, md=False):
    out = []
    for b in blocks:
        t = b[0]
        if t == "h3":
            out.append(f"### {b[1]}" if md else f"<h3>{E(b[1])}</h3>")
        elif t == "p":
            out.append(b[1] if md else f"<p>{E(b[1])}</p>")
        elif t == "note":
            out.append(f"> {b[1]}" if md else f'<div class="note">{E(b[1])}</div>')
        elif t in ("ul", "ol"):
            if md:
                out.append("\n".join((f"{i+1}. " if t == "ol" else "- ") + x for i, x in enumerate(b[1])))
            else:
                out.append(f'<div class="card reveal"><{t}>' + "".join(f"<li>{E(x)}</li>" for x in b[1]) + f"</{t}></div>")
        elif t == "table":
            hd, rows = b[1], b[2]
            if md:
                out.append("| " + " | ".join(hd) + " |\n|" + "---|" * len(hd) + "\n" + "\n".join("| " + " | ".join(str(c).replace("|", "/") for c in r) + " |" for r in rows))
            else:
                out.append(tbl(hd, [[E(str(c)) for c in r] for r in rows], "dense" if len(hd) >= 4 else ""))
        if md: out.append("")
    return "\n".join(out)

def title_strip(title, icon="spark"):
    return f'<h3 class="reveal"><span class="h3-ico">{ico(icon)}</span>{E(title)}</h3>'

# ------------------------------------------------------------ hero HTML ----
def hero_html():
    maxcat = max(CAT_N.get(c, 0) for c in DIRS) or 1
    cat_rows = ""
    for i, c in enumerate(DIRS):
        m = CAT_META[c]; n = CAT_N.get(c, 0)
        cat_rows += (f'<a class="catrow" href="#tool" style="--c:{m["color"]}" title="在筛选器中查看「{E(c)}」">'
                     f'<span class="cat-ico">{ico(m["icon"])}</span><span class="cat-name">{E(c)}</span>'
                     f'<span class="catbar"><i style="--w:{n / maxcat * 100:.1f}%;--d:{i * 70}ms"></i></span>'
                     f'<span class="catval">{n}</span></a>')
    dots = ""
    di = 0
    for co, n in CO_N.most_common():
        col, _ = co_meta(co)
        for _ in range(n):
            dots += f'<span class="dot" style="--c:{col};--d:{min(di * 14, 900)}ms" title="{E(co)} · {n} 条"></span>'
            di += 1
    legend = "".join(f'<span style="--c:{co_meta(co)[0]}"><i></i>{E(co)}<b>{n}</b></span>' for co, n in CO_N.most_common())
    ring_total = 138.2
    ring_off = ring_total * (1 - NEW7 / max(len(REAL), 1))
    hmi_w = HMI_N / max(len(REAL), 1) * 100
    return f'''<section class="hero" id="top">
<div class="wrap">
<p class="eyebrow">SIDEBIZ · No.10 — GAME UX · HMI · MOTION · 3D</p>
<h1 class="reveal">岗位很多，<br>今天<span class="grad">还有效</span>的<br>有几个？</h1>
<p class="hero-lead reveal" style="--d:80ms">招聘汇总表卖 5.9–13.8 元也有人买，因为求职者没时间逐个翻官网。这里研究的是：能不能做一张<b>只收官方来源</b>、<b>每条带核验时间</b>、<b>过期自动标记</b>的游戏交互 / HMI 设计岗位表。<b>先给你自己的转型用，7 天后再决定要不要上架。</b></p>
<div class="cta-row reveal" style="--d:160ms"><a class="btn blue" href="#tool">查看今日岗位 {ico("arrow-down")}</a><a class="btn ghost" href="#brief">阅读研究方法</a></div>
<div class="hero-meta reveal" style="--d:220ms"><span><span class="live-dot"></span>快照 <b>{E(SNAP)}</b> 上海时间</span><span>官方公开板 <b>10</b> 个</span><span>筛选与导出均在浏览器本地完成</span></div>
<div class="bento">
  <div class="card lift c3"><div class="card-k"><span>真实岗位</span><span class="dot"></span></div><div class="stat-num"><span data-count="{len(REAL)}">0</span><small>条</small></div><div class="stat-label">真实设计岗</div><div class="stat-sub">抓取 10 个官方招聘板，{len(CO_N)} 家今天有匹配</div></div>
  <div class="card lift c3"><div class="card-k"><span>去重结果</span><span class="dot" style="background:#30d158"></span></div><div class="stat-num"><span data-count="{GROUPS_N}">0</span><small>组</small></div><div class="stat-label">同岗多地合并后</div><div class="stat-sub">38 条 → {GROUPS_N} 组 · RapidFuzz {T4["ms"]} ms</div></div>
  <div class="card lift c3"><div class="card-k"><span>新鲜度</span><span class="dot" style="background:#ff9f0a"></span></div><div class="stat-top"><div><div class="stat-num"><span data-count="{NEW7}">0</span><small>条</small></div><div class="stat-label">7 天内更新</div></div><svg class="ring" viewBox="0 0 54 54" style="--off:{ring_off:.1f}" aria-hidden="true"><circle class="bg" cx="27" cy="27" r="22"/><circle class="fg" cx="27" cy="27" r="22"/></svg></div><div class="stat-sub">占真实岗位 {NEW7 / len(REAL) * 100:.0f}% · 状态按打开当天重算</div></div>
  <div class="card lift c3"><div class="card-k"><span>HMI 信号</span><span class="dot" style="background:#64d2ff"></span></div><div class="stat-num" style="color:#64d2ff"><span data-count="{HMI_N}">0</span><small>条</small></div><div class="stat-label">HMI 相关</div><div class="stat-sub">Motional · 工程向；海外官方板很少</div><span class="catbar" style="display:block;margin-top:12px"><i style="--w:{max(hmi_w, 2):.1f}%;--c:#64d2ff;--d:300ms"></i></span></div>
  <div class="card c7"><div class="card-k"><span>今日岗位雷达 · 方向分布</span><a href="#tool" style="font-weight:500;letter-spacing:0;text-transform:none;color:var(--cyan)">在筛选器中查看 →</a></div><div class="catbars">{cat_rows}</div></div>
  <div class="card c5"><div class="card-k"><span>公司分布 · 每个点 = 1 条岗位</span><span class="dot"></span></div><div class="dotgrid" role="img" aria-label="38 条真实岗位的公司分布：Riot Games 14、Scopely 13、Roblox 4、Epic Games 3、Sony Interactive Entertainment 3、Motional 1">{dots}</div><div class="legend">{legend}</div></div>
  <div class="insight reveal c12" style="grid-column:span 12">{ico("radar")}<div><b>一句话结论：</b>今天的岗位量足够撑起一张游戏设计岗位表（38 条真实岗位、14 条 7 天内更新），但 HMI 设计岗只有 1 条且偏工程——<b>要找 HMI 岗，必须手动补齐国内车企官网来源</b>。<a href="#global">看全球渠道与官方入口 →</a></div></div>
</div>
</div>
</section>'''

# ------------------------------------------------------------ tool HTML ----
def tool_html():
    chips = ""
    for c in DIRS:
        m = CAT_META[c]; n = sum(1 for j in JOBS if j["category"] == c)
        chips += (f'<label class="chip" style="--chip-c:{m["color"]}"><input type="checkbox" value="{E(c)}" checked>'
                  f'{ico(m["icon"])}<span>{E(c)}</span><span class="cnt">{n}</span></label>')
    regs = [r for r in ["中国", "北美", "欧洲", "亚太", "拉美", "多地", "其他"] if any(region_of(j["location"]) == r for j in JOBS)]
    city_opts = "".join(f"<option>{E(r)}</option>" for r in regs)
    sens = [s for s in ["实习", "初级", "中级", "资深", "专家/主管", "总监/负责人"] if any(j["seniority"] == s for j in JOBS)]
    sen_opts = "".join(f"<option>{E(s)}</option>" for s in sens)
    return f'''<section class="sec sec-light" id="tool">
<div class="wrap">
{head_block("05", "岗位信息表筛选器", f"{len(REAL)} 条真实岗位来自 {len(CO_N)} 家公司的官方公开招聘板（共抓取 10 个，其余 4 个今天没有匹配的设计岗），抓取于 {SNAP}（上海时间）；另有 8 条「示例数据」演示国内岗位的样子，可以隐藏。状态按你打开页面当天计算。筛选和导出都在浏览器本地完成。")}
<div class="tool-stats" id="meters" aria-live="polite"></div>
<noscript><div class="stale">岗位筛选器需要启用 JavaScript 才能运行；数据文件与完整报告仍可直接查看。</div></noscript>
<div class="panel reveal">
  <div id="stale" class="stale" hidden></div>
  <div class="filters">
    <fieldset class="dir"><legend>方向</legend><div id="fDir" class="chips">{chips}</div></fieldset>
    <div class="field"><label for="fCity">地区</label><div class="select-wrap"><select id="fCity" class="select"><option value="all">全部</option>{city_opts}</select></div></div>
    <div class="field"><label for="fSen">资深度</label><div class="select-wrap"><select id="fSen" class="select"><option value="all">全部</option>{sen_opts}</select></div></div>
    <div class="field"><label for="fAge">更新时间</label><div class="select-wrap"><select id="fAge" class="select"><option value="999">不限</option><option value="7">7 天内</option><option value="30">30 天内</option><option value="60">60 天内</option></select></div></div>
    <div class="field"><label for="fCred">来源可信度</label><div class="select-wrap"><select id="fCred" class="select"><option value="all">全部</option><option value="A 官方">A 官方</option><option value="示例">仅示例数据</option></select></div></div>
    <div class="field grow"><label for="fQ">关键词</label><div class="search-wrap">{ico("search")}<input id="fQ" class="input" type="search" placeholder="公司或岗位，如 UX、Animator、Riot" autocomplete="off"></div></div>
    <div class="toggles">
      <label class="switch"><input type="checkbox" id="fEx" checked><span class="track"></span><span>显示示例数据</span></label>
      <label class="switch"><input type="checkbox" id="fGrp" checked><span class="track"></span><span>同岗多地合并</span></label>
      <label class="switch"><input type="checkbox" id="fOff"><span class="track"></span><span>显示已下架</span></label>
    </div>
  </div>
</div>
<p class="swipe">← 表格可左右滑动 →</p>
<div class="table-card reveal">
  <div class="jobs-wrap tscroll">
    <table class="tbl jobs" id="jobT">
      <caption class="sr">岗位筛选结果：状态、公司、岗位、方向、资深度、地点、更新日期、最后核验时间、来源、内推；点击表头可按公司、岗位、方向、资深度、地点、更新时间排序</caption>
      <thead><tr>
        <th class="sortable" data-sort="st">状态</th><th class="sortable" data-sort="company">公司</th><th class="sortable" data-sort="title">岗位</th><th class="sortable" data-sort="category">方向</th><th class="sortable" data-sort="seniority">资深度</th><th class="sortable" data-sort="location">地点</th><th class="sortable" data-sort="updated">更新</th><th>最后核验</th><th>来源</th><th>内推</th>
      </tr></thead>
      <tbody id="jobB"></tbody>
    </table>
  </div>
</div>
<div class="actions reveal"><button id="csv" class="btn" type="button">{ico("download")}导出 CSV</button><button id="briefBtn" class="btn ghost" type="button">{ico("list")}生成每日简报草稿</button><button id="copy" class="btn ghost" type="button" hidden>{ico("copy")}复制简报</button></div>
<pre id="briefOut" class="brief-out" tabindex="0" aria-label="每日简报草稿" hidden></pre>
<p class="rules"><b>状态规则（建议值）：</b>更新 ≤7 天「新」，8–30 天「有效」，31–60 天「待复核」，超过 60 天「下架」。<b>简报草稿</b>不含示例数据和任何联系方式，发布前请逐条点开来源核对。<b>点击表头</b>可排序。</p>
</div>
</section>'''

# ----------------------------------------------------------- brief HTML ----
def brief_html():
    blocks = next(s["blocks"] for s in S if s["id"] == "brief")
    s1 = sub(blocks, "① 顶尖专家会做、但你没要求的事")
    s2 = sub(blocks, "② 应该从哪些原始一手素材入手")
    s3 = sub(blocks, "③ 具体方法与专业工具")
    s4 = sub(blocks, "④ 你我之外的客观依据")
    s5 = sub(blocks, "重写后的需求")
    p1 = sub(blocks, "方案 ① 细分受众与付费触发点")
    p2 = sub(blocks, "方案 ② MVP 结构与日更流程")
    p3 = sub(blocks, "方案 ③ 定价阶梯与售后边界（建议值，未验证）")
    p4 = sub(blocks, "方案 ④ 7 天最小验证")
    p5 = sub(blocks, "方案 ⑤ 上架标题、Demo 结构与避坑")

    # ① 6 items → cards
    items = s1[0][1]
    exp = "".join(f'<div class="qcard reveal" style="--d:{i * 40}ms"><div class="qnum">{i + 1:02d}</div><p class="qtext" style="color:var(--text)">{E(x)}</p></div>' for i, x in enumerate(items))

    # ② table
    mat = s2[0]
    mat_rows = "".join(
        f'<tr><td class="n">{i + 1:02d}</td><td><b>{E(r[0])}</b></td><td>{E(r[1])}</td><td>{E(r[2])}</td></tr>'
        for i, r in enumerate(mat[2]))
    mat_html = f'<div class="tbl-wrap reveal"><div class="tscroll"><table class="tbl tbl-plain tbl-plain3"><thead><tr><th class="n">#</th><th>{E(mat[1][0])}</th><th>{E(mat[1][1])}</th><th>{E(mat[1][2])}</th></tr></thead><tbody>{mat_rows}</tbody></table></div></div>'

    # ③ 3 methods → cards
    meth = s3[0][1]
    meth_icons = ["layers", "target", "spark"]
    meth_html = '<div class="grid3">' + "".join(
        f'<div class="card reveal" style="--d:{i * 60}ms"><div class="card-k"><span>方法 {i + 1:02d}</span><span style="color:var(--cyan)">{ico(meth_icons[i])}</span></div><p style="font-size:14px;line-height:1.65;color:var(--text2);margin:0">{E(x)}</p></div>'
        for i, x in enumerate(meth)) + "</div>"

    # ④ 5 objective facts → check list card
    facts = s4[0][1]
    facts_html = '<div class="card reveal"><ul class="check-list">' + "".join(f"<li>{E(x)}</li>" for x in facts) + "</ul></div>"

    # 重写后的需求
    req_p = s5[0][1]; req_ul = s5[1][1]
    req_icons = ["list", "shield", "clock", "lock"]
    req_labels = ["字段", "发布前必须通过", "7 天验证", "红线"]
    req_cards = "".join(
        f'<div class="card reveal" style="--d:{i * 50}ms"><div class="card-k"><span>{req_labels[i]}</span><span style="color:var(--cyan)">{ico(req_icons[i])}</span></div><p style="font-size:14px;line-height:1.65;color:var(--text2);margin:0">{E(x)}</p></div>'
        for i, x in enumerate(req_ul))
    req_html = f'<div class="card wide-card reveal" style="margin-bottom:12px"><div class="card-k"><span>SPEC · 重写后的需求</span><span class="dot"></span></div><p style="font-size:clamp(17px,1.7vw,21px);line-height:1.55;letter-spacing:-.01em;color:var(--text);margin:0">{E(req_p)}</p></div><div class="grid4">{req_cards}</div>'

    # 方案 ① personas
    personas = p1[0][2]
    p1_html = '<div class="grid3">' + "".join(
        f'<div class="card lift reveal" style="--d:{i * 60}ms"><div class="card-k"><span>人群 {i + 1:02d}</span><span class="badge" style="margin:0">{E(r[1])}</span></div><h4 style="font-size:19px;margin-bottom:10px">{E(r[0])}</h4><p style="font-size:13.5px;color:var(--text2);line-height:1.6;margin:0"><b style="color:var(--text);font-weight:600">最怕漏掉：</b>{E(r[2])}</p></div>'
        for i, r in enumerate(personas)) + "</div>"

    # 方案 ② MVP steps
    steps = p2[0][2]
    p2_html = '<div class="step-list">' + "".join(
        f'<div class="step-card reveal" style="--d:{i * 35}ms"><span class="step-n">{i + 1}</span><div class="step-b"><b>{E(r[0].split(" ", 1)[-1] if r[0][0].isdigit() else r[0])}</b><span>{E(r[1])}</span></div><span class="step-meta">{E(r[2])}<br>{E(r[3])}</span></div>'
        for i, r in enumerate(steps)) + "</div>"

    # 方案 ③ pricing
    prices = p3[0][2]; p3_note = p3[1][1]
    p3_html = '<div class="price-grid">' + "".join(
        f'<div class="price reveal{" hi" if i == 1 else ""}" style="--d:{i * 60}ms">{"<span class=badge>进阶</span>" if i == 1 else ""}<div class="price-name">{E(r[0])}</div><div class="price-amt">{E(r[1])}</div><div class="price-desc">{E(r[2])}</div><div class="price-bound">边界：{E(r[3])}</div></div>'
        for i, r in enumerate(prices)) + f'</div><div class="note">{E(p3_note)}</div>'

    # 方案 ④ 7-day validation
    days = p4[0][2]; p4_p = p4[1][1]
    p4_html = '<div class="tl">' + "".join(
        f'<div class="tl-card reveal" style="--d:{i * 40}ms"><span class="tl-day">{E(r[0])}</span><div class="tl-b"><b>{E(r[1])}</b></div><span class="tl-r"><b style="color:var(--text);font-weight:600">记录：</b>{E(r[2])}</span></div>'
        for i, r in enumerate(days)) + "</div>" + (
        f'<div class="criteria"><div class="crit ok reveal"><b>{ico("check")}成功线（建议值）</b><p>7 天去重后新增岗位 ≥35（日均 ≥5），且咨询 ≥5。</p></div>'
        f'<div class="crit stop reveal" style="--d:60ms"><b>{ico("shield")}止损线（建议值）</b><p>日均新增 &lt;3，或每日核对超过 40 分钟，或 7 天咨询 &lt;2。</p></div></div>'
        f'<p class="rules" style="font-size:13.5px;color:var(--text2)">今天的快照：38 条真实岗位中近 7 天更新的有 {NEW7} 条（另有示例数据 4 条），但都来自海外官方板；国内数量要等 D1 手动补齐来源后才知道。</p>')

    # 方案 ⑤ titles + demo + pitfalls
    titles = p5[0][1]; demo = p5[1][2]; pit = p5[2][1]
    p5_html = '<div class="grid3">' + "".join(
        f'<div class="card reveal" style="--d:{i * 50}ms"><div class="card-k"><span>标题草稿 {i + 1}</span></div><p style="font-size:15px;line-height:1.55;font-weight:600;margin:0">{E(t.split("：", 1)[-1])}</p></div>'
        for i, t in enumerate(titles)) + "</div>"
    p5_html += '<div class="grid4" style="margin-top:12px">' + "".join(
        f'<div class="card reveal" style="--d:{i * 40}ms"><div class="card-k"><span>Demo · {E(r[0])}</span></div><p style="font-size:13.5px;line-height:1.6;color:var(--text2);margin:0">{E(r[1])}</p></div>'
        for i, r in enumerate(demo)) + "</div>"
    p5_html += '<div class="card reveal" style="margin-top:12px"><ul class="check-list">' + "".join(f"<li>{E(x)}</li>" for x in pit) + "</ul></div>"

    # dedupe visual from T4
    merged = T4.get("merged_examples") or []
    merge_rows = "".join(
        f'<div class="catrow" style="--c:#30d158;cursor:default"><span class="cat-ico">{ico("layers")}</span><span class="cat-name" style="white-space:normal">{E(m["company"])} · {E(m["core"])}</span><span class="catbar"><i style="--w:{m["n"] / 5 * 100:.0f}%;--c:#30d158;--d:{i * 80}ms"></i></span><span class="catval">{m["n"]} → 1</span></div>'
        for i, m in enumerate(merged))
    merge_html = f'''<div class="card reveal" style="margin-top:34px"><div class="card-k"><span>去重现场 · RapidFuzz · 同公司 + 同用工类型 + 标题相似度 ≥{T4["threshold"]}</span><span class="pill s-ok" style="padding:3px 8px">实测通过</span></div><div class="catbars">{merge_rows}</div><p class="rules" style="margin-top:14px">{T4["rows"]} 条真实岗位 → {T4["fuzzy_groups"]} 组（{T4["ms"]} ms）；不区分合同工时会错并成 {T4["naive_groups_without_type"]} 组，已修正。多点发布的同一岗位只算一组。</p></div>'''

    def tri(t):
        return f'<div class="card-k"><span>{E(t[0])}</span></div><div><p style="margin:0 0 8px">{t[1]}</p>{"".join(li for li in [""])}'

    return f'''<section class="sec sec-alt" id="brief">
<div class="wrap">
{head_block("01", "重写需求", "先回答专家四问，再把原始需求改写成可以检验的版本，最后按原需求的 ①–⑤ 给出方案。")}
{title_strip("① 顶尖专家会做、但你没要求的事", "spark")}
<div class="q-grid">{exp}</div>
{title_strip("② 应该从哪些原始一手素材入手", "layers")}
{mat_html}
{title_strip("③ 具体方法与专业工具", "filter")}
{meth_html}
{title_strip("④ 你我之外的客观依据", "target")}
{facts_html}
{title_strip("重写后的需求", "list")}
{req_html}
{title_strip("方案 ① 细分受众与付费触发点", "pin")}
{p1_html}
{title_strip("方案 ② MVP 结构与日更流程", "clock")}
<p class="sec-lead reveal" style="margin-bottom:16px;font-size:15px">每天 6 步，机器人做机械劳动，人只看新增和状态变化。</p>
{p2_html}
{title_strip("方案 ③ 定价阶梯与售后边界（建议值，未验证）", "target")}
{p3_html}
{title_strip("方案 ④ 7 天最小验证", "clock")}
{p4_html}
{merge_html}
{title_strip("方案 ⑤ 上架标题、Demo 结构与避坑", "list")}
{p5_html}
</div>
</section>'''

# ---------------------------------------------------------- salary HTML ----
def salary_html():
    blocks = next(s["blocks"] for s in S if s["id"] == "salary")
    tiers_tbl = blocks[0]; wf = sub(blocks, "现在就能跑的工作流（个人、零额外资源）")
    steps = wf[0][1]; note = wf[1][1]
    tiers = ""
    for i, r in enumerate(tiers_tbl[2]):
        tiers += (f'<div class="tier reveal{" top" if i == 3 else ""}" style="--d:{i * 60}ms"><div class="tier-salary">{E(r[0])}</div>'
                  f'<div class="tier-role">{E(r[1])}</div>'
                  f'<div class="tier-row"><b>人做什么</b><span>{E(r[2])}</span></div>'
                  f'<div class="tier-flow">{E(r[3])}</div>'
                  f'<div class="tier-moat">抄不走：{E(r[4])}</div></div>')
    flow = "".join(f'<span class="flowstep"><b>{i + 1:02d}</b>{E(x)}</span>' for i, x in enumerate(["robots 审计", "抓取官方板", "归类去重", "过期判断", "人工核对新增", "简报草稿"]))
    steps_html = '<div class="step-list">' + "".join(
        f'<div class="step-card reveal" style="--d:{i * 40}ms"><span class="step-n">{i + 1}</span><div class="step-b"><span style="color:var(--text);font-size:14.5px">{E(x)}</span></div></div>'
        for i, x in enumerate(steps)) + "</div>"
    return f'''<section class="sec" id="salary">
<div class="wrap">
{head_block("02", "四档年薪的 AI 用法", "区别不在会不会让 AI 整理表格，而在谁定义来源可信度和过期规则、谁掌握核验回路。每一档都落到「岗位日更表」上。")}
<div class="tier-grid">{tiers}</div>
{title_strip("现在就能跑的工作流（个人、零额外资源）", "clock")}
<div class="flowline reveal">{flow}</div>
{steps_html}
<div class="note reveal">{E(note)}</div>
</div>
</section>'''

# ---------------------------------------------------------- github HTML ----
def branch_svg():
    nodes = {
        "in": (20, 160, 124, 44, "来源清单", "robots 审计"),
        "parse": (176, 160, 124, 44, "抓取", "官方接口快照"),
        "gen": (332, 160, 124, 44, "remote LLM", "方向归类"),
        "val": (500, 160, 124, 44, "去重", "过期判断"),
        "gate": (656, 160, 124, 44, "interrupt", "人工核对"),
        "out": (812, 160, 124, 44, "发布", "日更表 · 简报"),
        "local": (332, 44, 124, 44, "fallback", "本地关键词规则"),
        "regen": (500, 282, 124, 44, "只重核", "被退回的一条"),
    }
    edges = []
    def hline(a, b, cls):
        x1 = nodes[a][0] + nodes[a][2]; x2 = nodes[b][0]; y = 182
        edges.append(f'<line class="e {cls}" data-a="{a}" data-b="{b}" x1="{x1}" y1="{y}" x2="{x2}" y2="{y}"/>')
    hline("in", "parse", "n t r"); hline("parse", "gen", "n t r"); hline("gen", "val", "n r")
    hline("val", "gate", "n t r"); hline("gate", "out", "n t r")
    edges.append('<path class="e t" data-a="gen" data-b="local" d="M394 160 V88" fill="none"/>')
    edges.append('<path class="e t" data-a="local" data-b="val" d="M456 66 H562 V160" fill="none"/>')
    edges.append('<path class="e r" data-a="gate" data-b="regen" d="M718 204 V304 H624" fill="none"/>')
    edges.append('<path class="e r" data-a="regen" data-b="val" d="M500 304 H562 V204" fill="none"/>')
    o = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 360" role="img" aria-label="正常执行、模型超时、人工退回三分支流程图" class="branch-svg">']
    o += edges
    for k, (x, y, w, h, t1, t2) in nodes.items():
        o.append(f'<g class="nd" data-n="{k}"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12"/>'
                 f'<text x="{x + w / 2}" y="{y + 19}" text-anchor="middle" font-size="13" font-weight="600">{E(t1)}</text>'
                 f'<text class="sub" x="{x + w / 2}" y="{y + 34}" text-anchor="middle" font-size="10.5">{E(t2)}</text></g>')
    o.append('<g font-size="11" fill="#86868b"><line x1="20" y1="340" x2="40" y2="340" stroke="#2997ff" stroke-width="3"/><text x="46" y="344">正常执行</text>'
             '<line x1="120" y1="340" x2="140" y2="340" stroke="#ff9f0a" stroke-width="3"/><text x="146" y="344">模型超时 → 本地规则</text>'
             '<line x1="290" y1="340" x2="310" y2="340" stroke="#ff453a" stroke-width="3" stroke-dasharray="6 4"/><text x="316" y="344">人工退回，只重核这一条</text>'
             '<text x="940" y="344" text-anchor="end">抓取 · robots · 去重为本机实测（t2–t4）</text></g>')
    o.append("</svg>")
    return "".join(o)

def github_html():
    sec = next(s for s in S if s["id"] == "github")
    pass_n = sum(1 for r in repos if r["status"] == "实测通过")
    doc_n = len(repos) - pass_n
    # score bars
    prows = ""
    for i, r in enumerate(repos):
        st = "pass" if r["status"] == "实测通过" else "doc"
        segs = "".join(
            f'<i class="f{k + 1}" style="--w:{v}%;--d:{i * 18}ms"></i>'
            for k, v in enumerate([r["fit"], r["collab"], r["track"], r["maint"]]))
        prows += (f'<a class="prow" href="#r{r["rank"]:02d}" data-status="{st}" data-score="{r["score"]}" data-stars="{r["stars"]}" data-rank="{r["rank"]}">'
                  f'<span class="pname"><em>{r["rank"]:02d}</em>{E(r["name"])}</span>'
                  f'<span class="pbar" aria-hidden="true">{segs}</span><span class="pscore">{r["score"]}</span></a>')
    # ranking table
    rows = ""
    for r in repos:
        st_cls = "ok" if r["status"] == "实测通过" else "doc"
        rows += (f'<tr><td class="n">{r["rank"]:02d}</td><td><a href="#r{r["rank"]:02d}">{E(r["name"])}</a><br><span class="small">★{r["stars"]:,} · {E(r["lic"])}</span></td>'
                 f'<td class="mono">{r["sha"]}<br><span class="small">{r["date"]}</span></td><td class="mono"><b>{r["score"]}</b></td>'
                 f'<td><span class="st {st_cls}">{E(r["status"])}</span></td><td>{E(r["mech"])}</td></tr>')
    rank_tbl = ('<div class="tbl-wrap reveal"><div class="tscroll"><table class="tbl tbl-plain dense"><thead><tr><th class="n">#</th><th>项目</th><th>commit</th><th>得分</th><th>状态</th><th>核心机制</th></tr></thead>'
                f'<tbody>{rows}</tbody></table></div></div>')
    # project cards
    cards = ""
    status_colors = ["#2997ff", "#64d2ff", "#30d158", "#ff9f0a"]
    for r in repos:
        st_cls = "ok" if r["status"] == "实测通过" else "doc"
        st = "pass" if r["status"] == "实测通过" else "doc"
        dims = "".join(
            f'<i style="--w:{v / mx * 100:.0f}%;--stage:{status_colors[k]}" title="{lab} {v}/{mx}"></i>'
            for k, (lab, v, mx) in enumerate([("业务适配", r["fit"], 40), ("协同", r["collab"], 30), ("追踪", r["track"], 20), ("维护", r["maint"], 10)]))
        chips = "".join(f"<span>{E(c)}</span>" for c in r["ctrl"])
        cards += f'''<article class="pcard reveal{" top3" if r["rank"] <= 3 else ""}" id="r{r["rank"]:02d}" data-status="{st}" data-score="{r["score"]}" data-stars="{r["stars"]}" style="--d:{(r["rank"] - 1) % 2 * 60}ms">
<details>
<summary>
  <div class="phead"><span class="prank">{r["rank"]:02d}</span><span class="pname"><a href="https://github.com/{E(r["name"])}" target="_blank" rel="noopener">{E(r["name"])}</a></span><span class="pbadge" title="加权得分">{r["score"]}</span></div>
  <div class="pmeta"><span>★ {r["stars"]:,}</span><span>{E(r["lic"])}</span><span class="st {st_cls}">{E(r["status"])}</span></div>
  <div class="pmech">{E(r["mech"])}</div>
  <div class="pdim" aria-hidden="true">{dims}</div>
  <div class="pchev">展开机制、证据与试跑指令 {ico("chevron")}</div>
</summary>
<div class="pbody">
  <dl class="kv">
    <dt>仓库</dt><dd><a href="https://github.com/{E(r["name"])}" target="_blank" rel="noopener">github.com/{E(r["name"])}</a> · <a href="https://github.com/{E(r["name"])}/commit/{E(FULL.get(r["name"], r["sha"]))}" target="_blank" rel="noopener">commit {E(r["sha"])}</a></dd>
    <dt>可借用</dt><dd>{E(r["borrow"])}</dd>
    <dt>位置调度</dt><dd>{E(r["where"])}</dd>
    <dt>证据</dt><dd>{E(r["ev"])}</dd>
  </dl>
  <div class="chips-row" style="margin-top:12px">{chips}</div>
  <div class="cmd"><button class="copy-btn" type="button" aria-label="复制试跑指令" data-copy>{ico("copy")}</button>{E(r["cmd"])}</div>
</div>
</details>
</article>'''
    # robots list
    rob = ""
    for c in T3["checks"]:
        d = c["decision"]
        cls = "ok" if d == "允许" else ("no" if d == "禁止" else "man")
        short = d.replace("robots.txt 返回网页而不是规则：不视为许可，按站点条款人工确认", "robots.txt 返回网页 → 不视为许可，人工核对条款")
        rob += f'<li><span class="u">{E(c["url"])}</span> → <b class="{cls}">{E(short)}</b></li>'

    n_excl = len(EXCLUDED)
    excl = "".join(f"<li><b>{E(k)}</b>：{E(v)}</li>" for k, v in EXCLUDED.items())
    return f'''<section class="sec" id="github">
<div class="wrap">
{head_block("03", "GitHub 20 个项目：统一样题与排名", "检索时间 2026-12-17 04:53–04:57（上海时间）。每个项目都用 listCommits 取到默认分支最新 commit；SimplifyJobs、remote-jobs、955.WLB 的许可证文件读取了原文或确认不存在。")}
<div class="bento" style="margin-bottom:14px">
  <div class="card lift c3"><div class="card-k"><span>候选 → 实纳</span><span class="dot"></span></div><div class="stat-num"><span data-count="24">0</span><small>→</small><span data-count="20">0</span></div><div class="stat-sub">候选 24 个，排除 {n_excl} 个，实纳 {len(repos)} 个</div></div>
  <div class="card lift c3"><div class="card-k"><span>实测通过</span><span class="dot" style="background:#30d158"></span></div><div class="stat-num"><span data-count="{pass_n}">0</span><small>个</small></div><div class="stat-sub">另外 {doc_n} 个为源码或文档可见</div></div>
  <div class="card lift c3"><div class="card-k"><span>评分维度</span><span class="dot" style="background:#ff9f0a"></span></div><div class="stat-num" style="font-size:clamp(26px,2.7vw,36px);letter-spacing:-.03em">40/30/20/10</div><div class="stat-sub">业务适配 40 · 协同 30 · 追踪恢复 20 · 维护许可 10</div></div>
  <div class="card lift c3"><div class="card-k"><span>最高分</span><span class="dot" style="background:#64d2ff"></span></div><div class="stat-num"><span data-count="{repos[0]["score"]}">0</span><small>分</small></div><div class="stat-sub">{E(repos[0]["name"])} · {repos[0]["stars"]:,} ★</div></div>
</div>
<div class="card wide-card reveal">
  <div class="card-k"><span>统一样题 · UNIFIED TASK</span><span class="dot"></span></div>
  <div class="unified-grid">
    <div><h4>任务</h4><p class="task">{E(UNIFIED_TASK)}</p><div style="margin-top:14px"><h4>排除的 {n_excl} 个候选</h4><ul>{excl}</ul></div><p class="small" style="margin-top:12px">查询方式：按合规抓取、robots 解析、网页变化监测、数据发布、去重、个人信息脱敏、岗位汇总仓库七类列候选，再用 repo: 精确核验 Stars、许可证和归档状态，并用 listCommits 取最新 commit。Stars 只在同分时排序。</p></div>
    <div class="stack" style="gap:18px"><div><h4>交付物</h4><ul class="check-list">{''.join(f"<li>{E(x)}</li>" for x in UNIFIED_DELIVER)}</ul></div><div><h4>通过标准</h4><ul class="check-list">{''.join(f"<li>{E(x)}</li>" for x in UNIFIED_PASS)}</ul></div></div>
  </div>
</div>
{title_strip("加权得分 · 谁值得抄", "layers")}
<div class="card wide-card reveal">
  <div class="chart-controls">
    <div class="seg" role="group" aria-label="按状态筛选项目"><button type="button" class="on" data-pfilter="all">全部 20</button><button type="button" data-pfilter="pass">实测通过 {pass_n}</button><button type="button" data-pfilter="doc">文档可见 {doc_n}</button></div>
    <div class="seg" role="group" aria-label="排序方式"><button type="button" class="on" data-psort="score">按得分</button><button type="button" data-psort="stars">按 Stars</button></div>
  </div>
  <div class="pchart" id="pchart">{prows}</div>
  <div class="plegend"><span style="--c:#2997ff"><i></i>业务适配 40</span><span style="--c:#64d2ff"><i></i>本地远程协同 30</span><span style="--c:#30d158"><i></i>运行追踪恢复 20</span><span style="--c:#ff9f0a"><i></i>维护许可 10</span><span style="margin-left:auto;color:var(--text3)">点击任意一行跳到项目卡片</span></div>
</div>
<details class="fold reveal" style="margin-top:14px"><summary>展开排名总表（20 行 · commit / 许可证 / 核心机制）</summary>{rank_tbl}</details>
{title_strip("三分支总图 · 正常、超时、退回", "motion")}
<div class="card wide-card reveal">
  <div class="flow-tabs" role="tablist" aria-label="流程分支">
    <button type="button" class="on" data-b="n" role="tab" aria-selected="true">正常执行</button>
    <button type="button" data-b="t" role="tab" aria-selected="false">模型超时</button>
    <button type="button" data-b="r" role="tab" aria-selected="false">人工退回</button>
    <button type="button" class="step-btn" id="stepBtn">逐步播放 ▸</button>
  </div>
  <div class="flow-wrap">{branch_svg()}</div>
  <div id="branchNote" class="flow-note"></div>
</div>
{title_strip("Top 试跑结果 · 本机实测", "target")}
<div class="trial-grid">
  <div class="trial reveal"><div class="trial-k"><span>01 · Datasette 0.65.7</span><span class="pill s-ok" style="padding:3px 8px">实测通过</span></div><div class="trial-v">{T1["total_s"]} s</div><div class="trial-p">{T1["real_rows"]} 条真实岗位写入 jobs.db · 分面查询 <b>{T1["facet_ms"]} ms</b> · 联系方式扫描 <b>{T1["pii_hits"]} 处</b> · 状态视图 新 {T1["status_facet"].get("新", 0)} / 有效 {T1["status_facet"].get("有效", 0)} / 待复核 {T1["status_facet"].get("待复核", 0)}</div></div>
  <div class="trial reveal" style="--d:60ms"><div class="trial-k"><span>02 · Scrapy {E(T2["scrapy"])}</span><span class="pill s-ok" style="padding:3px 8px">实测通过</span></div><div class="trial-v">{T2["fetched"]["epicgames"]["jobs"]} + {T2["fetched"]["motional"]["jobs"]}</div><div class="trial-p">抓 Epic Games 与 Motional 两个官方板，两板均 200 · robots 拦截 <b>{T2["robots_forbidden"]} 次</b>（未发请求）· {T2["seconds"]} s。发现：2.20 版不再调用 start_requests()，要写 <code>async def start()</code></div></div>
  <div class="trial reveal" style="--d:120ms"><div class="trial-k"><span>03 · Protego {E(T3["protego"])}</span><span class="pill s-ok" style="padding:3px 8px">实测通过</span></div><div class="trial-v">{len(T3["checks"])} 地址</div><div class="trial-p">robots 审计：Greenhouse 允许、/embed/ 禁止；Lever 允许且 Crawl-delay=1；Moka 指定页禁止；腾讯招聘、网易招聘返回网页 → 人工核对条款</div></div>
  <div class="trial reveal" style="--d:180ms"><div class="trial-k"><span>+ 加测 · RapidFuzz {E(T4["rapidfuzz"])}</span><span class="pill s-ok" style="padding:3px 8px">实测通过</span></div><div class="trial-v">{T4["rows"]} → {T4["fuzzy_groups"]}</div><div class="trial-p">同公司、同用工类型、标题相似度 ≥{T4["threshold"]} 合并 · <b>{T4["ms"]} ms</b> · 不区分合同工时会错并成 {T4["naive_groups_without_type"]} 组，已修正</div></div>
</div>
<div class="card reveal" style="margin-top:14px"><div class="card-k"><span>Protego 审计明细 · 7 个候选地址</span><span class="dot"></span></div><ul class="robots-list">{rob}</ul></div>
<div class="note reveal"><b>最值得移植的一项机制：</b>Scrapy 的 ROBOTSTXT_OBEY + Protego 审计，配合每条记录的「来源链接、抓取时间、最后核验时间」三个字段。合规在抓取层自动拦截，信任靠字段公开给读者自己核对；过期下架就用「来源消失或超过 60 天」这条规则（建议值）。</div>
{title_strip("逐项图解与试跑指令", "list")}
<div class="cards2">{cards}</div>
</div>
</section>'''

UNIFIED_TASK = "输入：一份来源清单（10 个企业官方公开招聘板）。处理：先做 robots 审计，再按每源 1 秒的间隔抓取当天快照；按关键词把设计岗归到五个方向，同公司、同用工类型、相似标题的岗位合并；按更新日期标「新 / 有效 / 待复核 / 下架」。人只核对新增和状态变化的条目。输出：带来源链接与核验时间的岗位表、CSV、每日简报草稿。"
UNIFIED_DELIVER = ["岗位表：每条都有来源链接、抓取时间、最后核验时间、状态", "robots 审计结论（允许 / 禁止 / robots 返回网页需人工看条款）", "去重分组（group 字段）", "每日简报草稿（不含示例数据、不含任何联系方式）"]
UNIFIED_PASS = ["robots 禁止的地址一次都不请求", "每条真实岗位都能点回企业官方页面", "同一岗位多地发布只算一组", "入库字段扫描到的手机号、微信号、邮箱为 0"]

# ---------------------------------------------------------- global HTML ----
GLOBAL_GROUPS = [
    ("游戏与交互垂类渠道", "gamepad", [
        ("Hitmarker", "https://hitmarker.net", "游戏与电竞岗位平台：UI Artist、UI Programmer、Design 等方向", "岗位板"),
        ("GameJobs.co", "https://gamejobs.co", "汇总各工作室设计岗，可按地区与学科浏览", "岗位板"),
        ("Work With Indies", "https://www.workwithindies.com", "独立工作室岗位，含 UI/UX Designer；通常为真实付费岗", "岗位板"),
        ("GamesIndustry.biz Jobs", "https://jobs.gamesindustry.biz", "行业老牌招聘板，覆盖各规模工作室", "岗位板"),
        ("ArtStation Jobs", "https://www.artstation.com/jobs", "游戏美术 / UI / 动效岗位 + 作品集，艺术向更强", "岗位板"),
        ("UX Jobs Board", "https://uxjobsboard.com", "通用 UX 岗位板，可交叉检索游戏与车载方向", "通用板"),
    ]),
    ("游戏界面参考库", "layers", [
        ("Game UI Database", "https://www.gameuidatabase.com", "按游戏、类型、HUD/菜单筛选的真实界面截图库", "作品集参考"),
        ("Interface In Game", "https://interfaceingame.com", "按游戏与界面类型整理的游戏 UI 截图与拆解", "作品集参考"),
        ("Game UI Database · 用法", "https://www.gameuidatabase.com", "做 HMI / 游戏 UI 作品集前先收集 20 张同类界面做基准", "方法"),
    ]),
    ("车企 HMI 官方入口（海外）", "hmi", [
        ("Rivian Careers", "https://careers.rivian.com", "筛选 Design / Software，含座舱与数字体验岗", "官方"),
        ("Lucid Motors Careers", "https://lucidmotors.com/careers", "Design、Digital / Ownership UX 方向", "官方"),
        ("Volvo Cars Jobs", "https://jobs.volvocars.com", "座舱 UX、车机 App、设计系统相关岗位", "官方"),
        ("BMW Group Jobs", "https://jobs.bmwgroup.com", "全球职位检索，含 HMI / ADAS UI/UX", "官方"),
        ("Mercedes-Benz Careers", "https://group.mercedes-benz.com/careers", "含 MBUX / 车载信息娱乐 UX 方向", "官方"),
        ("Waymo Careers", "https://www.waymo.com/careers", "自动驾驶 HMI / 交互研究方向（今天快照无设计岗）", "官方"),
        ("Nuro Careers", "https://nuro.ai/careers", "自动驾驶产品与体验设计（今天快照无设计岗）", "官方"),
        ("Motional Open Positions", "https://www.motional.com/open-positions", "今天快照唯一 HMI 相关岗位来源（工程向）", "官方"),
    ]),
    ("中国车企 HMI 官方入口（需手动核对条款）", "pin", [
        ("小鹏汽车", "https://www.xiaopeng.com", "官网入口；招聘页多为单页应用，需本人浏览器核对", "官网"),
        ("理想汽车", "https://www.lixiang.com", "官网入口；座舱 / 智能驾驶体验方向", "官网"),
        ("极氪招聘页", "https://www.zeekrlife.com/careers", "极氪官方招聘页面", "官方"),
        ("小米全球招聘", "https://www.mi.com/global/careers", "小米汽车 / 座舱设计相关岗位从全球招聘页检索", "官方"),
        ("蔚来（建议手动检索）", "https://www.nio.cn", "官网；招聘页 robots 审计异常（567），按条款人工确认", "需核对"),
    ]),
    ("全球设计规范与标准", "shield", [
        ("Apple Human Interface Guidelines", "https://developer.apple.com/design/human-interface-guidelines/", "系统级 UI 规范：层级、材质、触控目标、无障碍", "规范"),
        ("Apple CarPlay for Developers", "https://developer.apple.com/carplay/", "车载 HMI 的模板、交互与驾驶分心约束", "规范"),
        ("Android for Cars", "https://developer.android.com/training/cars", "Android Auto / Automotive OS 设计与开发指南", "规范"),
        ("WCAG 2.2", "https://www.w3.org/TR/WCAG22/", "网页无障碍标准：对比度、键盘、焦点与动效偏好", "标准"),
        ("ISO 15008（ISO 官网）", "https://www.iso.org/standard/70769.html", "道路车辆 · 运输信息与控制系统的人机工程学视觉呈现", "标准"),
        ("NHTSA · Driver Distraction", "https://www.nhtsa.gov/risky-driving/distracted-driving", "驾驶分心与车载交互安全指引（美国）", "标准"),
    ]),
    ("招聘系统 / ATS 入口", "globe", [
        ("Greenhouse", "https://www.greenhouse.com", "企业官方招聘页与公开 Job Board API（本站主要来源）", "ATS"),
        ("Lever", "https://www.lever.co", "企业官方招聘页，Postings API 可读", "ATS"),
        ("Ashby", "https://www.ashbyhq.com", "现代招聘 ATS，公开 Job Board API", "ATS"),
        ("Workday", "https://www.workday.com", "大型企业常用招聘系统，需逐站核对条款", "ATS"),
        ("SmartRecruiters", "https://www.smartrecruiters.com", "企业招聘系统，部分公司公开职位 API", "ATS"),
        ("Moka", "https://www.mokahr.com", "国内企业常用招聘系统，单页应用为主，robots 需逐页审计", "ATS"),
    ]),
]

def global_html():
    reg_rows = ""
    rmax = max(REG_N.values()) or 1
    for i, (r, n) in enumerate(REG_N.most_common()):
        dc, lc = REG_COLORS.get(r, ("#a1a1a6", "#6e6e73"))
        reg_rows += (f'<div class="region-row"><span class="rname">{E(r)}</span><span class="rbar" style="--c:{lc}"><i style="--w:{n / rmax * 100:.0f}%;--d:{i * 60}ms"></i></span><span class="rval">{n}</span></div>')
    country_chips = "".join(f'<span class="chip" style="cursor:default;--chip-c:var(--blue)">{E(c)}<span class="cnt">{n}</span></span>' for c, n in COUNTRY_N.most_common())
    src_cards = ""
    for gi, (title, icon, items) in enumerate(GLOBAL_GROUPS):
        lst = ""
        for name, url, note, tag in items:
            lst += (f'<div class="src-item"><div><div class="sname"><a href="{E(url)}" target="_blank" rel="noopener">{E(name)}</a>{ico("arrow")}</div><div class="snote">{E(note)}</div></div><span class="stag">{E(tag)}</span></div>')
        src_cards += (f'<div class="card c6 reveal" style="--d:{(gi % 2) * 60}ms"><div class="card-k"><span>{E(title)}</span><span style="color:var(--cyan)">{ico(icon)}</span></div><div class="src-list">{lst}</div></div>')
    # top 50 design refs
    cats = []
    for r in DESIGN_REFS:
        if r["cat"] not in cats: cats.append(r["cat"])
    cat_btns = '<button type="button" class="on" data-rcat="all">全部 50</button>' + "".join(
        f'<button type="button" data-rcat="{E(c)}">{E(c)} {sum(1 for r in DESIGN_REFS if r["cat"] == c)}</button>' for c in cats)
    ref_items = ""
    for r in DESIGN_REFS:
        use = f' · <span class="ref-use">本站借用：{E(r["use"])}</span>' if r.get("use") else ""
        ref_items += (f'<div class="ref-item" data-rcat="{E(r["cat"])}"><span class="ref-rank">{r["rank"]:02d}</span>'
                      f'<div class="ref-main"><a class="ref-name" href="{E(r["url"])}" target="_blank" rel="noopener">{E(r["name"])}{ico("arrow")}</a>'
                      f'<div class="ref-meta" title="{E(r["desc"])}">[{E(r["cat"])}] {E(r["desc"])}{use}</div></div>'
                      f'<span class="ref-stars">{r["stars"]:,}<small>{E(r["lic"])}</small></span></div>')
    return f'''<section class="sec sec-light" id="global">
<div class="wrap">
{head_block("GLOBAL", "全球视野：岗位在哪、去哪找、看什么", "把今天 38 条真实岗位的全球分布，与游戏 / HMI 设计的全球渠道、车企官方入口、设计规范和开源组件放在同一张图上——快速识别，点回官方来源核对。外部链接仅供检索，抓取前请逐站核对 robots 与条款。")}
<div class="bento" style="margin-bottom:14px">
  <div class="card c5"><div class="card-k"><span>今日岗位 · 地区分布</span><span class="dot"></span></div><div class="region-bars">{reg_rows}</div><p class="rules" style="margin-top:14px">按工作地点归类（同一岗位多地发布计为「多地」）。数据为 2026-12-17 快照。</p></div>
  <div class="card c7"><div class="card-k"><span>今日岗位 · 覆盖国家 / 地区（38 条）</span><span class="dot" style="background:#30d158"></span></div><div class="chips" style="gap:8px">{country_chips}</div><p class="rules" style="margin-top:16px">美国 12 条来自 Riot / Scopely / Roblox / Epic / Sony / Motional；中国 8 条来自 Riot 上海 / 广州；西班牙 4 条全部来自 Scopely 巴塞罗那与塞维利亚。HMI 唯一一条在匹兹堡（Motional），偏工程向。</p></div>
  <div class="insight reveal c12" style="grid-column:span 12;background:linear-gradient(90deg,rgba(0,113,227,.09),rgba(0,113,227,.02) 60%,transparent);border-color:rgba(0,113,227,.2);color:var(--text)">{ico("globe")}<div><b>读图：</b>游戏设计岗高度集中在北美与中国的头部工作室；HMI 设计岗更多藏在车企官网（多数是单页应用，未自动抓取）。<b>全球渠道用来发现机会，官方页面用来确认岗位是否仍有效。</b></div></div>
</div>
{title_strip("全球渠道 · 官方入口 · 设计规范 · ATS", "globe")}
<div class="bento">{''.join(src_cards)}</div>
{title_strip("设计参考 · GitHub 前 50 设计规范与组件", "layers")}
<p class="sec-lead reveal" style="margin:-4px 0 18px;font-size:15px">按 GitHub Stars 排序的 50 个开源设计系统、组件库、动效、图标、排版、无障碍与数据可视化项目（数据抓取于 2026-12-17）。本站的视觉与交互直接借用了其中多项的规范与处理细节，逐条标注「本站借用」。</p>
<div class="card wide-card reveal">
  <div class="ref-tools" id="refTools">{cat_btns}</div>
  <div class="ref-list" id="refList">{ref_items}</div>
</div>
</div>
</section>'''

# ------------------------------------------------------ principles HTML ----
def principles_html():
    blocks = next(s["blocks"] for s in S if s["id"] == "principles")
    tbl_blk = blocks[0]; act = blocks[2][1]
    cards = ""
    for i, r in enumerate(tbl_blk[2]):
        q = r[0]
        mm = re.match(r"(\d+)\s*(.*)", q)
        num, title = (mm.group(1), mm.group(2)) if mm else (str(i + 1), q)
        cards += f'<div class="qcard reveal" style="--d:{(i % 2) * 50}ms"><div class="qnum">{int(num):02d}</div><div class="qtitle">{E(title)}</div><p class="qtext">{E(r[1])}</p></div>'
    acts = "".join(f'<div class="step-card reveal" style="--d:{i * 40}ms"><span class="step-n">{i + 1}</span><div class="step-b"><span style="color:var(--text);font-size:14.5px">{E(x)}</span></div></div>' for i, x in enumerate(act))
    return f'''<section class="sec" id="principles">
<div class="wrap">
{head_block("04", "第一性原理 7 问", "问题：岗位信息本来就是公开的，别人为什么要为一张汇总表付钱？")}
<div class="q-grid">{cards}</div>
{title_strip("结论与行动", "target")}
<div class="step-list">{acts}</div>
</div>
</section>'''

# ----------------------------------------------------------- scale HTML ----
def scale_html():
    blocks = next(s["blocks"] for s in S if s["id"] == "scale")
    data_tbl = sub(blocks, "真实运行数据（本机）")
    concl = data_tbl[1][1]
    plan_tbl = data_tbl[2]
    tail = data_tbl[3][1]; note = data_tbl[4][1]

    measured = data_tbl[0][2][:4]
    inferred = data_tbl[0][2][4:]
    mvals = [("3.5 s", "抓取 2 个官方板", "167 条原始岗位 · 含 robots 检查"), ("14 s", "robots 审计 7 地址", "含每源 1 秒间隔"), ("1.1 ms", "38 条岗位去重", "合并为 32 组"), ("0.54 s", "入库 + 分面 + 状态视图", "分面查询 44 ms")]
    mhtml = "".join(f'<div class="trial reveal" style="--d:{i * 50}ms"><div class="trial-k"><span>实测 {i + 1:02d}</span><span class="pill s-ok" style="padding:3px 8px">本机</span></div><div class="trial-v">{v}</div><div class="trial-p"><b>{E(t)}</b><br>{E(s)}</div></div>' for i, (v, t, s) in enumerate(mvals))
    inf = "".join(f'<span class="flowstep"><b>推断</b>{E(r[0])} · {E(r[1])}</span>' for r in inferred)

    mults = ["≈60×", "≈2×", "≈3–10×", "≈∞"]
    plans = ""
    for i, r in enumerate(plan_tbl[2]):
        plans += (f'<div class="card reveal" style="--d:{i * 50}ms"><div class="card-k"><span>方案 {E(r[0][:1])} · {E(r[3])}</span></div>'
                  f'<div class="stat-num" style="font-size:clamp(30px,3vw,40px);color:var(--cyan)">{mults[i]}</div>'
                  f'<div class="stat-label" style="margin-top:6px">{E(r[0][2:])}</div>'
                  f'<p style="font-size:13px;color:var(--text2);line-height:1.55;margin:8px 0 0"><b style="color:var(--text);font-weight:600">依据：</b>{E(r[1])}<br><b style="color:var(--text);font-weight:600">收益：</b>{E(r[2])}</p></div>')
    return f'''<section class="sec sec-alt" id="scale">
<div class="wrap">
{head_block("06", "100 倍能力提升分析（未改代码）", "对象：从「各公司官网」到「一张可信的日更表」的链路。目标能力：每天能核对的岗位数，同时错误率不上升。")}
<div class="scale-hero">
  <div class="scale-box reveal"><div class="k">现在 · 人工翻官网</div><div class="v">90–120 <small style="font-size:.45em;font-weight:500;color:var(--text2)">min / 天</small></div><div class="s">逐个翻 10 家官网、复制粘贴、人工找过期（推断，待计时验证）</div></div>
  <div class="scale-arrow reveal" style="--d:80ms"><b>→</b>约 6×</div>
  <div class="scale-box after reveal" style="--d:140ms"><div class="k">之后 · 人机协作</div><div class="v">15–20 <small style="font-size:.45em;font-weight:500;color:var(--text2)">min / 天</small></div><div class="s">机器抓取 / 去重 / 入库为秒级；人只核对新增和状态变化</div></div>
</div>
{title_strip("真实运行数据（本机）", "clock")}
<div class="trial-grid">{mhtml}</div>
<div class="flowline reveal" style="margin-top:12px">{inf}</div>
<div class="note reveal">{E(concl)}</div>
{title_strip("四条提效路径", "target")}
<div class="grid4">{plans}</div>
<p class="reveal" style="margin-top:18px;color:var(--text2);font-size:15px;line-height:1.65">{E(tail)}</p>
<div class="note reveal">{E(note)}</div>
</div>
</section>'''

# ----------------------------------------------------------- risks HTML ----
def risks_html():
    cards = ""
    for i, (a, b, c) in enumerate(RISKS):
        cards += (f'<div class="risk reveal" style="--d:{(i % 2) * 40}ms"><div class="risk-head"><span class="risk-n">{i + 1:02d}</span><span class="risk-t">{E(a)}</span></div>'
                  f'<div class="risk-row"><span class="risk-k">做法</span><span>{E(b)}</span></div>'
                  f'<div class="risk-row"><span class="risk-k">信号</span><span class="risk-sig">{E(c)}</span></div></div>')
    return f'''<section class="sec" id="risks">
<div class="wrap">
{head_block("07", "20 项风险：方向 10 × HMI 主线", "每一项给出在本方向上的具体做法和可检测信号。")}
<div class="risk-grid">{cards}</div>
</div>
</section>'''

# ---------------------------------------------------------- models HTML ----
def models_html():
    rows = ""
    for i, (a, b, c) in enumerate(MODELS):
        rows += (f'<div class="model reveal"><span class="model-check">{ico("check")}</span><div><div class="model-name">{E(a)}<span class="model-ref">{E(c.replace("✔ ", ""))}</span></div><div class="model-text">{E(b)}</div></div></div>')
    extra = "".join(f'<div class="card reveal" style="--d:{(i % 3) * 50}ms"><div class="card-k"><span>+{i + 1}</span><span style="color:var(--cyan)">{ico("spark")}</span></div><h4 style="font-size:16px;margin-bottom:6px">{E(a)}</h4><p style="font-size:13.5px;line-height:1.6;color:var(--text2);margin:0">{E(b)}</p></div>' for i, (a, b) in enumerate(EXTRA))
    return f'''<section class="sec sec-light" id="models">
<div class="wrap">
{head_block("08", "20 个思维模型核对", "逐项对照网站内容；原清单缺少信息时效和数据合规专用的模型，补充 6 个。")}
<div class="model-list">{rows}</div>
{title_strip("补充模型 · 信息时效与合规专用", "layers")}
<div class="grid3">{extra}</div>
</div>
</section>'''

# ----------------------------------------------------------- rounds HTML ----
def rounds_html():
    cards = ""
    for i, x in enumerate(ROUNDS):
        cards += (f'<div class="round reveal" style="--d:{i * 40}ms"><span class="round-n">R{x["r"]}</span><div>'
                  f'<div class="round-t">{E(x["title"])}</div>'
                  f'<div class="round-row"><span class="round-k">发现</span><span>{E(x["found"])}</span></div>'
                  f'<div class="round-row"><span class="round-k">改动</span><span>{E(x["change"])}</span></div>'
                  f'<div class="round-check">检查：{E(x["check"])} → {E(x["result"])}</div></div></div>')
    return f'''<section class="sec sec-light" id="rounds" style="background:#fff">
<div class="wrap">
{head_block("09", "去 AI 味：5 轮迭代记录", "每轮写发现、改动和检查结果。检查由脚本或截图完成，原始记录见 iterations/ROUND_LOG.md。")}
<div class="round-list">{cards}</div>
</div>
</section>'''

# ----------------------------------------------------------- verify HTML ----
def verify_html():
    val = sub(VERIFY, '这个网站的价值')[0]
    ver = sub(VERIFY, '有效性怎么验证')[0]
    nec = sub(VERIFY, '必要性怎么判断')[0]
    comp = sub(VERIFY, '合规与隐私')[0]
    ev = sub(VERIFY, '证据口径')[0]
    vcards = "".join(
        f'<div class="vcard reveal" style="--d:{i * 50}ms"><div class="vnum">{i + 1:02d}</div><p>{E(x)}</p></div>'
        for i, x in enumerate(val[1]))
    ver_rows = "".join(
        f'<tr><td class="n">{i + 1:02d}</td><td><b>{E(r[0])}</b></td><td>{E(r[1])}</td><td>{E(r[2])}</td><td><span class="pill {"s-ok" if "实测" in r[3] else "s-chk"}">{E(r[3])}</span></td></tr>'
        for i, r in enumerate(ver[2]))
    ver_tbl = ('<div class="tbl-wrap reveal"><div class="tscroll"><table class="tbl tbl-plain dense"><thead><tr><th class="n">#</th><th>要验证什么</th><th>指标</th><th>数据从哪里来</th><th>当前状态</th></tr></thead>'
               f'<tbody>{ver_rows}</tbody></table></div></div>')
    nec_html = '<div class="card reveal"><div class="card-k"><span>必要性怎么判断</span><span style="color:var(--cyan)">' + ico("target") + '</span></div><ul style="margin:0;padding-left:1.2em;font-size:14px;line-height:1.65;color:var(--text2)">' + "".join(f"<li>{E(x)}</li>" for x in nec[1]) + "</ul></div>"
    comp_html = '<div class="card reveal" style="--d:60ms"><div class="card-k"><span>合规与隐私</span><span style="color:var(--green)">' + ico("shield") + '</span></div><ul class="check-list">' + "".join(f"<li>{E(x)}</li>" for x in comp[1]) + "</ul></div>"
    ev_html = '<div class="card reveal"><div class="card-k"><span>证据口径</span><span style="color:var(--cyan)">' + ico("list") + '</span></div><ul style="margin:0;padding-left:1.2em;font-size:14px;line-height:1.65;color:var(--text2)">' + "".join(f"<li>{E(x)}</li>" for x in ev[1]) + "</ul></div>"
    links = ('<div class="links-inline reveal"><span>原始数据：</span><a href="report.md">report.md</a><a href="samples/jobs.json">jobs.json</a><a href="samples/raw-manifest.json">raw-manifest.json</a>'
             '<a href="samples/ranked-repos.json">ranked-repos.json</a><a href="samples/verified-repos.json">verified-repos.json</a><a href="samples/design-refs.json">design-refs.json</a>'
             '<span>试跑：</span><a href="trials/t1_out.json">t1</a><a href="trials/t2_out.json">t2</a><a href="trials/t3_out.json">t3</a><a href="trials/t4_out.json">t4</a>'
             '<span>脚本：</span><a href="trials/build_dataset.py">build_dataset.py</a><span>迭代：</span><a href="iterations/ROUND_LOG.md">ROUND_LOG.md</a></div>')
    return f'''<section class="sec" id="verify">
<div class="wrap">
{head_block("10", "价值、有效性与数据验证", "本页是全站唯一的验证说明页。")}
{title_strip("这个网站的价值", "spark")}
<div class="verify-grid">{vcards}</div>
{title_strip("有效性怎么验证", "target")}
{ver_tbl}
{title_strip("必要性、合规与证据口径", "shield")}
<div class="grid2">{nec_html}{comp_html}</div>
<div style="margin-top:12px">{ev_html}</div>
{links}
</div>
</section>'''

# VERIFY blocks (same source as report)
VERIFY = [
 ("h3", "这个网站的价值"),
 ("ul", ["把方向 10 从「做一张汇总表去卖」改写成「先给自己用的、只收官方来源的设计岗日更表」，并给出 7 天验证方法与止损线。",
         f"提供一个可用的岗位筛选器：{len(REAL)} 条真实岗位全部来自企业官方公开招聘板，每条有来源和抓取时间；示例数据单独标注、可一键隐藏。",
         "抓取、robots 审计、去重、入库四步都在本机跑过，结果文件公开在 trials/。",
         "直接服务你的 HMI 转型：表格里能看到哪些公司在招动效、3D 和体验设计，以及 HMI 岗在海外官方板上有多少。"]),
 ("h3", "有效性怎么验证"),
 ("table", ["要验证什么", "指标", "数据从哪里来", "当前状态"], [
  ["抓取遵守 robots", "被禁止的地址请求数 = 0", "trials/t2_out.json（robots_forbidden 计数）", "已实测"],
  ["来源可以合规读取", "每个来源有审计结论", "trials/t3_out.json", "已实测 7 个地址"],
  ["去重有效", "去重后组数 < 条数，合同岗不与正式岗合并", f"trials/t4_out.json（{T4['rows']} 条 → {T4['fuzzy_groups']} 组）", "已实测"],
  ["表格可筛选、可导出", "分面查询有结果；联系方式扫描 0 处", f"trials/t1_out.json（{T1['facet_ms']} ms，pii_hits={T1['pii_hits']}）", "已实测"],
  ["岗位量够不够日更", "7 天去重后新增 ≥35（建议值）", "连续 7 天的快照", "未开始"],
  ["有人愿意付费", "7 天咨询 / 成交", "平台后台（本人查看）", "未上架"]]),
 ("h3", "必要性怎么判断"),
 ("ul", ["已知证据（需求原文，第三方榜单累计口径，不是单日销量）：「小师姐Emma」27 届实习/秋招汇总表 5.9 元 / ≈1.1万；「嬛嬛坏坏学姐」校招汇总表（日更）9.9 元 / 7184；「十星上岸学姐」编制招聘信息表 13.8 元 / 6354；校招/实习/银行招聘与笔试类 20 个商品累计已售 57,154，中位 9.99 元。",
         f"本站实测的反面证据：{len(REAL)} 条真实设计岗里，HMI 相关只有 {HMI_N} 条（且是工程向）；Waymo、Nuro、Faraday Future 今天没有设计岗。中国地区的真实岗位 {sum(1 for j in REAL if region_of(j['location']) == '中国')} 条。",
         "未知：国内车企和游戏公司官方页面的岗位量（多为单页应用，未自动抓取）；日更投入与退订风险。",
         "止损线与成功线见 01 ④，都是建议值，不是已验证的市场数据。"]),
 ("h3", "合规与隐私"),
 ("ul", ["只读取企业官方公开招聘接口；robots 禁止的地址不请求；robots.txt 返回网页的站点（腾讯招聘、网易招聘）不视为许可，需本人看条款后手动核对。",
         "不抓取招聘聚合平台和社交平台；本站没有打开或抓取小红书。",
         "只保存岗位元数据（公司、标题、地点、日期、链接），不保存岗位描述全文；原始快照只留在本机，仓库里只放清单和校验值（samples/raw-manifest.json）。",
         "不展示任何个人联系方式；内推信息只写「有 / 无」和脱敏称呼，示例里的「李**」也是虚构的。",
         "筛选、导出全部在浏览器本地完成，不上传任何输入。"]),
 ("h3", "证据口径"),
 ("ul", [f"岗位快照抓取时间 {SNAP}（上海时间）；岗位会随时关闭，请以来源页为准。",
         "GitHub 数据取自 2026-12-17 04:53–04:57（上海时间）的查询，Stars 会变化。",
         "状态规则：更新 ≤7 天为「新」，8–30 天「有效」，31–60 天「待复核」，>60 天「下架」，都是建议值；页面按你打开当天的日期实时计算。",
         "定价、倍数和用时估算都是建议值或推断，已在原处标注。"]),
]

# ------------------------------------------------------------- page ------
NAV = [("tool", "05 筛选器"), ("brief", "01 需求"), ("salary", "02 年薪"), ("github", "03 GitHub"), ("global", "全球"),
       ("principles", "04 七问"), ("scale", "06 百倍"), ("risks", "07 风险"), ("models", "08 模型"), ("rounds", "09 迭代"), ("verify", "10 验证")]

def page():
    nav = "".join(f'<a href="#{a}">{E(b)}</a>' for a, b in NAV)
    body = [
        '<a class="skip-link" href="#tool">跳到岗位筛选器</a>',
        '<div class="progress" aria-hidden="true"><i id="progressBar"></i></div>',
        f'''<header class="nav">
  <a class="brand" href="#top" aria-label="SIDEBIZ No.10 首页"><span class="brand-mark"><i></i></span>SIDEBIZ <em>No.10</em></a>
  <nav class="nav-links" aria-label="章节导航">{nav}</nav>
  <span class="nav-meta"><span class="live-dot"></span>{E(SNAP[:10])} 快照</span>
</header>''',
        hero_html(),
        tool_html(),
        brief_html(),
        salary_html(),
        github_html(),
        global_html(),
        principles_html(),
        scale_html(),
        risks_html(),
        models_html(),
        rounds_html(),
        verify_html(),
        f'''<footer><div class="wrap foot-inner">
  <span class="fbrand"><span class="brand-mark"><i></i></span>SIDEBIZ · No.10 · 游戏 / HMI 设计岗位雷达</span>
  <div class="foot-links"><a href="report.md">长文 report.md</a><a href="samples/jobs.json">jobs.json</a><a href="trials/t1_out.json">trials</a><a href="https://github.com/wulinjun007/sidebiz-10-game-hmi-job-board" target="_blank" rel="noopener">GitHub 仓库</a></div>
  <span>方向 10 · 2026-12-17 · 证据口径见 <a href="#verify">#verify</a> · <a href="#top">回到顶部 ↑</a></span>
</div></footer>''',
    ]
    return f'''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>10 · 游戏 / HMI 设计岗位日更表 — 岗位雷达</title>
<meta name="description" content="只收企业官方公开来源的游戏交互、HMI、座舱 UX、动效、3D 设计岗位表：筛选、过期标记、CSV 与每日简报导出；20 个 GitHub 项目核验，Scrapy/Protego/Datasette/RapidFuzz 本机实测；全球渠道与 GitHub Top 50 设计参考。">
<meta name="theme-color" content="#000000">
<meta property="og:title" content="岗位很多，今天还有效的有几个？— 游戏 / HMI 设计岗位雷达">
<meta property="og:description" content="38 条真实设计岗 · 32 组去重后 · 14 条 7 天内更新 · 1 条 HMI 相关。只收官方来源，每条带核验时间，过期自动标记。">
<meta property="og:type" content="website">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E%3Crect width='64' height='64' rx='16' fill='%23000'/%3E%3Ccircle cx='32' cy='32' r='16' fill='none' stroke='%2364d2ff' stroke-width='4'/%3E%3Ccircle cx='32' cy='32' r='5' fill='%232997ff'/%3E%3C/svg%3E">
<link rel="stylesheet" href="styles.css"></head><body>
{"".join(body)}
<script src="samples/jobs-data.js"></script><script src="app.js"></script></body></html>'''
(ROOT / "index.html").write_text(page(), encoding="utf-8")

# ------------------------------------------------------------ report.md ----
md = ["# 方向 10｜垂直高时效日更信息库（游戏 / HMI 岗位招聘内推表）— 完整报告", "", "在线：https://wulinjun007.github.io/sidebiz-10-game-hmi-job-board/", ""]
for s in S:
    md.append(f"## {s['no']} {s['title']}"); md.append(s["lead"]); md.append("")
    if s["id"] == "github":
        md.append("### 统一样题"); md.append(UNIFIED_TASK); md.append(""); md.append("**交付物**"); md += [f"- {x}" for x in UNIFIED_DELIVER]
        md.append(""); md.append("**通过标准**"); md += [f"{i+1}. {x}" for i, x in enumerate(UNIFIED_PASS)]
        md.append("\n候选 24 个，排除：" + "；".join(f"{k}（{v}）" for k, v in EXCLUDED.items()) + f"。实纳 {len(repos)} 个。\n")
        md.append("| # | 项目 | commit | 日期 | ★ | 许可 | 适配/协同/追踪/维护 | 总分 | 状态 |\n|---|---|---|---|---|---|---|---|---|")
        md += [f"| {r['rank']} | {r['name']} | {r['sha']} | {r['date']} | {r['stars']} | {r['lic']} | {r['fit']}/{r['collab']}/{r['track']}/{r['maint']} | {r['score']} | {r['status']} |" for r in repos]
        for r in repos:
            md += ["", f"#### #{r['rank']:02d} {r['name']}", f"- 核心机制：{r['mech']}", f"- 可借用：{r['borrow']}", f"- 位置与调度：{r['where']}", f"- 证据：{r['ev']}", f"- 试跑：`{r['cmd']}`"]
        md.append("")
    else:
        md.append(render_blocks(s["blocks"], md=True)); md.append("")
    if s["id"] == "principles":
        md.append("## 05 网站与筛选器"); md.append(f"岗位信息表筛选器：{len(REAL)} 条真实岗位（{len(CO_N)} 家官方招聘板，抓取于 {SNAP} 上海时间）+ 8 条示例数据。可按方向、地区、资深度、更新时间、来源可信度、关键词筛选；显示最后核验时间和状态；同岗多地合并；导出 CSV 和每日简报草稿。视觉：Apple keynote / bento slides 风格（深色沉浸 + 浅色数据区 + 系统字体 + 克制动效）。\n")
md.append("## 07 20 项风险\n\n| # | 风险 | 做法 | 检测信号 |\n|---|---|---|---|"); md += [f"| {i+1} | {a} | {b} | {c} |" for i, (a, b, c) in enumerate(RISKS)]
md.append("\n## 08 思维模型\n\n| # | 模型 | 落点 | 核对 |\n|---|---|---|---|"); md += [f"| {i+1} | {a} | {b} | {c} |" for i, (a, b, c) in enumerate(MODELS)]
md.append("\n补充："); md += [f"- {a}：{b}" for a, b in EXTRA]
md.append("\n## 09 五轮迭代"); md += [f"- R{x['r']} {x['title']}：{x['change']}（检查：{x['check']} → {x['result']}）" for x in ROUNDS]
md.append("\n## 10 价值、有效性与数据验证\n"); md.append(render_blocks(VERIFY, md=True))
(ROOT / "report.md").write_text("\n".join(md), encoding="utf-8")
print("built", len(repos), len(REAL), SNAP, dict(CO_N), HMI_N, "html", (ROOT / "index.html").stat().st_size, "css", (ROOT / "styles.css").stat().st_size)
