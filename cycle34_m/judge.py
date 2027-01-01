"""候補の判定（§18.1e の3形と退出）。使い方: judge.py NEWLANGC...
正しい例：通り、Cも出て、ASan/UBSanで動かした値が正しいか。負例：本来の理由で断るか、「まだ扱わない」で断るか、通す（誤受理）か。"""
import sys,os,re
A=sys.argv[1:]; H=os.path.dirname(os.path.abspath(__file__))
LATER={'OWNER-SELECT-DEFERRED','RESULT-MATCH-CONTINUATION','P13-JOIN-PRECISION','P6-JOIN-PRECISION','ALLOCATED-ORIGIN-JOIN-PRECISION','P14-LOOP-CARRY','HEAP-ARRAY-LOOP-PARAMETER','P8-SIGNATURE-PRECISION'}
WANT={'そのまま':'2 1','変える':'2 5','組み直す':'2 1','作り直す':'2 7','作る':'2 9','両方変える':'255 254','外のDomainを共有':'1 1'}
SRC=open(H+'/forms.py').read().split("bad=0\nfor t,S")[0]
for target in A:
    sys.argv=['x',target]; exec(SRC); c={}
    def add(k,name): c.setdefault(k,[]).append(name)
    for name,s in GOOD.items():
        o=ask(name,s,True); j=name.split('/')[1]
        if o[0]!='通る' or o[1]!='通る': add('正 断る '+(o[0] if o[0]!='通る' else 'Cだけ '+o[1]),name)
        elif ' '.join(o[2].split()[:2])!=WANT[name.split('/')[0]]: add('正 ★値が違う '+o[2],name)
        else: add('正 通り、値も正しい',name)
    for name,s in BAD.items():
        o=ask(name,s,False)
        if '通る' in o[0:2]: add('負 ★誤受理' if o[0]==o[1] else '負 ★--check とCが食い違う',name)
        else: add('負 まだ扱わない' if o[0] in LATER or o[0].startswith('CUSTODY-') else '負 本来の理由 '+o[0],name)
    print('#',target)
    for k in sorted(c): print(f'- {k}：{len(c[k])}　'+'、'.join(c[k]))
