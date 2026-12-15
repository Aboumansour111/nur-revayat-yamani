import re,sys,json,html,urllib.request,os
def get(u):
    r=urllib.request.Request(u,headers={"User-Agent":"Mozilla/5.0"})
    return urllib.request.urlopen(r,timeout=60).read().decode('utf-8','ignore')
def parse(bid):
    h=get(f"https://books.ahmadalhassan.com/readbookshow/{bid}")
    title=html.unescape(re.search(r'<title>(.*?)</title>',h,re.S).group(1)).strip()
    meta={}
    for k in ['عنوان کتاب به زبان اصلی','زبان','مترجمین','تعداد صفحات','شناسه کتاب']:
        m=re.search(re.escape(k)+r':\s*(?:</[^>]+>\s*)*(?:<[^>]+>\s*)*([^<]+)',h)
        meta[k]=m.group(1).strip() if m else ''
    pages=[]
    for m in re.finditer(r'<div class="page[^"]*" id="page-(\d+)">\s*<div class="page-header">\s*<h5>(.*?)</h5>\s*<p>.*?(\d+)</p>\s*</div>(.*?)</div>\s*(?=<div class="page|</div>)',h,re.S):
        pages.append({"chapter":html.unescape(m.group(2).replace('عنوان سر فصل:','').strip()),"page":int(m.group(3)),"text":html.unescape(re.sub(r'<[^>]+>','',m.group(4))).strip()})
    return {"id":bid,"title":title,"meta":meta,"pages":pages}
for bid in sys.argv[1:]:
    d=parse(bid); json.dump(d,open(f"tools/yamani/work/src/{bid}.json","w"),ensure_ascii=False)
    print(bid,d['meta'].get('زبان'),len(d['pages']),d['meta'].get('تعداد صفحات'),d['title'][:80])
