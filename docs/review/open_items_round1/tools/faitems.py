import sys,pickle,os
sys.path.insert(0,'/workspace/work/tafsir-rivai-android/tools')
import extract_burhan_fa as E, build_db
L=pickle.load(open('/workspace/work/r3/lines.pkl','rb'))
def items(v,surah,v2=True,paren=()):
    return E.persian_runs(L[v],build_db.NAMES_FA,[],paren=paren,v2=v2).get(surah,[])
def find(v,surah,pat,**kw):
    for ri,r in enumerate(items(v,surah,**kw)):
        for it in r:
            if pat in it['text']: yield ri,it
def raw_items(v,surah,v2=True,paren=()):
    orig=E.clean_fa
    E.clean_fa=lambda t:t
    try: return E.persian_runs(L[v],build_db.NAMES_FA,[],paren=paren,v2=v2).get(surah,[])
    finally: E.clean_fa=orig
def segments(raw):
    """split a raw item at footnote reference markers; each piece cleaned with clean_fa"""
    out=[];last=0
    for m in E.FOOT_REF.finditer(raw):
        out.append(raw[last:m.end()]); last=m.end()
    if raw[last:].strip(): out.append(raw[last:])
    return [E.clean_fa(x) for x in out]
