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
want={13610:[2],13886:[7],14075:[13],14385:[15],14451:[22],14454:[26],14463:[8],14473:[19],14484:[22],14489:[37],14514:[11],14565:[10],14567:[14],14299:[31,32]}
res={}
for s,ss in secs.items():
    for fr,to,paras in ss:
        for b in blocks:
            if b[0] in want and b[1]==s and fr<=b[2] and b[3]<=to and b[0] not in res:
                i=[k for k,x in enumerate(blocks) if x[0]==b[0]][0]
                nbs=[(blocks[j][0],blocks[j][4],blocks[j][5]) for j in range(max(0,i-3),min(len(blocks),i+4)) if j!=i and blocks[j][1]==s]
                t='\n'.join(paras[k] for k in want[b[0]])
                ok,rs,f=R.check(t,b[4],b[5],nbs,[(s,x) for x in range(b[2],b[3]+1)])
                res[b[0]]=dict(s=s,ar=b[4],fa=t,ok=ok,rs=rs,unused=all(paras[k] not in used for k in want[b[0]]),nxt=paras[want[b[0]][-1]+1] if want[b[0]][-1]+1<len(paras) else '')
                print(b[0],ok,rs,res[b[0]]['unused'],'| FA:',t[:60],'| NEXT:',res[b[0]]['nxt'][:50])
pickle.dump(res,open('chk5.pkl','wb'))
