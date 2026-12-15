import json,re,collections
from qmatch import norm
def skel(w): return re.sub(r'[اويء]','',w) or w
d=json.load(open('tools/yamani/work/simple.json'))['data']['surahs']
AY=[];TOK=[];TAY=[]
for s in d:
    for a in s['ayahs']:
        ai=len(AY);AY.append((s['number'],a['numberInSurah']))
        for w in norm(a['text']).split(): TOK.append(skel(w));TAY.append(ai)
IDX=collections.defaultdict(list)
for i,t in enumerate(TOK): IDX[t].append(i)
def find(q,minw=3):
    ws=[skel(w) for w in norm(q).split()]
    if len(ws)<minw: return []
    if len(ws)>4 and ws[:4]==['بسم','لله','لرحمن','لرحم'] : pass
    # anchor on 2nd token
    res=set()
    for i in IDX.get(ws[1],[]):
        s=i-1
        if s<0 or s+len(ws)>len(TOK): continue
        f=TOK[s]
        if not (f==ws[0] or f.endswith(ws[0]) or ws[0].endswith(f)): continue
        if TOK[s+1:s+len(ws)-1]!=ws[1:-1]: continue
        l=TOK[s+len(ws)-1]
        if not (l==ws[-1] or l.startswith(ws[-1])): continue
        res.add((TAY[s],TAY[s+len(ws)-1]))
    return sorted(res)
def lab(r): a,b=r; return f"{AY[a][0]}:{AY[a][1]}"+(f"-{AY[b][1]}" if b!=a else '')
