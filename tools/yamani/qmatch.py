import json,re
DIAC=re.compile(r'[\u0610-\u061A\u064B-\u065F\u0670\u06D6-\u06ED\u0640]')
def norm(s):
    s=DIAC.sub('',s)
    s=s.translate(str.maketrans({'ی':'ي','ى':'ي','ئ':'ي','ک':'ك','ۀ':'ه','ة':'ه','أ':'ا','إ':'ا','آ':'ا','ٱ':'ا','ؤ':'و','ء':'','\u200c':' '}))
    s=re.sub(r'[^\u0621-\u064A ]',' ',s)
    return re.sub(r'\s+',' ',s).strip()
d=json.load(open('tools/yamani/work/simple.json'))['data']['surahs']
AY=[]  # (sura,ayah,normtext)
for s in d:
    for a in s['ayahs']:
        t=a['text']
        if s['number']!=1 and a['numberInSurah']==1 and t.startswith('بِسْمِ'): pass
        AY.append((s['number'],a['numberInSurah'],norm(t)))
# continuous corpus with offsets
CORP=''; OFF=[]
for i,(su,ay,t) in enumerate(AY):
    OFF.append(len(CORP)); CORP+=t+' '
import bisect
def find(q,minw=3):
    """return list of (start_idx,end_idx) ayah ranges where normalized quote occurs"""
    q=norm(q)
    q=re.sub(r'^(بسم الله الرحمن الرحيم )','',q) if len(q.split())>4 else q
    if len(q.split())<minw: return [],q
    res=[];st=0
    while True:
        i=CORP.find(q,st)
        if i<0: break
        # word boundary
        if (i==0 or CORP[i-1]==' ') and (i+len(q)>=len(CORP) or CORP[i+len(q)] in ' '):
            a=bisect.bisect_right(OFF,i)-1; b=bisect.bisect_right(OFF,i+len(q)-1)-1
            res.append((a,b))
        st=i+1
    return res,q
