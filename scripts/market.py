import math, json, urllib.request, urllib.parse, datetime, pathlib, concurrent.futures
P=pathlib.Path('market.json')
old=json.loads(P.read_text()) if P.exists() else {'quotes':{}}
symbols={'KOSPI':'^KS11','KOSDAQ':'^KQ11','KOSPI 200':'^KS200','S&P 500':'^GSPC','NASDAQ':'^IXIC','다우존스':'^DJI','닛케이 225':'^N225','항셍':'^HSI','상해종합':'000001.SS','USD/KRW':'KRW=X','JPY/KRW':'JPYKRW=X','EUR/KRW':'EURKRW=X','CNY/KRW':'CNYKRW=X','미국 국채 10년':'^TNX','WTI':'CL=F','금':'GC=F'}
symbols.update({'VIX':'^VIX','삼성전자':'005930.KS','SK하이닉스':'000660.KS','현대차':'005380.KS','NAVER':'035420.KS','카카오':'035720.KS','애플':'AAPL','엔비디아':'NVDA','마이크로소프트':'MSFT','테슬라':'TSLA'})
def fetch(pair):
 name,symbol=pair
 try:
  url='https://query1.finance.yahoo.com/v8/finance/chart/'+urllib.parse.quote(symbol,safe='')+'?range=1y&interval=1d'
  req=urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0'})
  with urllib.request.urlopen(req,timeout=20) as r: x=json.load(r)['chart']['result'][0]
  tz=datetime.timezone(datetime.timedelta(seconds=x['meta'].get('gmtoffset',0)))
  points=[[datetime.datetime.fromtimestamp(t,tz).date().isoformat(),v] for t,v in zip(x['timestamp'],x['indicators']['quote'][0]['close']) if isinstance(v,(int,float)) and math.isfinite(v)]
  if len(points)<2: raise ValueError('not enough data')
  a,b=points[-2][1],points[-1][1]
  return name,{'points':points,'value':b,'change':(b/a-1)*100 if a else None,'date':points[-1][0],'retrieved':datetime.datetime.now(datetime.timezone.utc).isoformat()}
 except Exception as e: print(name,str(e)); return name,None
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool: results=dict(pool.map(fetch,symbols.items()))
for n,q in results.items():
 if q: old['quotes'][n]=q
old['attempted']=datetime.datetime.now(datetime.timezone.utc).isoformat(); old['failed']=[n for n,q in results.items() if not q]
tmp=P.with_suffix('.tmp')
tmp.write_text(json.dumps(old,ensure_ascii=False,allow_nan=False),encoding='utf-8')
tmp.replace(P)
print(f'Collected {sum(q is not None for q in results.values())}/{len(symbols)} symbols')
if not any(results.values()): print('All providers failed; previous quotes retained')
