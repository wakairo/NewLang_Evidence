"""CHECK cost of loops: python3 gen.py BASE NEW"""
import subprocess,sys,re
R='read(element(s, {}))'
def main(calls,extra=''):
    return 'fn main() -> unit {\n let a = Array<usize,3>{usize(1), usize(7), usize(3)};\n'+''.join(f' let v{k} = loan_read(a) {{ |x| f(array_span(x), usize({k%4})) }};\n' for k in range(calls))+' unit\n}\n'
def fn(body,calls=1): return 'fn f(s: span<read,usize>, n: usize) -> usize {\n '+body+'\n}\n'+main(calls)
P={}
for k in (1,4,8,16):
    # nested ifs, right and wrong
    ifs=''.join(f'if (e > usize({10+i})) {{ ' for i in range(k)); close=' } else { continue(j); }'*k
    for w in (0,1):
        P[f'nested-{k}-{"wrong" if w else "right"}']=fn(f'loop (i = len(s)) {{ if (i > usize(0)) {{ let j = i - usize(1); let e = {R.format("i" if w else "j")}; {ifs}continue(j);{close} }} else {{ break i; }} }}')
        P[f'nested-late-{k}-{"wrong" if w else "right"}']=fn(f'loop (i = len(s)) {{ if (i > usize(0)) {{ let j = i - usize(1); let e = {R.format("j")}; {ifs}{"continue(i + usize(1));" if w else "continue(j);"}{close} }} else {{ break i; }} }}')
for k in (2,4,8,15):
    ps=', '.join(f'p{i} = n' for i in range(k)); 
    g=''.join(f'if (p{i} < len(s)) {{ ' for i in range(k))
    # rotating parameters, wrong
    P[f'params-{k}-wrong']=fn(f'loop (i = len(s), {ps}) {{ if (i > usize(0)) {{ let j = i - usize(1); let e = {R.format("p0")}; continue(j, {", ".join("p%d"%((i+1)%k) for i in range(k))}); }} else {{ break i; }} }}')
    P[f'params-{k}-right']=fn(f'if (n < len(s)) {{ loop (i = len(s), {ps}) {{ if (i > usize(0)) {{ let j = i - usize(1); let e = {R.format("p0")}; continue(j, {", ".join("p%d"%((i+1)%k) for i in range(k))}); }} else {{ break i; }} }} }} else {{ n }}')
rest=f'if (n <= len(s)) {{ loop (p = usize(0), m = n) {{ if (m > usize(0)) {{ let e = {R.format("p")}; continue(p + usize(1), m - usize(1)); }} else {{ break p; }} }} }} else {{ n }}'
for c in (1,4,16,64):
    P[f'calls-{c}-right']=fn(rest,c)
    P[f'calls-{c}-wrong-after']=fn(rest,c)+f'fn g(s: span<read,usize>, n: usize) -> usize {{ {R.format("n")} }}\n'
    P[f'calls-{c}-wrong-after']=P[f'calls-{c}-right'].replace(' unit\n}\n',' let z = loan_read(a) { |x| g(array_span(x), usize(3)) };\n unit\n}\n')+f'fn g(s: span<read,usize>, n: usize) -> usize {{ {R.format("n")} }}\n'
for k in (1,2,4,8):
    # results chained through loops
    for w in (0,1):
        b=''.join(f'let m{i+1} = loop (i = usize(0), m = m{i}) {{ if (i < len(s)) {{ if (i == usize(5)) {{ continue(i + usize(1), i); }} else {{ continue(i + usize(1), m); }} }} else {{ break m; }} }}; ' for i in range(k))
        P[f'chain-{k}-{"wrong" if w else "right"}']=fn(('if (n < len(s)) { ' if not w else 'if (n <= len(s)) { ')+f'let m0 = n; {b}{R.format("m%d"%k)} }} else {{ n }}')
for k in (4,16,24):
    # many facts known and one wrong question
    g=''.join(f'let q{i} = {R.format("j")}; if (q{i} < i) {{ ' for i in range(k))
    P[f'facts-{k}-wrong']=fn(f'loop (i = len(s)) {{ if (i > usize(0)) {{ let j = i - usize(1); {g} let e = {R.format("i")}; continue(j);'+' } else { continue(j); }'*k+' } else { break i; } }')
def run(b,p):
    r=subprocess.run(['valgrind','--tool=none','-q','true'],capture_output=True) if 0 else None
    r=subprocess.run(['perf','stat'],capture_output=True) if 0 else None
    import time; t=time.time(); r=subprocess.run([b,'--check',p],capture_output=True,text=True,timeout=300); t=time.time()-t
    m=re.search(r'\[(.*?)\]',r.stderr); return ('ok' if r.returncode==0 else m[1] if m else r.stderr[:80]),t
for n,t in P.items():
    if len(sys.argv)>3 and sys.argv[3] not in n: continue
    p=f'{n}.nl'; open(p,'w').write(t)
    a=run(sys.argv[1],p); b=run(sys.argv[2],p)
    print(f'{n:22} {a[0]:32} {a[1]*1000:8.0f}ms | {b[0]:32} {b[1]*1000:8.0f}ms',flush=True)
