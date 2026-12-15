import pickle,collections,re
res=pickle.load(open('r7.pkl','rb'))
WEAK=("نام‌های سند","سند با همسایه","متن عربی بدنه ندارد","واژه‌ی مشترک بدنه")
def grade(v):
    ok,rs,f=v
    if ok: return 'pass'
    if all(r.startswith(WEAK) for r in rs) and f['so']>=1 and f['so']>f['snb']: return 'weak'
    return None
sel=[];stat=collections.Counter()
for g in res:
    good={p:grade(v) for p,v in g['P'].items() if grade(v)}
    ac=collections.Counter(p[0] for p in good); kc=collections.Counter(p[1] for p in good)
    uniq=[p for p in good if ac[p[0]]==1 and kc[p[1]]==1]
    # order preserving: arabic order in gap vs persian index
    aidx={x[0]:i for i,x in enumerate(g['a'])}
    uniq.sort(key=lambda p:aidx[p[0]])
    ks=[p[1] for p in uniq]
    if ks!=sorted(ks): stat['order_conflict_gaps']+=1; continue
    for p in uniq:
        stat[good[p]]+=1
        x=[y for y in g['a'] if y[0]==p[0]][0]
        sel.append(dict(s=g['s'],nid=p[0],nl=x[3],ar=x[4],fa=g['fa'][p[1]][3],faloc=g['fa'][p[1]][:3],grade=good[p],rs=g['P'][p][1],f=g['P'][p][2],gap=(len(g['a']),len(g['c']))))
    stat['nonunique']+=len(good)-len(uniq)
pickle.dump(sel,open('sel.pkl','wb'))
print(len(sel),dict(stat))
