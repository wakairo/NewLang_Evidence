"""Bodies that build products and return a value in many ways: no internal error, and native asserts hold. usage: wide.py BIN SEED N"""
import random,subprocess,sys,re,os,collections,concurrent.futures as cf
BIN,SEED,N=sys.argv[1],int(sys.argv[2]),int(sys.argv[3])
MAX={'u8':255,'u16':65535,'u32':2**32-1,'u64':2**64-1,'usize':2**64-1}
LOOP=False
def lit(t,v): return ('true' if v else 'false') if t=='bool' else f'{t}({v})'
def gen(i):
    r=random.Random(SEED*100003+i); ty=lambda:r.choice(['u8','u8','u8','u16','u32','u64','usize','bool'])
    val=lambda t:r.choice([0,1]) if t=='bool' else r.choice([0,1,7,128,MAX[t]-1,MAX[t]])
    n=r.choice([1,1,1,2,2,3,4]); fs=[ty() for _ in range(n)]; vs=[val(t) for t in fs]
    d='struct P { '+' '.join(f'f{j}: {t},' for j,t in enumerate(fs))+' }\n'
    b=[f"let p = P {{ {', '.join(f'f{j}: {lit(t,v)}' for j,(t,v) in enumerate(zip(fs,vs)))} }};"]; cur='p'; vs=list(vs)
    if r.random()<.25: b.append('let q = p;'); cur='q'
    if r.random()<.2:
        d+='struct O { a: P, b: u8, }\n'; b.append(f'let o = O {{ a: {cur}, b: u8(5) }}; let z = o@a;'); cur='z'
    if r.random()<.3:
        j=r.randrange(n); v=val(fs[j]); b.append(f'loan_write({cur}@f{j}) {{ |w| store(w, {lit(fs[j],v)}) }};'); vs[j]=v
    if r.random()<.5:
        d+='struct Q { a: u8, b: u8, }\n'; m=f'let h = Q {{ a: u8({r.choice([0,9])}), b: u8(4) }};'
        extra=[m,m+' loan_write(h@b) { |w| store(w, u8(6)) };',m+' let i = h; let m = i@b;'][r.randrange(3)]
        b.insert(r.randrange(len(b)+1),extra)
    if r.random()<.25: b.insert(r.randrange(1,len(b)+1),'let n = loop (s: u8 = u8(0)) { if (s < u8(3)) { continue(s + u8(1)); } else { break s; } };' if LOOP else 'unit;')
    j=r.randrange(n); t,v=fs[j],vs[j]; k=r.randrange(8); e=f'{cur}@f{j}'
    if k==1: t=ty(); v=val(t); e=lit(t,v)
    elif k==2: b.append(f'let x = {e};'); e='x'
    elif k==3: a=val(t); b.append(f'let c = true;'); e=f'if (c) {{ {e} }} else {{ {lit(t,a)} }}'
    elif k==4: a=val(t); b.append(f'let c = false;'); e=f'if (c) {{ {e} }} else {{ {lit(t,a)} }}'; v=a
    elif k==5 and t!='bool': e=f'if ({e} == {lit(t,0)}) {{ {lit(t,1)} }} else {{ {e} }}'; v=v or 1
    elif k==6 and t!='bool' and v: e=f'{e} - {lit(t,1)}'; v-=1
    elif k==7: e=f'return {e}; '
    body=' '.join(b)+' '+e
    if r.random()<.2: body=f'let y = {{ {body} }}; y' if k!=7 else body
    out=[('main',d+f'fn main() -> {t} {{ {body} }}\n')]
    if k==1 and r.random()<.5: out=[]
    use=lambda w:(f'assert(r == {lit(t,w)});' if t!='bool' else ('assert(r);' if w else 'let k = if (r) { u8(1) } else { u8(0) }; assert(k == u8(0));'))
    mk=lambda w:d+f'fn f() -> {t} {{ {body} }}\nfn main() -> unit {{ let r = f(); {use(w)} unit }}\n'
    out+= [('called',mk(v)),('wrong',mk((v+1)%2 if t=='bool' else (v+1 if v<MAX[t] else 0)))]
    out.append(('twice',d+f'fn f() -> {t} {{ {body} }}\nfn g() -> {t} {{ let p = P {{ {", ".join(f"f{j}: {lit(a,b_)}" for j,(a,b_) in enumerate(zip(fs,vs)))} }}; f() }}\nfn main() -> unit {{ let r = g(); {use(v)} unit }}\n'))
    return out
def go(i):
    o=[]
    for form,s in gen(i):
        p=f'/tmp/w/w{SEED}_{i}{form}'; open(p+'.nl','w').write(s)
        c=subprocess.run([BIN,'--check',p+'.nl'],capture_output=True,text=True); g=subprocess.run([BIN,p+'.nl'],capture_output=True,text=True)
        code=(re.findall(r'\[([A-Z0-9-]+)\]',g.stderr) or ['-'])[0]; run=None
        if g.returncode==0:
            x=subprocess.run(['gcc-14','-std=c17','-w','-O0','-x','c','-','-o',p],input=g.stdout,capture_output=True,text=True)
            run='cc' if x.returncode else subprocess.run([p],capture_output=True).returncode; run=run if run in('cc',0) else 'abort'
            if os.path.exists(p): os.remove(p)
        os.remove(p+'.nl'); o.append(((form,c.returncode,g.returncode,code,run),s))
    return o
with cf.ThreadPoolExecutor(4) as ex: R=[x for o in ex.map(go,range(N)) for x in o]
C=collections.Counter(k for k,_ in R)
for k,n in sorted(C.items(),key=str): print(n,k)
seen=set()
for k,s in R:
    bad='INTERNAL' in k[3] or k[4]=='cc' or (k[0]=='wrong' and k[4]==0) or (k[0]!='wrong' and k[4]=='abort') or k[1]
    if bad and k not in seen: seen.add(k); print(k); print(s)
