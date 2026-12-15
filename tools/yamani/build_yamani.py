import sys,re,json;sys.path.insert(0,'tools/yamani')
from extract import *
from qmatch2 import AY
d=json.load(open('tools/yamani/work/simple.json'))['data']['surahs']
SNAME={}
for s in d:
    n=norm(s['name']).replace('سوره ','').strip(); SNAME[n]=s['number']; SNAME[n.replace('ال','',1)]=s['number']
AYI={(su,a):i for i,(su,a) in enumerate(AY)}
def fnrefs(t):
    refs=set()
    for m in re.finditer(r'([\u0600-\u06FF]{2,20}(?: [\u0600-\u06FF]{2,10})?)\s*[:：]\s*(\d{1,3})',t):
        nm=norm(m.group(1)).replace('سوره ','').strip()
        for cand in (nm,nm.split()[-1] if nm.split() else nm):
            if cand in SNAME:
                refs.add((SNAME[cand],int(m.group(2))));break
    return refs
PAIRS=[(96,28,'الجواب المنير ج۱'),(97,30,'الجواب المنير ج۲'),(93,31,'الجواب المنير ج۳'),(99,33,'الجواب المنير ج۴'),(101,38,'الجواب المنير ج۵'),(102,32,'الجواب المنير ج۶'),(100,34,'الجواب المنير ج۷'),
       (103,25,'المتشابهات ج۱'),(104,26,'المتشابهات ج۲'),(105,27,'المتشابهات ج۳'),(107,29,'المتشابهات ج۴')]
FORM=[(AYI[(1,1)],AYI[(1,2)]),(AYI[(20,47)],AYI[(20,47)]),(AYI[(2,156)],AYI[(2,156)]),(AYI[(33,56)],AYI[(33,56)]),(AYI[(37,180)],AYI[(37,182)]),(AYI[(10,10)],AYI[(10,10)])]
def formula(h):
    x,y,k=h
    return any(a<=x and y<=b for a,b in FORM) and k<12
rows=[];review=[]
for a,f,name in PAIRS:
    UA=dedupe(units(a));UF=dedupe(units(f))
    for n,u in sorted(UA.items()):
        Q,A=split_qa(body(u['text']))
        hits=[h for h in scan(Q) if not formula(h)]
        refs=fnrefs(u['text'])
        rng=[]
        for x,y,k in hits:
            rng.append((x,y))
        # disambiguate near-identical ayahs with footnote refs
        if len(rng)>1:
            keep=[r for r in rng if any(AYI.get(rf)==r[0] or (r[0]<=AYI.get(rf,-9)<=r[1]) for rf in refs)]
            if keep and len(keep)<len(rng): review.append({'book':a,'n':n,'note':'disambiguated','from':[lab(r) for r in rng],'to':[lab(r) for r in keep]}); rng=keep
        rng=sorted(set(rng))
        fu=UF.get(n)
        if not rng:
            if [r for _,_,r in quotes(A) if r]: review.append({'book':a,'n':n,'note':'ayah_only_in_answer','ayahs':sorted({lab(r[0]) for _,_,r in quotes(A) if r})[:10],'q':Q[:200]})
            continue
        rows.append({'book_ar':a,'book_fa':f,'book':name,'n':n,'ayahs':[lab(r) for r in rng],'ayah_ids':sorted({i+1 for x,y in rng for i in range(x,y+1)}),
                     'page_ar':u['page'],'page_fa':fu['page'] if fu else None,'text_ar':clean(u['text']),'text_fa':clean(fu['text']) if fu else None})
json.dump(rows,open('tools/data/yamani_units.json','w'),ensure_ascii=False,indent=0)
json.dump(review,open('docs/yamani_review.json','w'),ensure_ascii=False,indent=1)
print('units',len(rows),'with fa',sum(1 for r in rows if r['text_fa']),'ayahs covered',len({i for r in rows for i in r['ayah_ids']}),'review',len(review))
