import json, subprocess, time, urllib.request, urllib.parse, os, sqlite_utils, re
T0=time.time(); ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
rows=json.load(open(ROOT+'/samples/jobs.json',encoding='utf-8'))
db_path=ROOT+'/trials/jobs.db'
if os.path.exists(db_path): os.remove(db_path)
db=sqlite_utils.Database(db_path)
db['jobs'].insert_all([{k:v for k,v in r.items()} for r in rows], pk='id', alter=True)
db['jobs'].create_index(['category']); db['jobs'].create_index(['updated'])
db.create_view('jobs_status', "select id, company, title, category, seniority, location, updated, last_verified, sample, case when julianday('2026-12-17') - julianday(updated) > 60 then '下架' when julianday('2026-12-17') - julianday(updated) > 30 then '待复核' when julianday('2026-12-17') - julianday(updated) <= 7 then '新' else '有效' end as status from jobs", replace=True)
p=subprocess.Popen([ROOT+'/trials/venv/bin/datasette','serve',db_path,'-p','8811','--setting','default_page_size','100'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
def get(path):
    for _ in range(40):
        try: return json.load(urllib.request.urlopen('http://127.0.0.1:8811'+path, timeout=5))
        except Exception: time.sleep(0.25)
    raise SystemExit('datasette not up')
out={'datasette':subprocess.run([ROOT+'/trials/venv/bin/datasette','--version'],capture_output=True,text=True).stdout.strip()}
t=time.time(); j=get('/jobs/jobs.json?_facet=category&_facet=seniority&sample=0&_shape=objects'); out['facet_ms']=round((time.time()-t)*1000)
out['real_rows']=j.get('filtered_table_rows_count'); out['facets']={f:{v['value']:v['count'] for v in j['facet_results']['results'][f]['results']} for f in ['category','seniority']} if isinstance(j['facet_results'],dict) and 'results' in j['facet_results'] else {f:{v['value']:v['count'] for v in j['facet_results'][f]['results']} for f in ['category','seniority']}
q=urllib.parse.quote('游戏交互/UI')
j2=get('/jobs/jobs.json?category='+q+'&sample=0&_shape=objects'); out['ui_rows']=len(j2['rows'])
j3=get('/jobs/jobs_status.json?_facet=status&_shape=objects'); 
fr=j3['facet_results']; fr=fr.get('results',fr); out['status_facet']={v['value']:v['count'] for v in fr['status']['results']}
j4=get('/jobs.json'); out['tables']=[t['name'] for t in j4['tables']]
cols=[c.name for c in db['jobs'].columns]; out['columns']=cols
pii=re.compile(r'1[3-9]\d{9}|[\w.+-]+@[\w-]+\.[\w.]+|微信|wechat|vx[:：]',re.I)
out['pii_hits']=sum(1 for r in rows for k in ('title','location','referral','company') if pii.search(str(r.get(k,''))))
p.terminate(); out['total_s']=round(time.time()-T0,2)
json.dump(out,open(ROOT+'/trials/t1_out.json','w',encoding='utf-8'),ensure_ascii=False,indent=1); print(json.dumps(out,ensure_ascii=False))