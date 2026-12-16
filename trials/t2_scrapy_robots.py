import json, time, os, scrapy, logging
from scrapy.crawler import CrawlerProcess
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
got={}; T0=time.time()
class GH(scrapy.Spider):
    name='gh'
    custom_settings={'ROBOTSTXT_OBEY':True,'ROBOTSTXT_PARSER':'scrapy.robotstxt.ProtegoRobotParser','DOWNLOAD_DELAY':1.0,'CONCURRENT_REQUESTS_PER_DOMAIN':1,'USER_AGENT':'sidebiz-10-research (manual, low-frequency)','LOG_LEVEL':'WARNING','TELNETCONSOLE_ENABLED':False,'HTTPCACHE_ENABLED':False}
    async def start(self):  # Scrapy 2.13+ 用 start() 取代 start_requests()
        for b in ['epicgames','motional']:
            yield scrapy.Request(f'https://boards-api.greenhouse.io/v1/boards/{b}/jobs', cb_kwargs={'b':b})
        yield scrapy.Request('https://boards-api.greenhouse.io/embed/job_board?for=epicgames', cb_kwargs={'b':'embed(应被 robots 拒绝)'})
    def parse(self, resp, b):
        got[b]={'status':resp.status,'jobs':len(json.loads(resp.text).get('jobs',[])) if 'json' in resp.headers.get('Content-Type',b'').decode() else None}
proc=CrawlerProcess(); crawler=proc.create_crawler(GH); proc.crawl(crawler); proc.start()
st=crawler.stats.get_stats()
out={'scrapy':scrapy.__version__,'fetched':got,'robots_forbidden':st.get('robotstxt/forbidden',0),'robots_requests':st.get('robotstxt/request_count',0),'responses':st.get('downloader/response_count',0),'seconds':round(time.time()-T0,2)}
json.dump(out,open(ROOT+'/trials/t2_out.json','w',encoding='utf-8'),ensure_ascii=False,indent=1); print(json.dumps(out,ensure_ascii=False))