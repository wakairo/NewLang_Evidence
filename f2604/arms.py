# 腕と出口が64を超える関数の乱数。生成Cを動かし、Pythonで同じ計算をした値と比べる。悪い形（1か所だけ確かめが無い）は断る
import sys,random,subprocess,tempfile,collections,time
from concurrent.futures import ThreadPoolExecutor
k,cnt,seed=sys.argv[1],int(sys.argv[2]),int(sys.argv[3])
def prog(r,bad):
    n=r.randrange(66,130); kind=r.choice(['return','continue','break','arms','match','mixed']); A=[(c,r.randrange(9),r.randrange(4)) for c in r.sample(range(200),n)]
    H='sum E { A(usize), B, C(usize) }\n'; b='';bi=r.randrange(n) if bad else -1
    def wr(i): return f'store(element(d, usize({A[i][2]})), usize({A[i][1]}));' if i==bi else f'if (usize({A[i][2]}) < len(d)) {{ store(element(d, usize({A[i][2]})), usize({A[i][1]})); }} else {{ unit }};'
    def py(x,e,d):
        t=0
        if kind in('continue','break'):
            i=0
            while i<x%7+3:
                for j,(c,v,p) in enumerate(A):
                    if (x+i)%200==c or (x+i)==c:
                        if x+i==c:
                            if p<len(d): d[p]=v
                            if kind=='break': return v
                            break
                i+=1
            return 77
        for j,(c,v,p) in enumerate(A):
            if kind=='return' or (kind=='mixed' and j%2):
                if x==c:
                    if p<len(d): d[p]=v
                    return v
            elif kind=='match' or (kind=='mixed'):
                if e[0]=='A':
                    if e[1]==v and p<len(d): d[p]=v
                elif e[0]=='C': t=v
            else:
                if x<c:
                    if p<len(d): d[p]=v
                else: t=v
        return t
    if kind in('continue','break'):
        for j,(c,v,p) in enumerate(A): b+=f'if (x + i == usize({c})) {{ {wr(j)} '+('continue(i + usize(1)); ' if kind=='continue' else f'break usize({v}); ')+'} else { unit };\n'
        f=f'fn f(x: usize, e: ref<read,E>, d: span<write,usize>) -> usize {{ if (x < usize(1000)) {{ unit }} else {{ return usize(0); }}; let m = x % usize(7); let q = m + usize(3); loop (i = usize(0)) {{ if (i < q) {{ unit }} else {{ break usize(77); }}; if (i < usize(20)) {{ unit }} else {{ break usize(78); }};\n{b} continue(i + usize(1)); }} }}\n'
    else:
        b='let t = usize(0);\n'; cur='t'
        for j,(c,v,p) in enumerate(A):
            if kind=='return' or (kind=='mixed' and j%2): b+=f'if (x == usize({c})) {{ {wr(j)} return usize({v}); }} else {{ unit }};\n'
            elif kind=='match' or kind=='mixed': b+=f'let t{j} = match e {{ A(k) => {{ if (read(k) == usize({v})) {{ {wr(j)} }} else {{ unit }}; {cur} }}, B => {{ {cur} }}, C(u) => {{ usize({v}) }}, }};\n'; cur=f't{j}'
            else: b+=f'let t{j} = if (x < usize({c})) {{ {wr(j)} {cur} }} else {{ usize({v}) }};\n'; cur=f't{j}'
        f=f'fn f(x: usize, e: ref<read,E>, d: span<write,usize>) -> usize {{ {b} {cur} }}\n'
    m='';
    for _ in range(4):
        x=r.choice([r.randrange(220),A[r.randrange(n)][0]]); e=r.choice([('A',A[r.randrange(n)][1]),('B',0),('C',3)]); d=[9]*3; v=py(x,e,d)
        es=f'E::B' if e[0]=='B' else f'E::{e[0]}(usize({e[1]}))'
        m+=f'{{ let w = Array<usize,3>{{usize(9), usize(9), usize(9)}}; let e = {es}; let g = loan_write(w) {{ |z| loan_read(e) {{ |y| f(usize({x}), y, array_span(z)) }} }}; assert(g == usize({v})); '+''.join(f'let a{i} = loan_read(w) {{ |z| read(element(array_span(z), usize({i}))) }}; assert(a{i} == usize({d[i]})); ' for i in range(3))+'unit };\n'
    return kind,H+f+'fn main() -> unit {\n'+m+'unit }\n'
def one(s):
    bad=s%3==0; kind,t=prog(random.Random(seed*10000+s),bad)
    with tempfile.TemporaryDirectory() as d:
        open(d+'/a.nl','w').write(t); T=time.time(); q=subprocess.run([k,d+'/a.nl'],capture_output=True,text=True); T=time.time()-T; e=q.stderr; c=e[e.find('[')+1:e.find(']')]
        if 'Sanitizer' in e or 'runtime error' in e: return kind,'!!! 報告',T,s
        if q.returncode:
            if 'UNSUPP' in c or 'SYNTAX' in c or 'BINDING' in c: open('/tmp/w/arm-err.nl','w').write(t); open('/tmp/w/arm-err.txt','w').write(e)
            return kind,('悪を断る ' if bad else '良を断る ')+c,T,s
        if bad: open(f'/tmp/w/arm-bad{s}.nl','w').write(t); return kind,'!!! 悪を受理',T,s
        open(d+'/a.c','w').write(q.stdout); g=subprocess.run(['gcc-14','-w','-std=c17','-O0','-fsanitize=address,undefined','-fno-sanitize-recover=all',d+'/a.c','-o',d+'/a'],capture_output=True)
        z=subprocess.run([d+'/a'],capture_output=True); 
        if z.returncode: open(f'/tmp/w/arm-run{s}.nl','w').write(t)
        return kind,'受理して動く' if not z.returncode else '!!! 動きが違う',T,s
C=collections.Counter(); M=0
with ThreadPoolExecutor(4) as ex:
    for kd,r,T,s in ex.map(one,range(cnt)):
        C[kd,r]+=1; M=max(M,T)
        if T>8: print('遅い',round(T,1),kd,r,s)
for a,b in sorted(C.items()): print(a,b)
print('最長',round(M,1))
