# -*- coding: utf-8 -*-
"""把 Greenhouse 公开招聘板 API 的原始快照整理成岗位表。只保留岗位元数据，不保存职位描述正文和任何个人信息。"""
import json, glob, re, datetime, hashlib, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SH = datetime.timezone(datetime.timedelta(hours=8))
COMPANY = {"motional":"Motional","faradayfuture":"Faraday Future","riotgames":"Riot Games","epicgames":"Epic Games","roblox":"Roblox","waymo":"Waymo","nuro":"Nuro","scopely":"Scopely","sonyinteractiveentertainmentglobal":"Sony Interactive Entertainment","bungie":"Bungie"}
INDUSTRY = {"waymo":"自动驾驶/出行","nuro":"自动驾驶/出行","motional":"自动驾驶/出行","faradayfuture":"汽车/座舱"}
HMI = re.compile(r"\b(HMI|Human[- ]Machine Interface|In[- ]Vehicle|Cockpit)\b", re.I)
EXCL = re.compile(r"\b(Engineer|Engineering|Programmer|Developer|Scientist|Recruiter|Analyst|Counsel|Operator|Logistics|Operations)\b", re.I)
DESIGNISH = re.compile(r"\b(Design|Designer|UX|UI|Artist|Animator|Research(er)?|Interaction|Motion)\b", re.I)
RULES = [
 ("HMI/座舱 UX", re.compile(r"\b(HMI|Human[- ]Machine|In[- ]Vehicle|Cockpit|Rider|Automotive|Vehicle|Car)\b", re.I)),
 ("动效", re.compile(r"\b(Motion Design|Motion Designer|Motion Graphics|Animator|UI Animat\w*)\b", re.I)),
 ("3D/技术美术", re.compile(r"\b(3D|Technical Artist|Tech Artist|Real[- ]?time Artist)\b", re.I)),
 ("游戏交互/UI", re.compile(r"\b(UI|UX|User Interface|User Experience|Interaction|Interface)\b", re.I)),
 ("产品/体验设计", re.compile(r"\b(Product Designer|Experience Designer|Visual Designer|Design Lead|Content Designer|UX Researcher|User Researcher)\b", re.I)),
]
def seniority(t):
    for k, rx in [("实习", r"\bIntern|Internship|Co-?op\b"), ("总监/负责人", r"\bDirector|Head of|VP\b"), ("专家/主管", r"\bPrincipal|Staff|Lead|Manager\b"), ("资深", r"\bSenior|Sr\.?\b"), ("初级", r"\bJunior|Jr\.?|Associate|Entry\b")]:
        if re.search(rx, t, re.I): return k
    return "中级"
def norm_title(t):
    t = re.sub(r"\s+[-–|(].*$", "", t)  # 去掉项目名、地点等后缀
    t = re.sub(r"\bSr\.?\b", "Senior", t, flags=re.I)
    return re.sub(r"[^a-z0-9 ]", "", t.lower()).strip()
rows = []
for f in sorted(glob.glob(os.path.join(ROOT, "samples", "raw", "greenhouse-*.json"))):
    snap = json.load(open(f, encoding="utf-8"))
    board = os.path.basename(f)[11:-5]
    fetched = datetime.datetime.fromisoformat(snap["fetched_at"].replace("Z", "+00:00")).astimezone(SH)
    for j in snap["data"]["jobs"]:
        t = j["title"]
        if not HMI.search(t) and (EXCL.search(t) or not DESIGNISH.search(t)): continue
        cat = next((c for c, rx in RULES if rx.search(t)), None)
        if not cat: continue
        if board in INDUSTRY and cat == "游戏交互/UI": cat = "HMI/座舱 UX" if re.search(r"Rider|Vehicle|HMI", t, re.I) else "产品/体验设计"
        upd = datetime.datetime.fromisoformat(j["updated_at"]).astimezone(SH)
        pub = datetime.datetime.fromisoformat(j["first_published"]).astimezone(SH) if j.get("first_published") else None
        loc = (j.get("location") or {}).get("name", "") or ""
        loc = re.sub(r"\bBLANK,?", "", loc).strip(", ") or "未注明"
        rows.append(dict(
            id="gh-" + str(j["id"]), company=COMPANY.get(board, board), industry=INDUSTRY.get(board, "游戏"), title=t, category=cat,
            seniority=seniority(t), location=loc, first_published=pub.strftime("%Y-%m-%d") if pub else "", updated=upd.strftime("%Y-%m-%d"),
            url=j["absolute_url"], source="Greenhouse 公开招聘板 API（企业官方发布）", source_api=snap["source"], credibility="A 官方",
            fetched_at=fetched.strftime("%Y-%m-%d %H:%M"), last_verified=fetched.strftime("%Y-%m-%d %H:%M"), sample=False,
            dedup_key=hashlib.sha1((COMPANY.get(board, board) + "|" + norm_title(t)).encode()).hexdigest()[:10]))
# 明确标注的示例数据：用于演示国内城市与内推字段的结构，不对应任何真实公司或岗位
EX = [("示例车企A","HMI/座舱 UX","资深","上海"),("示例车企A","动效","中级","上海"),("示例车企B","3D/技术美术","专家/主管","广州"),("示例车企B","HMI/座舱 UX","实习","深圳"),
      ("示例游戏公司C","游戏交互/UI","资深","杭州"),("示例游戏公司C","游戏交互/UI","初级","成都"),("示例游戏公司D","动效","中级","上海"),("示例互联网公司E","产品/体验设计","资深","北京")]
for i, (co, cat, sen, city) in enumerate(EX, 1):
    days = [1, 3, 9, 20, 2, 40, 5, 12][i-1]
    d = (datetime.datetime(2026, 12, 17, tzinfo=SH) - datetime.timedelta(days=days)).strftime("%Y-%m-%d")
    rows.append(dict(id=f"ex-{i:02d}", company=co, industry="汽车/座舱" if "车企" in co else ("游戏" if "游戏" in co else "互联网"), title=f"【示例】{cat}设计师", category=cat,
        seniority=sen, location=city, first_published=d, updated=d, url="", source="示例数据（非真实岗位）", source_api="", credibility="示例",
        fetched_at="—", last_verified="—", sample=True, dedup_key=f"ex{i:02d}", referral="内推人：已脱敏（示例 · 李**）" if i % 3 == 1 else ""))
json.dump(rows, open(os.path.join(ROOT, "samples", "jobs.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
from collections import Counter
real = [r for r in rows if not r["sample"]]
print("rows", len(rows), "real", len(real), "unique_keys", len({r["dedup_key"] for r in real}))
print(Counter(r["category"] for r in real)); print(Counter(r["company"] for r in real)); print(Counter(r["seniority"] for r in real))
for r in real[:60]: print(" ", r["company"][:10], "|", r["category"], "|", r["title"][:60], "|", r["location"][:30], "|", r["updated"])
