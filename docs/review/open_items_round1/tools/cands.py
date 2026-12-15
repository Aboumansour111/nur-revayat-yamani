import sys; sys.path.insert(0,'/workspace/work/r3')
from src import text, L, E
from faitems import items
def split4695():
    raw=L[9][4695]; k=raw.index('شدم(1).')+len('شدم(1).')
    return raw[:k], raw[k:].lstrip()
def cands():
    a,b=split4695()
    c={}
    t=items(7,39)[10][0]['text']; c[9181]=(t[:t.index(' «أَفَمَن شَرَحَ')], 'V7 lines 5198+5202')
    assert c[9181][0]==text(7,[5198,5202])
    c[9257]=(items(7,39)[24][0]['text'],'V7 line 5404')
    c[9258]=(items(7,39)[24][1]['text'],'V7 line 5405')
    c[11648]=(text(9,[3497]),'V9 line 3497')
    c[11651]=(items(9,89)[1][[x['n'] for x in items(9,89)[1]].index(2)]['text'],'V9 line 3507')
    c[11652]=(text(9,[3508]),'V9 line 3508')
    c[11658]=([x for x in items(9,89)[2] if x['n']==5][0]['text'],'V9 lines 3528-3536 (item 5)')
    c[11941]=([x for x in items(9,110)[0] if x['n']==7][0]['text'],'V9 item 110 «7)»')
    c[11949]=([x for x in items(9,111)[0] if x['n']==8][0]['text'],'V9 line 4686')
    c[11950]=(text(9,[4687,4688]),'V9 lines 4687+4688 (footnote 3)')
    c[11951]=(text(9,[4689]),'V9 line 4689 (footnote 4)')
    c[11952]=(E.clean_fa(L[9][4690]+' '+a),'V9 line 4690 + line 4695 up to footnote (1)')
    c[11953]=(E.clean_fa(b),'V9 line 4695 after footnote (1), to footnote (2)')
    c[11993]=(items(9,113)[2][0]['text'],'V9 lines 4904+4909-4911 (item 1)')
    c[11995]=(text(9,[4913]),'V9 line 4913 «3)»')
    c[11996]=(E.clean_fa(L[9][4914]),'V9 line 4914 (unnumbered item 4)')
    c[11997]=(text(9,[4920]),'V9 line 4920 «6)»')
    c[11998]=(text(9,[4921]),'V9 line 4921 «7)»')
    c[11999]=(text(9,[4922,4927,4928,4929]),'V9 lines 4922+4927-4929 «8)»')
    c[12011]=([x for x in items(9,114)[1] if x['n']==9][0]['text'],'V9 item 114 «9)»')
    return c
