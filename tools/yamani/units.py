import json,re
FA=str.maketrans('۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩','01234567890123456789')
QRE=re.compile(r'^[ \t\u200f\u200e]*(?:السؤال|سؤال|پرسش|سؤال|سوال)\s*/?\s*([\d۰-۹٠-٩]+)\s*[:：\-–]',re.M)
def load(b): return json.load(open(f'tools/yamani/work/src/{b}.json'))
def units(b):
    d=load(b); buf=[];  # build text with page markers
    text='';pmap=[]
    for p in d['pages']:
        if re.search(r'فهرس|فهرست|الفهرس',p['chapter']): continue
        pt=p['text'];mm=re.search(r'^\s*(?:-{3,}|_{5,}|ــ{3,})\s*',pt,re.M)
        if mm: pt=pt[:mm.start()]+'\x01'+pt[mm.start():]+'\x02'
        pmap.append((len(text),p['page']));text+=pt+'\n'
    ms=list(QRE.finditer(text));out=[]
    for i,m in enumerate(ms):
        e=ms[i+1].start() if i+1<len(ms) else len(text)
        pg=max(pg for off,pg in pmap if off<=m.start())
        out.append({"n":int(m.group(1).translate(FA)),"page":pg,"text":text[m.start():e].strip()})
    return out
def split_qa(t):
    m=re.search(r'^\s*(?:الجواب|الجواب:|ج\s*/|پاسخ|جواب)\s*[:/：]?',t,re.M)
    return (t[:m.start()],t[m.start():]) if m else (t,'')

def body(t): return re.sub(r'\x01.*?(\x02|$)',' ',t,flags=re.S)
def clean(t): return t.replace('\x01','').replace('\x02','')
