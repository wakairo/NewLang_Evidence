"""乱数の関数を、違う定数の引数で呼び、要約の one_of を本体の答えと比べる。origins_fuzz.py NEWLANGC 本数 [種]"""
import random,subprocess,sys,json,os,tempfile,collections
from concurrent.futures import ThreadPoolExecutor
N=sys.argv[1]; K=int(sys.argv[2]); S=int(sys.argv[3]) if len(sys.argv)>3 else 1
def gen(seed):
    R=random.Random(seed); n=[0]
    def fresh(p):
        n[0]+=1; return p+str(n[0])
    def val(V,d=0):
        k=R.random()
        if k<.55 or d>2: return R.choice(V)
        if k<.62: return f'usize({R.randrange(200)})'
        if k<.72: return f'({val(V,d+1)} / usize({R.randrange(1,4)}))'.replace('(','{ ',1)[:-1]+' }'
        if k<.9: return f'if ({cond(V)}) {{ {val(V,d+1)} }} else {{ {val(V,d+1)} }}'
        return f'match {opt(V)} {{ Some(z) => {{ z }}, None => {{ {R.choice(V)} }}, }}'
    def opt(V): return f'if ({cond(V)}) {{ Option<usize>::Some({R.choice(V)}) }} else {{ Option<usize>::None }}'
    def cond(V): return R.choice([f'{R.choice(V)} < {R.choice(V)}','c','d',f'{R.choice(V)} == {R.choice(V)}'])
    def body(V,funcs,depth):
        out=''; V=list(V)
        for _ in range(R.randrange(0,4)):
            k=R.random()
            if k<.3:
                x=fresh('v'); out+=f'let {x} = {val(V)}; '; V.append(x)
            elif k<.45:
                x=fresh('p'); out+=f'let {x} = P {{ i: {R.choice(V)}, j: {val(V)} }}; '
                if R.random()<.6: y=fresh('o'); out+=f'let {y} = loan_write({x}@{R.choice("ij")}) {{ |w| replace(w, {R.choice(V)}) }}; '; V.append(y)
                V+= [x+'@i',x+'@j']
            elif k<.6:
                x=fresh('l'); lim=R.randrange(1,4); out+=(f'if (usize(150) < {V[0]} || usize(150) < {V[1]}) {{ return {ret(V)}; }} else {{ unit }}; ' if R.random()<.5 else ''); a,b=R.choice(V),R.choice(V); t=fresh('t')
                out+=f'let {x} = loop ({t} = {a}, i = usize(0)) {{ if (i < usize({lim})) {{ continue({val([t,b]+V[:2])}, i + usize(1)); }} else {{ break {t}; }} }}; '; V.append(x)
            elif k<.7: out+=f'if ({cond(V)}) {{ return {ret(V)}; }} else {{ unit }}; '
            elif funcs and k<.95:
                g=R.choice(funcs); w=[]
                for _ in range(R.choice([1,2,2])):
                    x=fresh('q'); w+=[x+'@i',x+'@j']; out+=f'let {x} = {g}({R.choice(V)}, {R.choice(V)}, P {{ i: {R.choice(V)}, j: {R.choice(V)} }}, {R.choice("cd")}, {R.choice("cd")}); '
                V+=w*3
            else:
                x=fresh('a'); out+=f'let {x} = Array<usize,3> {{ {R.choice(V)}, {R.choice(V)}, {R.choice(V)} }}; loan_write({x}) {{ |w| store(element(array_span(w), usize({R.randrange(3)})), {R.choice(V)}) }}; '
                y=fresh('e'); out+=f'let {y} = loan_read({x}) {{ |w| read(element(array_span(w), usize({R.randrange(3)}))) }}; '; V.append(y)
        return out+ret(V)
    def ret(V): return f'P {{ i: {R.choice(V)}, j: {R.choice(V)} }}'
    t='struct P { i: usize, j: usize }\n'; fs=[]
    for k in range(R.randrange(1,4)):
        f='f%d'%k; t+=f'fn {f}(a: usize, b: usize, p: P, c: bool, d: bool) -> P {{ {body(["a","b","p@i","p@j"],fs,0)} }}\n'; fs.append(f)
    m=''
    for k,f in enumerate(fs*3):
        A=R.sample(range(3,90),4); m+=f'let r{k} = {f}(usize({A[0]}), usize({A[1]}), P {{ i: usize({A[2]}), j: usize({A[3]}) }}, {R.choice(["true","false"])}, {R.choice(["true","false"])}); '
        m+=f'let s{k} = {f}(usize({A[0]}), usize({A[1]}), P {{ i: usize({A[2]}), j: usize({A[3]}) }}, p, q); let u{k} = Array<usize,100> {{ }}; '.replace(f' let u{k} = Array<usize,100> {{ }};','')
    return t+f'fn go(p: bool, q: bool) -> unit {{ {m} unit }}\nfn main() -> unit {{ unit }}\n'
D=tempfile.mkdtemp()
def one(s):
    f=f'{D}/{s}.nl'; open(f,'w').write(gen(s)); p=subprocess.run([N,'--audit-summaries',f],capture_output=True,text=True)
    return s,p.returncode,p.stdout,p.stderr
if __name__=='__main__':
    C=collections.Counter(); E=collections.Counter()
    with ThreadPoolExecutor(4) as P:
        for s,rc,o,e in P.map(one,range(S,S+K)):
            C[rc]+=1
            if rc not in(0,3): print('!!!',s,rc,e[:200])
            if rc==3: E[e.split('[')[1].split(']')[0] if '[' in e else e[:80]]+=1
            C['one_of']+=o.count('"one_of"')
            C['held']+=o.count('"confirmed"')
            if 'SUMMARY-WRONG' in o: print('!!! WRONG',s,[l for l in o.splitlines() if 'WRONG' in l][0][:300]); C['wrong']+=1
            if rc==0: os.remove(f'{D}/{s}.nl')
    print(C,E.most_common(5),D)
