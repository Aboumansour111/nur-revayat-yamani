import os,sys
os.environ['QURAN_DB']='/workspace/work/r3/base.db'
sys.path.insert(0,'/workspace/work/tafsir-rivai-android/docs/review/owner_delegated')
import review as R
sys.path.insert(0,'/workspace/work/tafsir-rivai-android/tools'); import build_db as B
db=R.db
def check(nid,fa):
    i=R.pos[nid]; ar=R.order[i][2]
    nbs=[(R.order[j][0],R.order[j][2],R.order[j][3]) for j in R.nb_indices(i)]
    sid,fr,to_=db.execute("SELECT b.surah_id,b.ayah_from,b.ayah_to FROM narration n JOIN tafsir_block b ON b.id=n.block_id WHERE n.id=?",(nid,)).fetchone()
    ok,rs,f=R.check(fa,ar,R.order[i][3],nbs,[(sid,k) for k in range(fr,to_+1)])
    # build_db's own content check (same as load_translations)
    ft=B._content_tokens(fa); me=B._overlap(ft,B._content_tokens(ar))
    others=[B._overlap(ft,B._content_tokens(R.order[j][2])) for j in range(max(0,i-3),min(len(R.order),i+4)) if j!=i and R.order[j][1]==R.order[i][1]]
    cok= me>0 and me>=max(others,default=0)
    return ok,rs,f,cok,sid,B._sha16(ar),B._sha16(fa)
