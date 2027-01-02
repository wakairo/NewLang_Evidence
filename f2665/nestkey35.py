import sys,subprocess,glob,re,tempfile,random,collections,os
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0,'/home/user/NewLang_Evidence/f2665'); A,B=sys.argv[1:3]
F=[open(f).read() for f in glob.glob('/tmp/corp/*.nl')]; F=[t for t in F if t.count('loop (')>=1]; random.seed(5); random.shuffle(F); F=F[:3000]
sys.argv=['x']; import carry35,delay35,heaploop35 as H
N=[t for n,_,t in carry35.cases() if '入れ子' in n[2] or '外の持ち主' in n[2]]; F+=random.sample(N,300)

# 深い入れ子：同じ関数を2つの所から、別の持ち主で呼ぶ（片方は替え、片方は替えない）。別の道の印が当たる形
def nest(r):
    o=carry35.O(r.choice(['own','out','heap']),'usize'); n=[0]
    def lp(t,d):
        n[0]+=1; i=n[0]; a=r.random(); ch=lambda s,m:o.take(s,m)+f'let p{m} = {o.mk(m,r.choice(["usize(1)","usize(2)","k%d"%m]))}; '
        st=''; v=f't{i}'
        for _ in range(r.randint(0,2) if d else 0):
            n[0]+=1; w=f'q{n[0]}'; e=lp(v,d-1); st+=(f'let {w} = {e}; ' if r.random()<.7 else f'let {w} = if (c) {{ {e} }} else {{ {v} }}; '); v=w
        b=r.random(); m=i+100
        cont=f'continue({v}, i{i} + u8(1));' if b<.3 else f'{ch(v,m)}continue(p{m}, i{i} + u8(1));' if b<.7 else f'if (b) {{ {ch(v,m)}continue(p{m}, i{i} + u8(1)); }} else {{ continue({v}, i{i} + u8(1)); }}'
        return f'loop (t{i} = {t}, i{i} = u8(0)) {{ if (i{i} < u8(2)) {{ {st}{cont} }} else {{ break t{i}; }} }}'
    fs=''; 
    for j in range(r.randint(0,2)):
        if o.k!='out': fs+=f'fn h{j}x(o: T, c: bool, b: bool) -> T {{ {lp("o",r.randint(0,2))} }}\n'
    body='let r0 = '+lp('o',r.randint(1,3))+'; '; k=0
    for j in range(fs.count('fn ')):
        for _ in range(2): body+=f'let r{k+1} = h{j}x(r{k}, c, {r.choice(["b","true","false"])}); '; k+=1
    u=r.choice(['usize(0)','if (k8 < usize(4)) { k8 } else { usize(0) }','k8'])
    return o.prog(fs,'usize(1)',body+o.take(f'r{k}',8)+f'let j = {u}; let m = Array<u8,4> {{ u8(1), u8(2), u8(3), u8(0) }}; let z = loan_read(m) {{ |q| read(element(array_span(q), j)) }}; '+o.end(8)+('' if o.k=='heap' else 'FX')+'z')
Z=[nest(random.Random(s)) for s in range(1500)]; G=len(F); F+=Z
def one(t):
    with tempfile.TemporaryDirectory() as d:
        open(d+'/x.nl','w').write(t); o=[]
        for i,k in enumerate((A,B)):
            r=subprocess.run([k,'--emit-c-library',f'{d}/o',d+'/x.nl'],capture_output=True,text=True); c=b''.join(open(f,'rb').read() for f in sorted(glob.glob(d+'/o*'))); [os.remove(f) for f in glob.glob(d+'/o*')]; c=re.sub(rb'sha256:[0-9a-f]+',b'',c); o.append((r.returncode,r.stderr,c))
        return o[0]==o[1],o[0][0]
with ThreadPoolExecutor(4) as p: R=list(p.map(one,F))
print(len(F),collections.Counter(R))

print('入れ子の乱数',collections.Counter(R[G:]))
import json; json.dump(Z,open('/tmp/p41/nest.json','w'))
x=[i for i,a in enumerate(R) if not a[0]]; print(x[:5]); x and open('/tmp/p41/diffc.nl','w').write(F[x[0]])
