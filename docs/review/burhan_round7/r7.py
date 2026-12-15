import os,sys,pickle,collections,re
os.environ['QURAN_DB']='/tmp/quran_new.db'
R='/workspace/work/tafsir'
sys.path.insert(0,R+'/tools'); sys.path.insert(0,R+'/docs/review/owner_delegated')
import review as V
out=pickle.load(open('dump.pkl','rb'))
res=[]
for s,(ar,fa,gaps) in out.items():
    for gi,(a,c) in enumerate(gaps):
        if c is None or len(c)==len(a) or not c: continue
        P={}
        for x in a:
            i=V.pos[x[0]]; arx=V.order[i][2]
            nbs=[(V.order[j][0],V.order[j][2],V.order[j][3]) for j in V.nb_indices(i)]
            sid,fr,to=V.db.execute("SELECT b.surah_id,b.ayah_from,b.ayah_to FROM narration n JOIN tafsir_block b ON b.id=n.block_id WHERE n.id=?",(x[0],)).fetchone()
            for k in c:
                ok,rs,f=V.check(fa[k][3],arx,V.order[i][3],nbs,[(sid,q) for q in range(fr,to+1)])
                P[(x[0],k)]=(ok,rs,f)
        res.append(dict(s=s,gi=gi,a=a,c=c,P=P,fa={k:fa[k] for k in c}))
pickle.dump(res,open('r7.pkl','wb'))
npass=sum(1 for g in res for v in g['P'].values() if v[0])
print('gaps',len(res),'pairs',sum(len(g['P']) for g in res),'strict pass',npass)
