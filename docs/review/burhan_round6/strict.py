import os,sys,pickle,collections
os.environ['QURAN_DB']='/workspace/work/b6/cur.db'
R='/workspace/work/tafsir-rivai-android'
sys.path.insert(0,R+'/tools'); sys.path.insert(0,R+'/docs/review/owner_delegated')
import review as V
c=[x for x in pickle.load(open('cands.pkl','rb')) if not x['injson']]
for x in c:
    i=V.pos[x['nid']]; ar=V.order[i][2]
    nbs=[(V.order[j][0],V.order[j][2],V.order[j][3]) for j in V.nb_indices(i)]
    sid,fr,to=V.db.execute("SELECT b.surah_id,b.ayah_from,b.ayah_to FROM narration n JOIN tafsir_block b ON b.id=n.block_id WHERE n.id=?",(x['nid'],)).fetchone()
    ok,rs,f=V.check(x['fa'],ar,V.order[i][3],nbs,[(sid,k) for k in range(fr,to+1)])
    x.update(ok=ok,rs=rs,f=f)
pickle.dump(c,open('strict.pkl','wb'))
print(len(c),collections.Counter((x['s'],x['ok']) for x in c))
import re
print(collections.Counter(re.sub(r"[\d.]+|\(.*\)|:.*","#",q) for x in c for q in x['rs']).most_common(12))
