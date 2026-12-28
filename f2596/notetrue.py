"""注意「ここは必ず偽（真）」が本当かを、同じ木をPythonで動かして確かめる。python3 notetrue.py 種 本数 基準 候補（toldfuzz.py の乱数）
注意の条件の字が同じ物を関数ごとにまとめ、注意と反対の値になったら「偽の注意」。同じ字の条件が関数に2つある物は「決まらない」。"""
import sys,re,random,collections,subprocess,tempfile
from concurrent.futures import ProcessPoolExecutor
import toldfuzz as T
def one(j):
    s,K=j; cap={}
    old=(T.subprocess.run,T.call,T.run)
    class R: returncode=0; stdout=''; stderr=''
    def fake(a,**k): cap['t']=open(a[-1]).read(); return R()
    seen=collections.defaultdict(set); cur=[]
    def call(F,kind,i,st,at,n,m,c):
        cur.append(f'{kind}{i}')
        try: return old[1](F,kind,i,st,at,n,m,c)
        finally: cur.pop()
    G=T.G(random.Random(0))
    def run(F,o,st,e):
        A=lambda a:e[a[1]] if a[0]=='v' else a[1]
        for q in o:
            if q[0] in('if','ret','mm'):
                if q[0]=='mm': x=T.OPS[q[2]](A(q[3]),A(q[4])); w=f'{G.tx(q[3])} {q[2]} {G.tx(q[4])}'
                else: c=q[1]; x=e['c'] if c[0]=='c' else T.OPS[c[1]](A(c[2]),A(c[3])); w=G.ct(c)
                seen[cur[-1],w].add(bool(x))
            old[2](F,[q],st,e)
    T.subprocess.run,T.call,T.run=fake,call,run
    try: T.one(('x',None,s))
    finally: T.subprocess.run,T.call,T.run=old
    t=cap['t']; L=t.split('\n'); out=[]
    with tempfile.NamedTemporaryFile('w',suffix='.nl') as h:
        h.write(t); h.flush(); w=[set(re.findall(r':(\d+):(\d+)-\d+:(\d+): note\[UNENTERED-ARM\]: this is (\w+) (\w+)',subprocess.run([k,'--check',h.name],capture_output=True,text=True).stderr)) for k in K]
    for q in w[0]|w[1]:
        l=L[int(q[0])-1]; x=l[int(q[1])-1:int(q[2])-1]; f=re.match(r'fn (\w+)',l)[1]; f=f'f{len(re.findall("fn f",t))}' if f=='top' else f
        who='両方' if q in w[0] and q in w[1] else '基準だけ' if q in w[0] else '候補だけ'
        v=seen.get((f,x),set()); bad=(q[4]=='true' and q[3]=='never' and True in v) or (q[3]!='never' and False in v)
        k='偽の注意' if bad and l.count(x)==1 else '決まらない' if bad else '正しい' if v else '動かなかった'
        out.append((who,k,s,f,x,q[3]+' '+q[4]))
    return out
if __name__=='__main__':
    s,n,K=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3:]; c=collections.Counter()
    with ProcessPoolExecutor(4) as e:
        for o in e.map(one,[(s+i,K) for i in range(n)],chunksize=20):
            for q in o:
                c[q[:2]]+=1
                if q[1] in('偽の注意','決まらない'): print(*q)
    print(dict(c))
