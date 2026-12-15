import os,sys,json,collections,pickle
os.environ['QURAN_DB']='/workspace/work/tafdb/x6.db'
sys.path.insert(0,'/workspace/work/tafsir/docs/review/owner_delegated'); import review as R
sys.path.insert(0,'tools'); import extract_burhan_fa as E, build_db
db=R.db
J=json.load(open('tools/data/burhan_fa.json'))['rows']
used={r['text'].strip() for r in J}
fa_items=collections.defaultdict(list)
for v in range(2,10):
    lines=E.html_to_lines(f'/workspace/work/tafhtml/V{v}.html')
    for s,runs in E.persian_runs(lines,build_db.NAMES_FA,[]).items():
        for ri,r in enumerate(runs):
            for it in r:
                if it['text'] not in used and len(it['text'])>40: fa_items[s].append((v,ri,it['n'],it['text']))
tr={r[0] for r in db.execute('select narration_id from narration_translation')}
ar=collections.defaultdict(list)
for nid,s,txt,il in db.execute("select n.id,b.surah_id,n.text,n.isnad_len from narration n join tafsir_block b on b.id=n.block_id where b.source_id=1 and n.kind='narration' and n.marker is not null order by n.id"):
    if nid not in tr: ar[s].append((nid,txt,il))
print(sum(len(v) for v in fa_items.values()), sum(len(v) for v in ar.values()))
pairs=[]
for s in ar:
    F=fa_items.get(s,[])
    if not F: continue
    pf=collections.defaultdict(list)
    for nid,txt,il in ar[s]:
        i=R.pos[nid]
        nbs=[(R.order[k][0],R.order[k][2],R.order[k][3]) for k in R.nb_indices(i)]
        fr,to_=db.execute("select b.ayah_from,b.ayah_to from narration n join tafsir_block b on b.id=n.block_id where n.id=?",(nid,)).fetchone()
        at=R.toks(txt)
        for fi,(v,ri,n,t) in enumerate(F):
            if len(R.toks(t)&at)<3: continue
            ok,rs,f=R.check(t,txt,il,nbs,[(s,k) for k in range(fr,to_+1)])
            if ok: pf[fi].append(nid); pairs.append((s,nid,fi,t,txt))
    print(s,len(ar[s]),len(F),len(pf),flush=True) if pf else None
pickle.dump(pairs,open('/tmp/glob.pkl','wb'))
