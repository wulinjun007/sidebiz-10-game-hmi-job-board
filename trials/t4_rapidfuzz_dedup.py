import json, os, re, time
from rapidfuzz import fuzz, process, utils
import rapidfuzz
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
rows=[r for r in json.load(open(ROOT+'/samples/jobs.json',encoding='utf-8')) if not r['sample']]
T0=time.time()
def core(t):
    t=re.split(r'\s+[-–|_]\s*|_|\s\|\s', t)[0]
    t=re.sub(r'\((Contract|Contractor)\)','',t,flags=re.I); t=re.sub(r'\bSr\.?\b','Senior',t,flags=re.I)
    return utils.default_process(t)
def is_contract(t): return bool(re.search(r'\bContract(or)?\b',t,re.I))
# 第一版只按公司+核心职位名合并，会把合同工和正式岗并成一条；这里把用工类型加进键
naive=set()
for r in rows: naive.add((r['company'],core(r['title'])))
groups=[]
for r in rows:
    c=core(r['title']); placed=False
    for g in groups:
        if g['company']==r['company'] and g['contract']==is_contract(r['title']) and fuzz.token_sort_ratio(c,g['core'])>=90:
            g['ids'].append(r['id']); g['locations'].append(r['location']); g['titles'].add(r['title']); placed=True; break
    if not placed: groups.append({'company':r['company'],'contract':is_contract(r['title']),'core':c,'ids':[r['id']],'locations':[r['location']],'titles':{r['title']}})
exact=len({(r['company'],r['title']) for r in rows})
multi=[{'company':g['company'],'core':g['core'],'n':len(g['ids']),'titles':sorted(g['titles'])[:3]} for g in groups if len(g['ids'])>1]
out={'rapidfuzz':rapidfuzz.__version__,'rows':len(rows),'exact_title_unique':exact,'naive_groups_without_type':len(naive),'fuzzy_groups':len(groups),'merged_examples':multi[:8],'threshold':90,'ms':round((time.time()-T0)*1000,1)}
json.dump(out,open(ROOT+'/trials/t4_out.json','w',encoding='utf-8'),ensure_ascii=False,indent=1); print(json.dumps(out,ensure_ascii=False,indent=0))# 把分组结果写回岗位表，供页面「合并同岗多地」使用
allrows=json.load(open(ROOT+'/samples/jobs.json',encoding='utf-8'))
gid={i:f'g{n:02d}' for n,g in enumerate(groups,1) for i in g['ids']}
for r in allrows: r['group']=gid.get(r['id'], r['id'])
json.dump(allrows,open(ROOT+'/samples/jobs.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
