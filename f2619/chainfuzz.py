"""広い印（wide）が増える形：小さい関数の関係を使う証明が、何段もの呼出しで重なる。仕事の上限の近くまで働くよう、枝とくり返しを足す。
python3 chainfuzz.py 基準 候補 種 本数 [並列]。合否か診断が違えば !!!。候補の wide がどれだけ増えるかは見ない（合否だけ）"""
import sys,subprocess,random,collections,time
from concurrent.futures import ProcessPoolExecutor
LOW=[('half','n / usize(2)'),('min5','if (n < usize(5)) { n } else { usize(5) }'),('less','if (n > usize(0)) { n - usize(1) } else { n }'),('cap','if (n > usize(100)) { usize(100) } else { n }'),('rem','n % usize(7)'),
('cnt','loop (i = usize(0)) { if (i < n) { if (i == usize(9)) { break i; } else { unit }; continue(i + usize(1)); } else { break i; } }')]
def gen(seed):
    r=random.Random(seed); t=''.join(f'fn {n}(n: usize) -> usize {{ {b} }}\n' for n,b in LOW); known=[n for n,_ in LOW]
    for d in range(r.choice([2,3,4,5])):
        V=['n']; b=''; k=0
        for _ in range(r.choice([2,3,4,6,8,12])):
            k+=1; v=f'v{k}'; x=r.choice(V[-4:]); q=r.random()
            if q<.4: b+=f'let {v} = {r.choice(known[-3:]+known[:6])}({x}); '
            elif q<.7: y=r.choice(V[-4:]); b+=f'let {v} = if ({x} <= {y}) {{ {y} - {x} }} else {{ {x} - {y} }}; ' if r.random()<.5 else f'let {v} = {r.choice(["n",x])} - {r.choice(V[-3:])}; '
            elif q<.85: b+=f'let {v} = if ({x} < usize({r.choice([3,8,50])})) {{ {x} + usize(1) }} else {{ {x} / usize(2) }}; '
            else: b+=f'let {v} = loop (i{k} = usize(0), a{k} = usize(0)) {{ if (i{k} < {x}) {{ if (i{k} > usize(5)) {{ break a{k}; }} else {{ unit }}; continue(i{k} + usize(1), i{k}); }} else {{ break a{k}; }} }}; '
            V.append(v)
        # 返す物は、呼ぶ側に関係が残る形を多く
        ret=r.choice([V[-1],r.choice(V),f'if ({V[-1]} <= n) {{ {V[-1]} }} else {{ n }}',f'if ({V[-1]} <= n) {{ {V[-1]} }} else {{ n }}'])
        t+=f'fn m{d}(n: usize) -> usize {{ {b}{ret} }}\n'; known.append(f'm{d}')
    f=known[-1]; t+=f'export(c) fn go(n: usize, k: usize) -> usize {{ let a = {f}(n); let b = {f}(k); let c = {r.choice(known)}(a); if (a <= n) {{ n - a }} else {{ c }} }}\n'
    return t
def ck(K,t):
    s=time.time(); q=subprocess.run([K,'--check','/dev/stdin'],input=t,capture_output=True,text=True); return q.returncode, q.stderr.split('\n')[0][11:140],time.time()-s
def one(s): t=gen(s); return s,t,ck(sys.argv[1],t),ck(sys.argv[2],t)
if __name__=='__main__':
    s,n=int(sys.argv[3]),int(sys.argv[4]); c=collections.Counter(); g=0; T=[0,0]; W=[]
    with ProcessPoolExecutor(int(sys.argv[5]) if len(sys.argv)>5 else 2) as ex:
        for s,t,a,b in ex.map(one,range(s,s+n),chunksize=10):
            c[('通す' if not a[0] else '断る')+'→'+('通す' if not b[0] else '断る')]+=1; c['診断が違う']+=bool(a[0] and b[0] and a[1]!=b[1]); T[0]+=a[2]; T[1]+=b[2]; W.append((b[2]/max(a[2],.01),round(a[2],2),round(b[2],2),s))
            if a[:2]!=b[:2] and g<3: g+=1; print('!!!',s,a,b); print(t)
    print(dict(c),'秒',[round(x,1) for x in T],'遅くなった順',[w[1:] for w in sorted(W,reverse=True) if w[1]>.05 or w[2]>.05][:4])
