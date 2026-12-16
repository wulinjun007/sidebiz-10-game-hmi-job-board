# -*- coding: utf-8 -*-
import json, html, base64, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from _content import REPOS, EXCLUDED
from _sections import S, RISKS, MODELS, EXTRA
E = html.escape
BT = chr(96)
C = dict(paper="#efeee9", paper2="#dcd9cf", ink="#111111", green="#111111", green2="#006d96", red="#b3261e", muted="#5a564c", rule="#8a8578", ok="#1f6b2f", yellow="#006d96")

repos = []
for i, r in enumerate(REPOS):
    name, sha, date, stars, lic, fit, collab, track, maint, status, mech, borrow, where, ev, cmd, ctrl = r
    repos.append(dict(name=name, sha=sha, date=date, stars=stars, lic=lic, fit=fit, collab=collab, track=track, maint=maint,
                      score=fit+collab+track+maint, status=status, mech=mech, borrow=borrow, where=where, ev=ev, cmd=cmd, ctrl=ctrl))
repos.sort(key=lambda x: (-x["score"], -x["stars"]))
for i, r in enumerate(repos, 1): r["rank"] = i
(ROOT/"samples"/"ranked-repos.json").write_text(json.dumps(repos, ensure_ascii=False, indent=1), encoding="utf-8")

def wrap(t, n):
    import re
    toks = re.findall(r'[A-Za-z0-9_.\-/+:()]+ ?|.', t)
    out, cur, w = [], "", 0.0
    for tk in toks:
        tw = sum(0.56 if ord(c) < 128 else 1 for c in tk)
        if w + tw > n and cur:
            out.append(cur.rstrip()); cur, w = "", 0.0
        cur += tk; w += tw
    if cur: out.append(cur.rstrip())
    return out

def repo_svg(r):
    lanes = [x.split("：", 1)[-1] for x in r["where"].split(" / ")]
    heads = ["客户端", "推理", "交接", "存储"]
    st_col = C["ok"] if r["status"] == "实测通过" else (C["red"] if r["status"] == "实测受限" else C["muted"])
    g = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 720 300" role="img" aria-label="{E(r["name"])} 结构图" font-family="Noto Serif SC,Songti SC,PingFang SC,serif">',
         f'<rect width="720" height="300" fill="{C["paper"]}"/>',
         f'<rect x="0" y="0" width="720" height="44" fill="{C["green"]}"/>',
         f'<text x="18" y="28" fill="#eef1e4" font-size="15" font-weight="600">#{r["rank"]:02d}  {E(r["name"])}</text>',
         f'<text x="702" y="28" fill="#7fd3f2" font-size="12" text-anchor="end" font-family="IBM Plex Mono,ui-monospace,monospace">{r["sha"]} · {r["date"]}</text>']
    for k in range(4):
        x = 18 + k * 176
        g.append(f'<rect x="{x}" y="62" width="156" height="104" fill="#f7f6f1" stroke="{C["rule"]}" rx="4"/>')
        g.append(f'<text x="{x+10}" y="82" fill="{C["green"]}" font-size="12" font-weight="700">{heads[k]}</text>')
        for j, ln in enumerate(wrap(lanes[k] if k < len(lanes) else "—", 11)[:4]):
            g.append(f'<text x="{x+10}" y="{102+j*17}" fill="{C["ink"]}" font-size="12">{E(ln)}</text>')
        if k < 3:
            g.append(f'<path d="M{x+158} 114 l14 0 m-5 -5 l5 5 l-5 5" stroke="{C["ink"]}" fill="none" stroke-width="1.4"/>')
    cx = 18
    for c in r["ctrl"]:
        w = 14 + len(c) * 7.2
        g.append(f'<rect x="{cx}" y="182" width="{w:.0f}" height="22" fill="none" stroke="{C["green2"]}"/>')
        g.append(f'<text x="{cx+7}" y="197" fill="{C["green2"]}" font-size="12" font-family="IBM Plex Mono,ui-monospace,monospace">{E(c)}</text>')
        cx += w + 8
    bars = [("适配", r["fit"], 40), ("协同", r["collab"], 30), ("追踪", r["track"], 20), ("维护", r["maint"], 10)]
    bx = 18
    for lab, v, mx in bars:
        g.append(f'<text x="{bx}" y="232" fill="{C["muted"]}" font-size="11">{lab} {v}/{mx}</text>')
        g.append(f'<rect x="{bx}" y="240" width="120" height="8" fill="{C["paper2"]}"/><rect x="{bx}" y="240" width="{120*v/mx:.0f}" height="8" fill="{C["green2"]}"/>')
        bx += 140
    g.append(f'<text x="590" y="250" fill="{C["ink"]}" font-size="26" font-weight="700" font-family="IBM Plex Mono,ui-monospace,monospace">{r["score"]}</text>')
    g.append(f'<rect x="560" y="262" width="142" height="26" fill="none" stroke="{st_col}" stroke-width="2" transform="rotate(-3 631 275)"/>')
    g.append(f'<text x="631" y="280" fill="{st_col}" font-size="13" font-weight="700" text-anchor="middle" transform="rotate(-3 631 275)">{E(r["status"])}</text>')
    g.append(f'<text x="18" y="282" fill="{C["muted"]}" font-size="11">★{r["stars"]} · {E(r["lic"])}</text>')
    g.append('</svg>')
    return "\n".join(g)

for r in repos:
    (ROOT/"diagrams"/f"repo-{r['rank']:02d}.svg").write_text(repo_svg(r), encoding="utf-8")

NODES = {"in":(20,150,"来源清单|robots 审计"),"parse":(170,150,"抓取|官方接口快照"),"gen":(320,150,"remote LLM|方向归类"),
         "val":(500,150,"去重|过期判断"),"gate":(660,150,"interrupt|人工核对"),"out":(820,150,"发布|日更表·简报"),
         "local":(320,40,"fallback|本地关键词规则"),"regen":(500,270,"只重核|被退回的一条")}
EDGES = [("in","parse","n t r"),("parse","gen","n t r"),("gen","val","n r"),("val","gate","n t r"),("gate","out","n t r"),
         ("gen","local","t"),("local","val","t"),("gate","regen","r"),("regen","val","r")]
def branch_svg(inline=False):
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 340" role="img" aria-label="正常执行/模型超时/人工退回 三分支总图" class="branch-svg" font-family="PingFang SC,Noto Sans SC,sans-serif">',
         f'<rect width="960" height="340" fill="{C["paper"]}"/>']
    for a, b, cls in EDGES:
        x1, y1, _ = NODES[a]; x2, y2, _ = NODES[b]
        o.append(f'<line class="e {cls}" data-a="{a}" data-b="{b}" x1="{x1+120 if x2>x1 else x1+60}" y1="{y1+20 if x2>x1 else (y1 if y2<y1 else y1+40)}" x2="{x2 if x2>x1 else x2+60}" y2="{y2+20 if x2>x1 else (y2+40 if y2<y1 else y2)}" stroke="{C["rule"]}" stroke-width="2.5"/>')
    for k, (x, y, t) in NODES.items():
        o.append(f'<g class="nd" data-n="{k}"><rect x="{x}" y="{y}" width="120" height="40" rx="5" fill="#f7f6f1" stroke="{C["rule"]}" stroke-width="1.6"/>')
        for j, ln in enumerate((t.split("|") if "|" in t else wrap(t, 9))[:2]):
            o.append(f'<text x="{x+60}" y="{y+17+j*15}" text-anchor="middle" font-size="12" fill="{C["ink"]}">{E(ln)}</text>')
        o.append('</g>')
    o.append(f'<text x="20" y="325" font-size="12" fill="{C["muted"]}">黑＝正常 · 红＝模型超时 · 虚线＝人工退回 ｜ 抓取、robots、去重为本机实测（t2–t4）；退回机制参照方向 06</text></svg>')
    return "\n".join(o)
(ROOT/"diagrams"/"branch-flows.svg").write_text(branch_svg(), encoding="utf-8")

def score_chart():
    h = 26 * len(repos) + 30
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 {h}" role="img" aria-label="20 个项目加权得分" font-family="PingFang SC,Noto Sans SC,sans-serif">']
    cols = ["#111111", "#006d96", "#8a8578", "#b3261e"]
    for i, r in enumerate(repos):
        y = 10 + i * 26
        o.append(f'<text x="250" y="{y+14}" text-anchor="end" font-size="12" fill="{C["ink"]}" font-family="IBM Plex Mono,ui-monospace,monospace">{r["rank"]:02d} {E(r["name"])}</text>')
        x = 260
        for v, col in zip([r["fit"], r["collab"], r["track"], r["maint"]], cols):
            w = v * 5.6
            o.append(f'<rect x="{x:.1f}" y="{y+2}" width="{w:.1f}" height="16" fill="{col}"/>'); x += w
        o.append(f'<text x="{x+8:.1f}" y="{y+15}" font-size="12" fill="{C["ink"]}" font-weight="700">{r["score"]}</text>')
        sc = C["red"] if r["status"]=="实测受限" else (C["ok"] if r["status"]=="实测通过" else C["muted"])
        o.append(f'<text x="890" y="{y+15}" text-anchor="end" font-size="11" fill="{sc}">{E(r["status"])}</text>')
    y = 10 + len(repos) * 26
    for j, (lab, col) in enumerate(zip(["业务适配", "本地远程协同", "运行追踪恢复", "维护许可"], cols)):
        o.append(f'<rect x="{260+j*120}" y="{y+4}" width="10" height="10" fill="{col}"/><text x="{274+j*120}" y="{y+13}" font-size="11" fill="{C["muted"]}">{lab}</text>')
    o.append('</svg>')
    return "\n".join(o)

def render_blocks(blocks, md=False):
    out = []
    for b in blocks:
        t = b[0]
        if t == "h3": out.append(f"### {b[1]}" if md else f"<h3>{E(b[1])}</h3>")
        elif t == "p": out.append(b[1] if md else f"<p>{E(b[1])}</p>")
        elif t == "note": out.append(f"> {b[1]}" if md else f'<p class="note">{E(b[1])}</p>')
        elif t in ("ul", "ol"):
            if md: out.append("\n".join((f"{i+1}. " if t == "ol" else "- ") + x for i, x in enumerate(b[1])))
            else: out.append(f"<{t}>" + "".join(f"<li>{E(x)}</li>" for x in b[1]) + f"</{t}>")
        elif t == "table":
            hd, rows = b[1], b[2]
            if md:
                out.append("| " + " | ".join(hd) + " |\n|" + "---|" * len(hd) + "\n" + "\n".join("| " + " | ".join(str(c).replace("|", "/") for c in r) + " |" for r in rows))
            else:
                out.append('<div class="tw"><table class="ledger"><thead><tr><th class="n">#</th>' + "".join(f"<th>{E(h)}</th>" for h in hd) + "</tr></thead><tbody>" +
                           "".join(f'<tr><td class="n">{i+1:02d}</td>' + "".join(f"<td>{E(str(c))}</td>" for c in r) + "</tr>" for i, r in enumerate(rows)) + "</tbody></table></div>")
        md and out.append("")
    return "\n".join(out)





for key, fn in [("hero", "hero-paper.jpg"), ("sort", "sort-desk-sm.jpg"), ("hmi", "cockpit-board-sm.jpg")]:
    b = base64.b64encode((ROOT/"assets"/fn).read_bytes()).decode()
    (ROOT/f"assets-data-{key}.js").write_text("window.IMG=window.IMG||{};window.IMG['" + key + "']='data:image/jpeg;base64," + b + "';", encoding="utf-8")
FULL = json.loads((ROOT/"samples"/"full-shas.json").read_text(encoding="utf-8"))
T1 = json.loads((ROOT/"trials"/"t1_out.json").read_text(encoding="utf-8"))
T2 = json.loads((ROOT/"trials"/"t2_out.json").read_text(encoding="utf-8"))
T3 = json.loads((ROOT/"trials"/"t3_out.json").read_text(encoding="utf-8"))
T4 = json.loads((ROOT/"trials"/"t4_out.json").read_text(encoding="utf-8"))
JOBS = json.loads((ROOT/"samples"/"jobs.json").read_text(encoding="utf-8"))
REAL = [j for j in JOBS if not j["sample"]]
SNAP = max(j["fetched_at"] for j in REAL)
keep = ["id","company","industry","title","category","seniority","location","first_published","updated","url","source","credibility","fetched_at","last_verified","sample","referral","group"]
(ROOT/"samples"/"jobs-data.js").write_text("window.JOBS=" + json.dumps([{k: j.get(k, "") for k in keep} for j in JOBS], ensure_ascii=False) + ";window.SNAP=" + json.dumps(SNAP) + ";", encoding="utf-8")
from collections import Counter
COMP = Counter(j["company"] for j in REAL)
CN_REAL = sum(1 for j in REAL if any(k in j["location"] for k in ["China", "上海", "北京", "广州", "深圳", "杭州", "成都"]))

UNIFIED = dict(
  task="输入：一份来源清单（10 个企业官方公开招聘板）。处理：先做 robots 审计，再按每源 1 秒的间隔抓取当天快照；按关键词把设计岗归到五个方向，同公司、同用工类型、相似标题的岗位合并；按更新日期标「新 / 有效 / 待复核 / 下架」。人只核对新增和状态变化的条目。输出：带来源链接与核验时间的岗位表、CSV、每日简报草稿。",
  deliver=["岗位表：每条都有来源链接、抓取时间、最后核验时间、状态","robots 审计结论（允许 / 禁止 / robots 返回网页需人工看条款）","去重分组（group 字段）","每日简报草稿（不含示例数据、不含任何联系方式）"],
  passc=["robots 禁止的地址一次都不请求","每条真实岗位都能点回企业官方页面","同一岗位多地发布只算一组","入库字段扫描到的手机号、微信号、邮箱为 0"])

rounds_path = ROOT/"iterations"/"rounds.json"
ROUNDS = json.loads(rounds_path.read_text(encoding="utf-8")) if rounds_path.exists() else []

VERIFY = [
 ("h3","这个网站的价值"),
 ("ul",["把方向 10 从「做一张汇总表去卖」改写成「先给自己用的、只收官方来源的设计岗日更表」，并给出 7 天验证方法与止损线。",
        f"提供一个可用的岗位筛选器：{len(REAL)} 条真实岗位全部来自企业官方公开招聘板，每条有来源和抓取时间；示例数据单独标注、可一键隐藏。",
        "抓取、robots 审计、去重、入库四步都在本机跑过，结果文件公开在 trials/。",
        "直接服务你的 HMI 转型：表格里能看到哪些公司在招动效、3D 和体验设计，以及 HMI 岗在海外官方板上有多少。"]),
 ("h3","有效性怎么验证"),
 ("table",["要验证什么","指标","数据从哪里来","当前状态"],[
  ["抓取遵守 robots","被禁止的地址请求数 = 0","trials/t2_out.json（robots_forbidden 计数）","已实测"],
  ["来源可以合规读取","每个来源有审计结论","trials/t3_out.json","已实测 7 个地址"],
  ["去重有效","去重后组数 < 条数，合同岗不与正式岗合并",f"trials/t4_out.json（{T4['rows']} 条 → {T4['fuzzy_groups']} 组）","已实测"],
  ["表格可筛选、可导出","分面查询有结果；联系方式扫描 0 处",f"trials/t1_out.json（{T1['facet_ms']} ms，pii_hits={T1['pii_hits']}）","已实测"],
  ["岗位量够不够日更","7 天去重后新增 ≥35（建议值）","连续 7 天的快照","未开始"],
  ["有人愿意付费","7 天咨询 / 成交","平台后台（本人查看）","未上架"]]),
 ("h3","必要性怎么判断"),
 ("ul",["已知证据（需求原文，第三方榜单累计口径，不是单日销量）：「小师姐Emma」27 届实习/秋招汇总表 5.9 元 / ≈1.1万；「嬛嬛坏坏学姐」校招汇总表（日更）9.9 元 / 7184；「十星上岸学姐」编制招聘信息表 13.8 元 / 6354；校招/实习/银行招聘与笔试类 20 个商品累计已售 57,154，中位 9.99 元。",
        f"本站实测的反面证据：{len(REAL)} 条真实设计岗里，HMI 相关只有 {T1['facets']['category'].get('HMI/座舱 UX', 0)} 条（且是工程向）；Waymo、Nuro、Faraday Future 今天没有设计岗。中国地区的真实岗位 {CN_REAL} 条。",
        "未知：国内车企和游戏公司官方页面的岗位量（多为单页应用，未自动抓取）；日更投入与退订风险。",
        "止损线与成功线见 01 ④，都是建议值，不是已验证的市场数据。"]),
 ("h3","合规与隐私"),
 ("ul",["只读取企业官方公开招聘接口；robots 禁止的地址不请求；robots.txt 返回网页的站点（腾讯招聘、网易招聘）不视为许可，需本人看条款后手动核对。",
        "不抓取招聘聚合平台和社交平台；本站没有打开或抓取小红书。",
        "只保存岗位元数据（公司、标题、地点、日期、链接），不保存岗位描述全文；原始快照只留在本机，仓库里只放清单和校验值（samples/raw-manifest.json）。",
        "不展示任何个人联系方式；内推信息只写「有 / 无」和脱敏称呼，示例里的「李**」也是虚构的。",
        "筛选、导出全部在浏览器本地完成，不上传任何输入。"]),
 ("h3","证据口径"),
 ("ul",[f"岗位快照抓取时间 {SNAP}（上海时间）；岗位会随时关闭，请以来源页为准。",
        "GitHub 数据取自 2026-12-17 04:53–04:57（上海时间）的查询，Stars 会变化。",
        "状态规则：更新 ≤7 天为「新」，8–30 天「有效」，31–60 天「待复核」，>60 天「下架」，都是建议值；页面按你打开当天的日期实时计算。",
        "定价、倍数和用时估算都是建议值或推断，已在原处标注。"])
]

def H(s):
    return f'<header class="sh"><span class="no">{s["no"]}</span><div><h2>{E(s["title"])}</h2><p class="lead">{E(s["lead"])}</p></div></header>'
def stcls(s): return {"实测通过": "ok", "实测受限": "lim"}.get(s, "doc")

def page():
    sec = {s["id"]: s for s in S}
    gh = sec["github"]
    rows = "".join(f'<tr class="{"hot" if r["rank"]<=3 else ""}"><td class="n">{r["rank"]:02d}</td><td><a href="#r{r["rank"]:02d}">{E(r["name"])}</a><br><span class="small">★{r["stars"]} · {E(r["lic"])}</span></td><td class="mono">{r["sha"]}<br><span class="small">{r["date"]}</span></td><td class="mono b">{r["score"]}</td><td><span class="st st-{stcls(r["status"])}">{E(r["status"])}</span></td><td>{E(r["mech"])}</td></tr>' for r in repos)
    cards = "".join(f'<article class="card" id="r{r["rank"]:02d}"><object data="diagrams/repo-{r["rank"]:02d}.svg" type="image/svg+xml" aria-label="{E(r["name"])} 结构图"></object><dl><dt>仓库</dt><dd><a href="https://github.com/{r["name"]}">github.com/{E(r["name"])}</a> · <a href="https://github.com/{r["name"]}/commit/{FULL.get(r["name"], r["sha"])}">commit {r["sha"]}</a></dd><dt>核心机制</dt><dd>{E(r["mech"])}</dd><dt>可借用</dt><dd>{E(r["borrow"])}</dd><dt>位置与调度</dt><dd>{E(r["where"])}</dd><dt>证据</dt><dd>{E(r["ev"])}</dd><dt>试跑指令</dt><dd><code>{E(r["cmd"])}</code></dd></dl></article>' for r in repos)
    t3rows = "".join(f'<li><span class="mono">{E(c["url"].split("//")[1][:58])}</span> → <b>{E(c["decision"])}</b></li>' for c in T3["checks"])
    gh_html = H(gh) + f'''
<div class="unified"><h3>统一样题</h3><p>{E(UNIFIED["task"])}</p>
<div class="two"><div><h4>交付物</h4><ul>{"".join(f"<li>{E(x)}</li>" for x in UNIFIED["deliver"])}</ul></div>
<div><h4>通过标准</h4><ol>{"".join(f"<li>{E(x)}</li>" for x in UNIFIED["passc"])}</ol></div></div>
<ul class="small"><li>查询方式：按合规抓取、robots 解析、网页变化监测、数据发布、去重、个人信息脱敏、岗位汇总仓库七类列候选，再用 repo: 精确核验 Stars、许可证和归档状态，并用 listCommits 取最新 commit。</li><li>候选 24 个，实纳 20 个。排除 4 个：<ul>{"".join(f"<li>{E(k)}：{E(v)}</li>" for k, v in EXCLUDED.items())}</ul></li><li>评分：业务适配 40 + 本地与远程协同 30 + 运行追踪与恢复 20 + 维护与许可 10。没有 LICENSE 文件、AGPL 或停更的项目在最后一项扣分；Stars 只在同分时排序。</li></ul></div>
<h3>加权得分</h3><div class="chart">{score_chart()}</div>
<h3>排名总表</h3>
<div class="tw"><table class="ledger dense"><thead><tr><th class="n">#</th><th>项目</th><th>commit</th><th>得分</th><th>状态</th><th>核心机制</th></tr></thead><tbody>{rows}</tbody></table></div>
<h3>三分支总图</h3>
<div class="branch" id="branch"><div class="tabs" role="tablist">
<button class="on" data-b="n" role="tab">正常执行</button><button data-b="t" role="tab">模型超时</button><button data-b="r" role="tab">人工退回</button>
<button class="step" id="stepBtn">逐步播放 ▸</button></div>
<div class="svgwrap">{branch_svg(True)}</div>
<p id="branchNote" class="note"></p></div>
<h3>Top 3 试跑结果</h3>
<div class="tw"><table class="ledger"><thead><tr><th class="n">#</th><th>项目</th><th>做了什么</th><th>结果</th></tr></thead><tbody>
<tr><td class="n">01</td><td>Datasette {E(T1["datasette"].split()[-1])} + sqlite-utils 4.4</td><td>把 {T1["real_rows"]} 条真实岗位写入 jobs.db，建状态视图 jobs_status，本地起服务后用 JSON API 查分面</td><td><span class="st st-ok">实测通过</span> 分面查询 {T1["facet_ms"]} ms；状态：新 {T1["status_facet"].get("新",0)}、有效 {T1["status_facet"].get("有效",0)}、待复核 {T1["status_facet"].get("待复核",0)}；联系方式扫描 {T1["pii_hits"]} 处；全程 {T1["total_s"]} s</td></tr>
<tr><td class="n">02</td><td>Scrapy {E(T2["scrapy"])}（ROBOTSTXT_OBEY）</td><td>抓 Epic Games、Motional 两个官方招聘板，并故意加入一个 robots 禁止的 /embed/ 地址</td><td><span class="st st-ok">实测通过</span> 两板均 200，{T2["fetched"]["epicgames"]["jobs"]} + {T2["fetched"]["motional"]["jobs"]} 条；被 robots 拦截 {T2["robots_forbidden"]} 次，没有发出请求；{T2["seconds"]} s。发现：2.20 版不再调用 start_requests()，要写 async def start()</td></tr>
<tr><td class="n">03</td><td>Protego {E(T3["protego"])}</td><td>对 7 个候选地址做 robots 审计</td><td><span class="st st-ok">实测通过</span><ul class="mini">{t3rows}</ul></td></tr>
<tr><td class="n">+</td><td>RapidFuzz {E(T4["rapidfuzz"])}</td><td>同公司、同用工类型、标题相似度 ≥{T4["threshold"]} 合并</td><td><span class="st st-ok">实测通过</span> {T4["rows"]} 条 → {T4["fuzzy_groups"]} 组，{T4["ms"]} ms；不区分合同工时会错并成 {T4["naive_groups_without_type"]} 组，已修正</td></tr>
</tbody></table></div>
<p class="note">最值得移植的一项机制：<b>Scrapy 的 ROBOTSTXT_OBEY + Protego 审计，配合每条记录的「来源链接、抓取时间、最后核验时间」三个字段</b>。合规在抓取层自动拦截，信任靠字段公开给读者自己核对；过期下架就用「来源消失或超过 60 天」这条规则（建议值）。</p>
<h3>逐项图解与试跑指令</h3><div class="cards">{cards}</div>
'''
    risks_html = H(dict(no="07", title="20 项风险：方向 10 × HMI 主线", lead="每一项给出在本方向上的具体做法和可检测信号。")) + '<div class="tw"><table class="ledger dense"><thead><tr><th class="n">#</th><th>风险</th><th>本方向做法</th><th>检测信号</th></tr></thead><tbody>' + "".join(f'<tr><td class="n">{i+1:02d}</td><td class="b">{E(a)}</td><td>{E(b)}</td><td>{E(c)}</td></tr>' for i, (a, b, c) in enumerate(RISKS)) + "</tbody></table></div>"
    models_html = H(dict(no="08", title="20 个思维模型核对", lead="逐项对照网站内容；原清单缺少信息时效和数据合规专用的模型，补充 6 个。")) + '<div class="tw"><table class="ledger dense"><thead><tr><th class="n">#</th><th>模型</th><th>在方向 10 的落点</th><th>核对</th></tr></thead><tbody>' + "".join(f'<tr><td class="n">{i+1:02d}</td><td class="b">{E(a)}</td><td>{E(b)}</td><td class="mono">{E(c)}</td></tr>' for i, (a, b, c) in enumerate(MODELS)) + '</tbody></table></div><h3>补充模型</h3><div class="tw"><table class="ledger"><thead><tr><th class="n">+</th><th>模型</th><th>怎么用</th></tr></thead><tbody>' + "".join(f'<tr><td class="n">+{i+1}</td><td class="b">{E(a)}</td><td>{E(b)}</td></tr>' for i, (a, b) in enumerate(EXTRA)) + "</tbody></table></div>"
    rounds_html = H(dict(no="09", title="去 AI 味：5 轮迭代记录", lead="每轮写发现、改动和检查结果。检查由脚本或截图完成，原始记录见 iterations/ROUND_LOG.md。")) + '<ol class="rounds">' + "".join(f'<li><b>R{x["r"]} · {E(x["title"])}</b><p>发现：{E(x["found"])}</p><p>改动：{E(x["change"])}</p><p class="mono small">检查：{E(x["check"])} → {E(x["result"])}</p></li>' for x in ROUNDS) + "</ol>"
    tool_html = f'''<header class="sh"><span class="no">05</span><div><h2>岗位信息表筛选器</h2><p class="lead">{len(REAL)} 条真实岗位来自 {len(COMP)} 家公司的官方公开招聘板（共抓取 10 个，其余 4 个今天没有匹配的设计岗），抓取于 {SNAP}（上海时间）；另有 8 条「示例数据」演示国内岗位的样子，可以隐藏。状态按你打开页面当天计算。筛选和导出都在浏览器本地完成。</p></div></header>
<div class="cls"><div id="stale" class="stale" hidden></div>
<div class="filters">
<fieldset class="dir"><legend>方向</legend><div id="fDir" class="chips"></div></fieldset>
<label>地区<select id="fCity"></select></label>
<label>资深度<select id="fSen"></select></label>
<label>更新时间<select id="fAge"><option value="999">不限</option><option value="7">7 天内</option><option value="30">30 天内</option><option value="60">60 天内</option></select></label>
<label>来源可信度<select id="fCred"><option value="all">全部</option><option value="A 官方">A 官方</option><option value="示例">仅示例数据</option></select></label>
<label class="grow">关键词<input id="fQ" type="search" placeholder="公司或岗位，如 UX、Animator"></label>
<div class="toggles"><label><input type="checkbox" id="fEx" checked> 显示示例数据</label><label><input type="checkbox" id="fGrp" checked> 同岗多地合并</label><label><input type="checkbox" id="fOff"> 显示已下架</label></div>
</div>
<div class="meters" id="meters" aria-live="polite"></div>
<p class="swipe">← 表格可左右滑动 →</p><div class="tw jobs"><table class="ledger dense" id="jobT"><caption class="sr">岗位筛选结果：状态、公司、岗位、方向、资深度、地点、更新日期、最后核验时间、来源、内推</caption><thead><tr><th>状态</th><th>公司</th><th>岗位</th><th>方向</th><th>资深度</th><th>地点</th><th>更新</th><th>最后核验</th><th>来源</th><th>内推</th></tr></thead><tbody id="jobB"></tbody></table></div>
<div class="outs"><div class="btns"><button id="csv" class="btn">导出 CSV</button><button id="brief" class="btn ghost">生成每日简报草稿</button><button id="copy" class="btn ghost" hidden>复制简报</button></div>
<pre id="briefOut" class="code" tabindex="0" aria-label="每日简报草稿" hidden></pre>
<p class="small">状态规则（建议值）：更新 ≤7 天「新」，8–30 天「有效」，31–60 天「待复核」，超过 60 天「下架」。简报草稿不含示例数据和任何联系方式，发布前请逐条点开来源核对。</p></div></div>'''
    toc = "".join(f'<a href="#{a}">{b}</a>' for a, b in [("tool","05 筛选器"),("brief","01 需求"),("salary","02 年薪"),("github","03 GitHub"),("principles","04 七问"),("scale","06 百倍"),("risks","07 风险"),("models","08 模型"),("rounds","09 迭代"),("verify","10 验证")])
    body = [f'''<div class="masthead"><span>SIDEBIZ · No.10</span><span>游戏 / HMI 设计岗位分类版</span><span>{SNAP[:10]}</span></div>
<section id="top" class="hero"><div class="hero-txt"><p class="kicker">CLASSIFIEDS · GAME UX · HMI · MOTION · 3D</p>
<h1>岗位很多，<br>今天<span class="cu">还有效</span>的<br>有几个？</h1>
<p>招聘汇总表卖 5.9–13.8 元也有人买，因为求职者没时间逐个翻官网。这里研究的是：能不能做一张<b>只收官方来源</b>、<b>每条带核验时间</b>、<b>过期自动标记</b>的游戏交互 / HMI 设计岗位表。先给你自己的转型用，7 天后再决定要不要上架。</p>
<ul class="facts"><li><b>{len(REAL)}</b><span>条真实设计岗<br>抓 10 个官方板，{len(COMP)} 家有</span></li><li><b>{T4["fuzzy_groups"]}</b><span>组<br>去重之后</span></li><li><b>{T1["facets"]["category"].get("HMI/座舱 UX", 0)}</b><span>条 HMI 相关<br>海外官方板很少</span></li></ul>
<nav class="toc">{toc}</nav></div>
<figure class="hero-img"><img data-img="hero" alt="木桌上摊开的报纸分类广告版，几则广告被蓝色铅笔圈出，旁边放着一杯咖啡" width="1280" height="720"><figcaption>示意图（AI 生成）</figcaption></figure></section>''']
    body.append(f'<section id="tool">{tool_html}</section>')
    body.append(f'<section id="brief">{H(sec["brief"])}{render_blocks(sec["brief"]["blocks"])}<figure class="inline-img"><img data-img="sort" alt="水泥台面上三叠岗位卡片按颜色分组，旁边有放大镜和日期戳" width="720" height="540"><figcaption>去重与归类：同一岗位只留一叠（示意图，AI 生成）</figcaption></figure></section>')
    body.append(f'<section id="salary">{H(sec["salary"])}{render_blocks(sec["salary"]["blocks"])}</section>')
    body.append(f'<section id="github">{gh_html}</section>')
    body.append(f'<section id="principles">{H(sec["principles"])}{render_blocks(sec["principles"]["blocks"])}</section>')
    body.append(f'<section id="scale">{H(sec["scale"])}{render_blocks(sec["scale"]["blocks"])}<figure class="inline-img"><img data-img="hmi" alt="黄昏时分的车内，副驾座椅上放着一叠分类广告报纸，中控屏亮着" width="720" height="540"><figcaption>转向座舱：HMI 岗位要靠国内官网手动补齐（示意图，AI 生成）</figcaption></figure></section>')
    body.append(f'<section id="risks">{risks_html}</section>')
    body.append(f'<section id="models">{models_html}</section>')
    body.append(f'<section id="rounds">{rounds_html}</section>')
    body.append(f'<section id="verify" class="verify">{H(dict(no="10", title="价值、有效性与数据验证", lead="本页是全站唯一的验证说明页。"))}{render_blocks(VERIFY)}<p class="small">长文：<a href="report.md">report.md</a> · 数据：<a href="samples/jobs.json">jobs.json</a> · <a href="samples/raw-manifest.json">raw-manifest.json</a> · <a href="samples/ranked-repos.json">ranked-repos.json</a> · <a href="samples/verified-repos.json">verified-repos.json</a> · 试跑：<a href="trials/t1_out.json">t1</a> / <a href="trials/t2_out.json">t2</a> / <a href="trials/t3_out.json">t3</a> / <a href="trials/t4_out.json">t4</a> · 脚本：<a href="trials/build_dataset.py">build_dataset.py</a> · 迭代：<a href="iterations/ROUND_LOG.md">ROUND_LOG.md</a></p></section>')
    return f'''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>10 · 游戏 / HMI 设计岗位日更表</title>
<meta name="description" content="只收企业官方公开来源的游戏交互、HMI、座舱 UX、动效、3D 设计岗位表：筛选、过期标记、CSV 与每日简报导出；20 个 GitHub 项目核验，Scrapy/Protego/Datasette/RapidFuzz 本机实测。">
<link rel="icon" href="data:,"><link rel="stylesheet" href="styles.css"></head><body>
{"".join(body)}
<footer><span>方向 10 · 2026-12-17 · 证据口径见 #verify</span><a href="#top">回到顶部 ↑</a></footer>
<script src="samples/jobs-data.js"></script><script src="assets-data-hero.js"></script><script src="assets-data-sort.js"></script><script src="assets-data-hmi.js"></script><script src="app.js"></script></body></html>'''
(ROOT/"index.html").write_text(page(), encoding="utf-8")

md = ["# 方向 10｜垂直高时效日更信息库（游戏 / HMI 岗位招聘内推表）— 完整报告", "", "在线：https://wulinjun007.github.io/sidebiz-10-game-hmi-job-board/", ""]
for s in S:
    md.append(f"## {s['no']} {s['title']}"); md.append(s["lead"]); md.append("")
    if s["id"] == "github":
        md.append("### 统一样题"); md.append(UNIFIED["task"]); md.append(""); md.append("**交付物**"); md += [f"- {x}" for x in UNIFIED["deliver"]]
        md.append(""); md.append("**通过标准**"); md += [f"{i+1}. {x}" for i, x in enumerate(UNIFIED["passc"])]
        md.append("\n候选 24 个，排除：" + "；".join(f"{k}（{v}）" for k, v in EXCLUDED.items()) + "。实纳 20 个。\n")
        md.append("| # | 项目 | commit | 日期 | ★ | 许可 | 适配/协同/追踪/维护 | 总分 | 状态 |\n|---|---|---|---|---|---|---|---|---|")
        md += [f"| {r['rank']} | {r['name']} | {r['sha']} | {r['date']} | {r['stars']} | {r['lic']} | {r['fit']}/{r['collab']}/{r['track']}/{r['maint']} | {r['score']} | {r['status']} |" for r in repos]
        md.append(f"\n### Top 3 试跑\n- Datasette：{T1['real_rows']} 条入库，分面 {T1['facet_ms']} ms，状态 {T1['status_facet']}，pii_hits={T1['pii_hits']}\n- Scrapy {T2['scrapy']}：{T2['fetched']}，robots 拦截 {T2['robots_forbidden']} 次，{T2['seconds']} s\n- Protego {T3['protego']}：" + "；".join(f"{c['url']} → {c['decision']}" for c in T3["checks"]) + f"\n- RapidFuzz（加测）：{T4['rows']} 条 → {T4['fuzzy_groups']} 组，{T4['ms']} ms")
        for r in repos:
            md += ["", f"#### #{r['rank']:02d} {r['name']}", f"- 核心机制：{r['mech']}", f"- 可借用：{r['borrow']}", f"- 位置与调度：{r['where']}", f"- 证据：{r['ev']}", f"- 图：diagrams/repo-{r['rank']:02d}.svg", f"- 试跑：{BT}{r['cmd']}{BT}"]
        md.append("\n最值得移植：Scrapy ROBOTSTXT_OBEY + Protego 审计，加上每条记录的来源链接、抓取时间、最后核验时间。三分支总图：diagrams/branch-flows.svg。\n")
    else:
        md.append(render_blocks(s["blocks"], md=True)); md.append("")
    if s["id"] == "principles":
        md.append("## 05 网站与筛选器"); md.append(f"岗位信息表筛选器：{len(REAL)} 条真实岗位（{len(COMP)} 家官方招聘板，抓取于 {SNAP} 上海时间）+ 8 条示例数据。可按方向、地区、资深度、更新时间、来源可信度、关键词筛选；显示最后核验时间和状态（新 / 有效 / 待复核 / 下架）；同岗多地合并；导出 CSV 和每日简报草稿。视觉：报纸分类广告版（灰白新闻纸 + 黑色衬线标题 + 印刷青色 + 栏线）。部署：gh-pages 分支，无自定义 Actions。\n")
md.append("## 07 20 项风险\n\n| # | 风险 | 做法 | 检测信号 |\n|---|---|---|---|"); md += [f"| {i+1} | {a} | {b} | {c} |" for i, (a, b, c) in enumerate(RISKS)]
md.append("\n## 08 思维模型\n\n| # | 模型 | 落点 | 核对 |\n|---|---|---|---|"); md += [f"| {i+1} | {a} | {b} | {c} |" for i, (a, b, c) in enumerate(MODELS)]
md.append("\n补充："); md += [f"- {a}：{b}" for a, b in EXTRA]
md.append("\n## 09 五轮迭代"); md += [f"- R{x['r']} {x['title']}：{x['change']}（检查：{x['check']} → {x['result']}）" for x in ROUNDS]
md.append("\n## 10 价值、有效性与数据验证\n"); md.append(render_blocks(VERIFY, md=True))
(ROOT/"report.md").write_text("\n".join(md), encoding="utf-8")
print("built", len(repos), len(REAL), SNAP, dict(COMP), CN_REAL, (ROOT/"index.html").stat().st_size, (ROOT/"report.md").stat().st_size)
