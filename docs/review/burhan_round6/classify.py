import pickle,sys,re,json,glob,csv,hashlib
sys.path.insert(0,'/workspace/work/tafsir-rivai-android/tools'); sys.path.insert(0,'/workspace/work/tafsir-rivai-android/docs/review/unaligned_round2')
import build_db as B
from map import mapping
R='/workspace/work/tafsir-rivai-android'
db,mp=mapping('/workspace/work/b6/cur.db',R+'/tools/data/burhan_fa.json')
json_by_nid={}
for idx,nid,r in mp:
    if nid: json_by_nid.setdefault(nid,[]).append(r['text'])
bl=set(l.split('\t')[1] for l in open(R+'/tools/data/review_blacklist.tsv').read().splitlines()[1:] if '\t' in l and not l.startswith('#'))
# ids mentioned in review docs with reject-ish decisions
mention={}
for f in glob.glob(R+'/docs/review/**/*.tsv',recursive=True)+glob.glob(R+'/docs/review/*.tsv'):
    for line in open(f,encoding='utf-8',errors='ignore'):
        for m in set(re.findall(r'\b(\d{4,5})\b',line)):
            mention.setdefault(int(m),set()).add(f.split('docs/review/')[1])
out=pickle.load(open('dump.pkl','rb'))
def nz(s): return re.sub(r'\s+',' ',B.normalize_search(re.sub(r'[\u00ad\u200c]','',s))).strip()
cands=[]
for s,(ar,fa,gaps) in out.items():
    for a,c in gaps:
        if c is None or len(c)!=len(a): continue
        for x,k in zip(a,c):
            js=json_by_nid.get(x[0],[]); same=any(nz(t)==nz(fa[k][3]) for t in js)
            cands.append(dict(s=s,nid=x[0],ng=x[2],nl=x[3],ar=x[4],fa=fa[k][3],faloc=fa[k][:3],injson=bool(js),samejson=same,bl=str(x[0]) in bl,ment=sorted(mention.get(x[0],[]))))
pickle.dump(cands,open('cands.pkl','wb'))
import collections
print(len(cands),collections.Counter((c['injson'],c['samejson'],c['bl'],bool(c['ment'])) for c in cands))
print(collections.Counter(m for c in cands for m in c['ment']).most_common(15))
