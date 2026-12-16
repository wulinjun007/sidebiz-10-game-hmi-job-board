import json, time, os, urllib.request
from protego import Protego
import protego
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UA='sidebiz-10-research'
CASES=[('https://boards-api.greenhouse.io','/v1/boards/riotgames/jobs'),('https://boards-api.greenhouse.io','/embed/job_board?for=riotgames'),('https://api.lever.co','/v0/postings/spotify?mode=json'),('https://app.mokahr.com','/social-recruitment/shopee/74378'),('https://app.mokahr.com','/social-recruitment/example/1'),('https://careers.tencent.com','/tencentcareer/api/post/Query'),('https://hr.163.com','/job-list.html')]
out={'protego':getattr(protego,'__version__','0.7.0'),'checks':[]}; T0=time.time(); cache={}
for host,path in CASES:
    if host not in cache:
        req=urllib.request.Request(host+'/robots.txt',headers={'User-Agent':UA})
        try:
            r=urllib.request.urlopen(req,timeout=15); body=r.read(200000).decode('utf-8','replace'); ctype=r.headers.get('Content-Type','')
        except Exception as e: body=''; ctype='ERR '+str(e)[:40]
        cache[host]=(body,ctype)
        time.sleep(1)
    body,ctype=cache[host]
    is_html=body.lstrip().lower().startswith('<!doctype') or '<html' in body[:500].lower()
    rp=Protego.parse('' if is_html else body)
    out['checks'].append({'url':host+path,'robots_type':ctype.split(';')[0],'robots_is_html':is_html,'can_fetch':rp.can_fetch(host+path,UA),'crawl_delay':rp.crawl_delay(UA),
        'decision':('robots.txt 返回网页而不是规则：不视为许可，按站点条款人工确认' if is_html else ('允许' if rp.can_fetch(host+path,UA) else '禁止'))})
out['seconds']=round(time.time()-T0,2)
json.dump(out,open(ROOT+'/trials/t3_out.json','w',encoding='utf-8'),ensure_ascii=False,indent=1); print(json.dumps(out,ensure_ascii=False,indent=0))