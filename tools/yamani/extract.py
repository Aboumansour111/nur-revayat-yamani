import sys,re,json;sys.path.insert(0,'tools/yamani')
from units import *; from qmatch2 import find,lab,AY,norm
QQ=re.compile(r'﴿([^﴾]{3,3000})﴾|\{([^}]{3,3000})\}')
FN=re.compile(r'^\s*(\d+)\s*[-–]\s*(?:سورة\s*)?([\u0600-\u06FF ]{2,25}?)\s*[:：]\s*([\d\- ،,و]+)',re.M)
def quotes(t):
    out=[]
    for m in QQ.finditer(t):
        q=m.group(1) or m.group(2)
        if len(norm(q).split())<3: continue
        r=find(q)
        if not r:  # window fallback
            ws=norm(q).split();hits=set()
            for i in range(0,max(1,len(ws)-5),3):
                rr=find(' '.join(ws[i:i+6]))
                if len(rr)==1: hits.add(rr[0])
            r=sorted(hits)
        out.append((m.start(),q,r))
    return out
def dedupe(us):
    best={}
    for u in us:
        if u['n'] not in best or len(u['text'])>len(best[u['n']]['text']): best[u['n']]=u
    return best
from qmatch2 import TOK,TAY,IDX,skel
STOP={('بسم','لله','لرحمن','لرحم')}
def scan(t,minrun=5):
    """free-text scan: maximal runs of >=minrun tokens matching consecutive Quran tokens"""
    ws=[skel(w) for w in norm(t).split()];found=[];i=0
    while i<len(ws):
        best=(0,None)
        for s in IDX.get(ws[i],[])[:4000]:
            k=0
            while i+k<len(ws) and s+k<len(TOK) and TOK[s+k]==ws[i+k]: k+=1
            if k>best[0]: best=(k,s)
        if best[0]>=minrun and tuple(ws[i:i+4]) not in STOP:
            k,s=best;found.append((TAY[s],TAY[s+k-1],k));i+=k
        else: i+=1
    return found
