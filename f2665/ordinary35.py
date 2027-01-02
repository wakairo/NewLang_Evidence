"""python3 ordinary35.py 種 本数 newlangc [基準のnewlangc]
段0b（Array<Option<u8>,4> の専用の道と、uintptr のCの道を外す）の確かめ。
同じ形のプログラムを、Option<u8> の4要素と、Option<u16> の4要素と、Option<u8> の5要素で作り、合否と診断の名前が同じかを見る。
モデルの正解（ok/bad）とも比べ、通った物は ASan+UBSan で動かして assert を見る。uintptr の計算は kind 'coord'。"""
import random,subprocess,sys,os,re,tempfile,collections
from concurrent.futures import ThreadPoolExecutor
def prog(rnd,E,N,bad):
    T=f'Array<Option<{E}>,{N}>'
    o=lambda v:f'Option<{E}>::None' if v is None else f'Option<{E}>::Some({E}({v}))'
    L=[];arr={};k=[0]
    def nm(p): k[0]+=1; return f'{p}{k[0]}'
    val=lambda:None if rnd.random()<.4 else rnd.randrange(200)
    fns=f'''fn pick(r: ref<read, {T}>, i: usize) -> {E} {{
    if (i < usize({N})) {{ match read(element(array_span(r), i)) {{ None => {{ {E}(201) }}, Some(v) => {{ v }}, }} }} else {{ {E}(202) }}
}}
fn make(a: Option<{E}>) -> {T} {{ {T}{{ a, {', '.join([o(None)]*(4-1)+[o(7)]*(N-4))} }} }}
'''
    def new():
        a=nm('a'); v=[val() for _ in range(4)]
        L.append(f'let {a} = {T}{{ {", ".join([o(x) for x in v]+[o(7)]*(N-4))} }};'); arr[a]=v
    new()
    steps=rnd.randrange(1,6); at=rnd.randrange(steps) if bad else -1
    for s in range(steps):
        a=rnd.choice(list(arr)); i=rnd.randrange(4)
        if s==at:
            b=bad
            if b=='range': L.append(f'loan_read({a}) {{ |w| let {nm("x")} = read(element(array_span(w), usize({N}))); unit }};')
            if b=='arity': L.append(f'let {nm("b")} = {T}{{ {", ".join([o(None)]*(N-1))} }};')
            if b=='type': L.append(f'let {nm("b")} = {T}{{ {", ".join([o(None)]*(N-1)+[E+"(3)"])} }};')
            if b=='other': L.append(f'let {nm("b")} = {T}{{ {", ".join([o(None)]*(N-1)+["Option<usize>::None"])} }};')
            if b=='arm': L.append(f'loan_read({a}) {{ |w| let {nm("x")} = match read(element(array_span(w), usize({i}))) {{ None => {{ {E}(1) }}, }}; unit }};')
            if b=='ro': L.append(f'loan_read({a}) {{ |w| replace(element(array_span(w), usize({i})), {o(1)}); unit }};')
            if b=='alias': L.append(f'loan_read({a}) {{ |w| loan_write({a}) {{ |z| replace(element(array_span(z), usize({i})), {o(1)}); unit }}; let y = match read(element(array_span(w), usize({i}))) {{ None => {{ {E}(201) }}, Some(v) => {{ v }}, }}; assert(y == {E}(1)); unit }};'); arr[a][i]=1
            if b=='escape': L.append(f'let {nm("x")} = loan_read({a}) {{ |w| w }};')
            if b=='false': L.append(f'loan_read({a}) {{ |w| let y = match read(element(array_span(w), usize({i}))) {{ None => {{ {E}(201) }}, Some(v) => {{ v }}, }}; assert(y == {E}({(201 if arr[a][i] is None else arr[a][i])^1})); unit }};')
            if b=='index': L.append(f'loan_read({a}) {{ |w| let {nm("x")} = read(element(array_span(w), {E}({i}))); unit }};')
            continue
        q=rnd.randrange(7)
        g=lambda x,n=201:n if x is None else x
        if q==0: new()
        elif q==1: c=nm('c'); L.append(f'let {c} = {a};'); arr[c]=list(arr[a])
        elif q==2:
            v=val(); L.append(f'loan_write({a}) {{ |w| replace(element(array_span(w), usize({i})), {o(v)}); unit }};'); arr[a][i]=v
        elif q==3: L.append(f'loan_read({a}) {{ |w| let y = match read(element(array_span(w), usize({i}))) {{ None => {{ {E}(201) }}, Some(v) => {{ v }}, }}; assert(y == {E}({g(arr[a][i])})); unit }};')
        elif q==4: x=nm('x'); L.append(f'let {x} = loan_read({a}) {{ |w| pick(w, usize({i})) }};'); L.append(f'assert({x} == {E}({g(arr[a][i])}));')
        elif q==5: v=val(); m=nm('m'); L.append(f'let {m} = make({o(v)});'); arr[m]=[v,None,None,None]
        else:
            b=rnd.choice(list(arr)); j=rnd.randrange(4); t=nm('t')
            L.append(f'let {t} = loan_read({a}) {{ |w| read(element(array_span(w), usize({i}))) }};')
            L.append(f'loan_write({b}) {{ |w| replace(element(array_span(w), usize({j})), {t}); unit }};'); arr[b][j]=arr[a][i]
    return fns+'fn main() -> unit {\n    '+'\n    '.join(L)+'\n    unit\n}\n'
M=1<<64
def coord(rnd,plain):
    """uintptr の計算。plain=1 は関数も assert も使わない（前からCが出る形）"""
    L=[];u={};n={};k=0;ok=True
    fns='fn same(n: usize) -> usize { n }\nfn big(n: usize) -> bool { n < usize(50) }\n'
    edge=[0,1,15,16,64,1000,M-1,M-17,M//2]
    for s in range(rnd.randrange(2,9)):
        k+=1; q=rnd.randrange(8)
        if q==0 or not n: v=rnd.choice(edge); L.append(f'let n{k} = usize({v});'); n[f'n{k}']=v; continue
        x=rnd.choice(list(n))
        if q==1 or not u:
            L.append(f'let q{k} = uintptr({x});'); u[f'q{k}']=n[x]; continue
        y=rnd.choice(list(u))
        if q==2:
            v=u[y]+n[x]
            if v>=M: ok=False
            L.append(f'let q{k} = {y} + {x};'); u[f'q{k}']=v%M
        elif q==3:
            v=u[y]-n[x]
            if v<0: ok=False
            L.append(f'let q{k} = {y} - {x};'); u[f'q{k}']=v%M
        elif q==4:
            if not n[x]: ok=False
            z=rnd.choice([1,8,16,4096]); ok=True; L.append(f'let n{k} = {y} % usize({z});'); n[f'n{k}']=u[y]%z
        elif q==5: L.append(f'let n{k} = usize({y});'); n[f'n{k}']=u[y]
        elif q==6:
            z=rnd.choice(list(u)); op=rnd.choice(['==','!=']); t=(u[y]==u[z])==(op=='==')
            L.append(f'let b{k} = {y} {op} {z};')
            if not plain and t: L.append(f'assert(b{k});')
            elif not plain and rnd.random()<.1: L.append(f'assert(b{k});'); return fns+'fn main() -> unit {\n    '+'\n    '.join(L)+'\n    unit\n}\n','stop'
        elif not plain:
            L.append(f'let n{k} = same({x});'); n[f'n{k}']=n[x]; L.append(f'assert(n{k} == usize({n[x]}));')
        if not ok: break
    return ('' if plain else fns)+'fn main() -> unit {\n    '+'\n    '.join(L)+'\n    unit\n}\n',ok
code=lambda s:' '.join(sorted(set(re.findall(r'\[([A-Z][A-Z0-9]*(?:-[A-Z0-9]+)+)\]',s)))).replace('ARRAY4-','ARRAY-')
def run(K,p,d,n):
    f=f'{d}/{n}.nl'; open(f,'w').write(p)
    c=subprocess.run([K,f],capture_output=True); h=subprocess.run([K,'--check',f],capture_output=True)
    r=None
    if c.returncode==0:
        open(f+'.c','wb').write(c.stdout)
        g=subprocess.run(['gcc-14','-w','-O0','-fsanitize=address,undefined','-fno-sanitize-recover','-o',f+'.x',f+'.c'],capture_output=True)
        r='BADC' if g.returncode else subprocess.run([f+'.x'],capture_output=True,timeout=20).returncode
    return c.returncode,h.returncode,code(c.stderr.decode()),r
BAD=['range','arity','type','other','arm','ro','alias','escape','false','index']
def one(s):
    rnd=random.Random(s); out=[]
    with tempfile.TemporaryDirectory() as d:
        if s%3==0:
            pl=rnd.random()<.4; p,ok=coord(rnd,pl); r=run(K,p,d,'a'); kind='coord-'+str(ok)
            o=run(B,p,d,'o') if B else None
            want=-6 if ok=='stop' else 0
            if bool(ok)!=(r[0]==0): out.append(f'正解と違う {ok} {r}')
            if (r[0]==0)!=(r[1]==0): out.append(f'checkとCが違う {r}')
            if r[3] not in(None,want): out.append(f'動かすと {r}')
            if o and (o[1]!=r[1] or (o[0]==0 and r[0]!=0)): out.append(f'基準と違う {o} {r}')
            return s,kind,r,out,p
        bad=rnd.choice(BAD) if rnd.random()<.5 else None; rs=[]
        for j,(E,N) in enumerate((('u8',4),('u16',4),('u8',5))): p=prog(random.Random(s+10**9),E,N,bad); rs.append(run(K,p,d,f'v{j}'))
        p=prog(random.Random(s+10**9),'u8',4,bad)
        o=run(B,p,d,'o') if B else rs[0]
        if len({x[:3] for x in rs})>1: out.append(f'型で違う {rs}')
        runs=bad in(None,'alias','false'); want=-6 if bad=='false' else 0
        if runs!=(rs[0][0]==0): out.append(f'正解と違う {bad} {rs[0]}')
        if any((x[0]==0)!=(x[1]==0) for x in rs): out.append(f'checkとCが違う {rs}')
        if any(x[3] not in(None,want) for x in rs): out.append(f'動かすと {rs}')
        if o!=rs[0]: out.append(f'基準と違う {o} {rs[0]}')
        return s,'array-'+str(bad),rs[0],out,p
if __name__=='__main__':
    S,C=int(sys.argv[1]),int(sys.argv[2]); K=sys.argv[3]; B=sys.argv[4] if len(sys.argv)>4 else None
    t=collections.Counter(); w=collections.Counter(); sh=0
    with ThreadPoolExecutor(4) as ex:
        for s,k,r,out,p in ex.map(one,range(S,S+C)):
            t[k,r[0],r[2]]+=1
            for x in out:
                w[x[:12]]+=1
                if w[x[:12]]<=2: print(s,k,x); print(p)
    for k,v in sorted(t.items()): print(v,k)
    print('食い違い',dict(w))
