import json,sqlite3,sys
sys.path.insert(0,'/workspace/work/tafsir/tools'); import build_db as B
def mapping(dbpath,jpath):
    db=sqlite3.connect(dbpath)
    tsid=db.execute("select id from tafsir_source where code='ar.burhan'").fetchone()[0]
    by_block={}
    for nid,s,bi,g,l in db.execute("""SELECT n.id,b.surah_id,b.block_index,n.num_global,n.num_local FROM narration n JOIN tafsir_block b ON b.id=n.block_id WHERE b.source_id=? AND n.kind='narration' AND n.marker IS NOT NULL ORDER BY n.id""",(tsid,)):
        by_block.setdefault((s,bi),[]).append((nid,g,l))
    out=[]
    for idx,r in enumerate(json.load(open(jpath))['rows']):
        cands=by_block.get((r["surah"],r["block_index"]),[])
        hit=[c for c in cands if r["num_global"] is not None and c[1]==r["num_global"]]
        nid=hit[0][0] if len(hit)==1 else None
        if nid is None and r["num_global"] is None:
            if cands and all(c[1] is None and c[2] is None for c in cands):
                k=r["num_local"]; nid=cands[k-1][0] if 1<=k<=len(cands) else None
            else:
                loc=[c for c in cands if c[2]==r["num_local"] and c[1] is None]; nid=loc[0][0] if len(loc)==1 else None
        out.append((idx,nid,r))
    return db,out
