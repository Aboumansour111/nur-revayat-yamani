"""al-Qummi gap candidates: a translation section whose unused paragraphs form exactly one
maximal run, and exactly one rowless al-Qummi block whose ayah range lies inside the section."""
import os,sys,json,pickle,collections
ROOT='/workspace/work/tafsir'
sys.path.insert(0,ROOT+'/docs/review/owner_delegated'); sys.path.insert(0,ROOT+'/tools')
import review as R, extract_qummi_fa as Q, extract_burhan_fa as B, build_db
H='/workspace/work/tafsir_in/html'; db=R.db
rows=json.load(open(ROOT+'/tools/data/qummi_fa.json'))['rows']; used=set()
for r in rows: used|=set(r['text'].split('\n'))
for r in json.load(open(ROOT+'/tools/data/manual_pairs.json'))['rows']:
    if r['source']=='qummi': used|=set(r['text'].split('\n'))
tz=Q.tanzil_words('/workspace/work/tcache/quran-simple-clean.txt')
secs=collections.defaultdict(list)
for h in ["Q6008699.html","Q6008744.html","Q6008794.html","Q6008839.html","Q6008889.html"]:
    for s,ss in Q.sections(B.html_to_lines(os.path.join(H,h)),build_db.NAMES_FA,tz,[]).items():
        for sec in ss: secs[s].append((sec['verses'][0],sec['verses'][-1],[t for t,_ in Q._joined(sec['lines'])]))
tsid=db.execute("SELECT id FROM tafsir_source WHERE code='ar.qummi'").fetchone()[0]
blocks=db.execute("""SELECT n.id,b.surah_id,b.ayah_from,b.ayah_to,n.text,n.isnad_len FROM narration n JOIN tafsir_block b ON b.id=n.block_id
 WHERE b.source_id=? AND n.kind='narration' ORDER BY n.id""",(tsid,)).fetchall()
done={r[0] for r in db.execute("SELECT narration_id FROM narration_translation WHERE source_id=2")}
import re
AR=re.compile(r'[\u0621-\u064A]+')
def nz(s): return build_db.normalize_search(s)
def arw(s): return [w for w in AR.findall(nz(s)) if len(w)>=3]
out=[]
for s,ss in secs.items():
    for si,(fr,to,paras) in enumerate(ss):
        rl=[b for b in blocks if b[1]==s and b[0] not in done and fr<=b[2] and b[3]<=to]
        un=[k for k,p in enumerate(paras) if p not in used]
        for b in rl:
            q=' '.join(re.findall(r'\{([^}]*)\}',b[4]))
            qw=set(arw(q))
            if len(qw)<2: continue
            sc=[]
            for k in un:
                pw=arw(paras[k][:len(paras[k])])  # Arabic words in para
                lead=set(pw[:len(qw)+3])
                sc.append((len(qw&lead)/len(qw),k))
            good=[k for f,k in sc if f>=0.8]
            if len(good)==1:
                k=good[0]
                out.append((b[0],s,b[2],b[3],k,b[4],paras[k],(s,si)))
# drop paragraphs claimed by two blocks
from collections import Counter
c=Counter((o[7],o[4]) for o in out)
out=[o for o in out if c[(o[7],o[4])]==1]
print(len(out))
pickle.dump(out,open('q5.pkl','wb'))
with open('q5.txt','w') as f:
    for o in out: f.write(f"=== {o[0]} s{o[1]} {o[2]}-{o[3]} para{o[4]} AR{len(o[5])} FA{len(o[6])}\nAR: {o[5]}\nFA: {o[6]}\n\n")
