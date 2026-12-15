import pickle,re,sys
sys.path.insert(0,'/workspace/work/tafsir-rivai-android/tools')
import extract_burhan_fa as E
L=pickle.load(open('/workspace/work/r3/lines.pkl','rb'))
PFX=re.compile(r"^\s*\d+\s*[.)(]\s+")
def text(v,idxs):
    parts=[L[v][idxs[0]]]+[L[v][i] for i in idxs[1:]]
    parts[0]=PFX.sub("",parts[0],count=1)
    return E.clean_fa(" ".join(parts))
