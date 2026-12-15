import sys,json,sqlite3,re,collections,pickle
sys.path.insert(0,'/workspace/work/tafsir-rivai-android/tools')
import extract_burhan_fa as E, build_db as B
H='/workspace/work/tafsir_in/html'
TARGET=set(range(1,115))-{4,12,18,28,33}
db=sqlite3.connect('/workspace/work/b6/cur.db')
tsid=db.execute("select id from translation_source where code='fa.burhan'").fetchone()[0]
def nz(s): return re.sub(r'\s+',' ',B.normalize_search(re.sub(r'[\u00ad\u200c]','',s))).strip()
fa_items={}
for v in range(2,10):
    lines=E.html_to_lines(f'{H}/V{v}.html')
    runs=E.persian_runs(lines,B.NAMES_FA,[],v2=True)
    for s in TARGET & set(runs):
        fa_items.setdefault(s,[])
        for ri,run in enumerate(runs[s]):
            for it in run: fa_items[s].append((v,ri,it['n'],E.clean_fa(it['text'])))
out={}
for s in sorted(TARGET):
    ar=db.execute("""select n.id,b.block_index,n.num_global,n.num_local,n.text,t.text from narration n join tafsir_block b on b.id=n.block_id
      left join narration_translation t on t.narration_id=n.id and t.source_id=? where b.source_id=1 and b.surah_id=? and n.kind='narration' order by b.block_index,n.seq""",(tsid,s)).fetchall()
    fa=fa_items[s]
    fan=[nz(x[3]) for x in fa]
    # position of each paired arabic in persian list
    pos={}
    for a in ar:
        if a[5]:
            t=nz(a[5]); hits=[j for j,f in enumerate(fan) if f and (f==t or (len(t)>40 and t in f) or (len(f)>40 and f in t))]
            if hits: pos[a[0]]=hits
    used=set(j for h in pos.values() for j in h)
    gaps=[]; i=0
    while i<len(ar):
        if ar[i][5]: i+=1; continue
        j=i
        while j<len(ar) and not ar[j][5]: j+=1
        lo=max(pos.get(ar[i-1][0],[-1])) if i>0 else -1
        hi=min(pos.get(ar[j][0],[len(fa)])) if j<len(ar) else len(fa)
        if i>0 and ar[i-1][0] not in pos: lo=None
        if j<len(ar) and ar[j][0] not in pos: hi=None
        cand=[k for k in range(lo+1,hi) if k not in used] if lo is not None and hi is not None else None
        gaps.append((ar[i:j],cand)); i=j
    out[s]=(ar,fa,gaps)
    tot=sum(len(g[0]) for g in gaps); eq=sum(len(g[0]) for g in gaps if g[1] is not None and len(g[1])==len(g[0]))
    print(s,'arabic',len(ar),'rowless',tot,'gaps',len(gaps),'equal-count gaps cover',eq, 'unanchored',sum(len(g[0]) for g in gaps if g[1] is None))
pickle.dump(out,open('/workspace/work/b6/dump.pkl','wb'))
