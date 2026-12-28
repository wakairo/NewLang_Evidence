"""wholes.py COMPILERS SEED COUNT: a fixed Array read, stored and replaced as a whole through a ref, and loops that return an owner the function received (PR 2624, #2557).
array: a function gets two refs to Array<usize,3> and a span. It compares one element with the length, does 0 to 4 operations (whole reads, stores, replaces, writes
  of single elements, on either array, some inside an `if`, some in a function), sometimes compares again, then uses the element as an index.
  Truth: this file runs the operations for every n below 8 and every length below 6, and big ones; an index outside the span anywhere makes the program wrong.
owner: a loop over a HeapArray, a LifetimeDomain or a struct that holds one; each round may change it, end it, or leave; the exits return it, or None after its end.
  Truth: the same, by running the rounds; ended twice, returned after its end, or lost makes it wrong. A path that no input takes counts as right but may be refused.
Printed for each compiler: wrong ones accepted (must be 0), right ones accepted, and accepted ones whose C (ASan, UBSan) does not give the values computed here (must be 0)."""
import sys,random,subprocess,tempfile,pathlib,collections,re,os
from concurrent.futures import ThreadPoolExecutor
NS=[*range(8),2**64-1]; LS=range(6)
class Bad(Exception): pass
def array(r):
    k=r.randrange(3); names=[]; T=[]; F=[]; nv=[0]
    el=lambda w,j:f'read(element(array_span({w}), usize({j})))'
    def val():
        c=r.randrange(12); return r.choice([('n',lambda e:e['n']),(f'usize({c})',lambda e,c=c:c)])
    def whole():
        if names and r.random()<.5: v=r.choice(names); return v,lambda e:list(e[v])
        if r.random()<.3: w=r.choice('pq'); return f'read({w})',lambda e:list(e[w])
        a=[val() for _ in range(3)]; return 'Array<usize,3>{'+', '.join(x for x,_ in a)+'}',lambda e:[f(e) for _,f in a]
    for _ in range(r.randrange(5)):
        w='p' if r.random()<.6 else 'q'; o=r.randrange(6)
        if o==0: v=f'v{len(names)}'; T.append(f'let {v} = read({w});'); F.append(lambda e,v=v,w=w:e.__setitem__(v,list(e[w]))); names.append(v); continue
        if o==1: v=f'v{len(names)}'; x,f=whole(); T.append(f'let {v} = replace({w}, {x});')
        elif o in(2,3): x,f=whole(); t=r.choice(['store({}, {});','put({}, {});']).format(w,x)
        else: j=r.randrange(3); x,f1=val(); t=f'store(element(array_span({w}), usize({j})), {x});'; f=lambda e,j=j,f1=f1,w=w:[f1(e) if i==j else y for i,y in enumerate(e[w])]
        if o==1:
            def g(e,v=v,w=w,f=f): new=f(e); e[v]=list(e[w]); e[w]=new
            F.append(g); names.append(v); continue
        c=r.choice([None,None,('n > usize(3)',lambda e:e['n']>3),('len(s) > usize(2)',lambda e:e['l']>2)])
        if c: t=f'if ({c[0]}) {{ {t} }} else {{ unit }};'
        def g(e,w=w,f=f,c=c):
            if not c or c[1](e): e[w]=f(e)
        T.append(t); F.append(g)
    again=r.random()<.4; use=f'usize(read(element(s, {el("p",k)}))) + {el("q",r.randrange(3))} % usize(100)'; j=int(use.split('usize(')[-2].split(')')[0])
    if again: use=f'if ({el("p",k)} < len(s)) {{ {use} }} else {{ usize(300) }}'
    s='fn put(r: ref<write,Array<usize,3>>, v: Array<usize,3>) -> unit { store(r, v); }\nfn inner(p: ref<write,Array<usize,3>>, q: ref<write,Array<usize,3>>, s: span<read,u8>, n: usize) -> usize {\n'\
      f'    if ({el("p",k)} < len(s)) {{\n        '+'\n        '.join(T+[use])+'\n    } else { usize(400) }\n}\n'\
      'export(c) fn go(nonnull s: span<read,u8>, n: usize) -> usize {\n    let a = Array<usize,3>{n, usize(1), usize(2)};\n    let b = Array<usize,3>{usize(7), n, usize(3)};\n    loan_write(a) { |p| loan_write(b) { |q| inner(p, q, s, n) } }\n}\n'
    def run(n,l):
        e={'n':n,'l':l,'p':[n,1,2],'q':[7,n,3]}
        if not e['p'][k]<l: return 400
        for f in F: f(e)
        x=e['p'][k]
        if again and not x<l: return 300
        if not x<l: raise Bad
        return 10+x+e['q'][j]%100
    return s,run,True
def owner(r):
    kind=r.choice(['heap','domain','struct']); X={'heap':'HeapArray<u8>','domain':'LifetimeDomain','struct':'O'}[kind]; opt=kind!='domain' and r.random()<.6; S=[]
    end=lambda d:{'heap':f'release_heap({d});','domain':f'finalize_domain({d});','struct':f'let O {{ data, x }} = {d}; release_heap(data);'}[kind]
    R=f'Option<{X}>' if opt else X; ret=f'return {R}::Some(d);' if opt else 'return d;'; bad=r.random()<.5; steps=[]
    for _ in range(r.randrange(1,4)):
        c=r.randrange(6); w=r.choice(['back','back','endnone' if opt else 'back','change','back' if not bad else r.choice(['end','endback','none'] if opt else ['end','endback'])]); steps.append((c,w))
    B=[]
    for c,w in steps:
        t={'back':ret,'endnone':f'{end("d")} return {R}::None;','change':'loan_write(d@x) { |m| store(m, i) };' if kind=='struct' else 'unit;','end':end('d'),'endback':end('d')+' '+ret,'none':f'return {R}::None;'}[w]
        B.append(f'if (i == usize({c})) {{ {t} }} else {{ unit }};')
    s='struct O { data: HeapArray<u8>, x: usize }\n'+f'fn f(d: {X}, n: usize) -> {R} {{\n    loop (i = usize(0)) {{\n        if (i >= n) {{ {ret} }} else {{ unit }};\n        '+'\n        '.join(B)+'\n        if (i > usize(9)) { '+ret+' } else { unit };\n        continue(i + usize(1));\n    }\n}\n'
    fin=lambda d:end(d)+(' x' if kind=='struct' else ' usize(5)'); got=f'match f(START, n) {{ None => {{ usize(1) }}, Some(e) => {{ {fin("e")} }}, }}' if opt else f'let e = f(START, n); {fin("e")}'
    if kind=='domain': b='    '+got.replace('START','lifetime_domain()')+'\n'
    else: b='    match try_heap_array<u8>(usize(3)) { None => { usize(700) }, Some(h) => { '+got.replace('START','h' if kind=='heap' else 'O { data: h, x: n }')+' }, }\n'
    s+='export(c) fn go(nonnull s: span<read,u8>, n: usize) -> usize {\n'+b+'}\n'
    def run(n,l):
        x=n if kind=='struct' else 5; live=True; i=0
        def back():
            if not live: raise Bad
            return x
        while True:
            if i>=n: return back()
            for c,w in steps:
                if i!=c: continue
                if w=='back': return back()
                if w in('endnone','end','endback'):
                    if not live: raise Bad
                    live=False
                    if w=='endnone': return 1
                    if w=='endback': raise Bad
                if w=='change':
                    if kind=='struct':
                        if not live: raise Bad
                        x=i
                if w=='none':
                    if live: raise Bad
                    return 1
            if i>9: return back()
            i+=1
    return s,run,all(w in('back','endnone','change') for _,w in steps)
def one(seed):
    r=random.Random(seed); kind=r.choice(['array','owner']); s,run,plain=(array if kind=='array' else owner)(r); V=[]; ok=True
    for n in NS:
        for l in LS:
            try: V.append((n,l,run(n,l)))
            except Bad: ok=False
    out=[]
    with tempfile.TemporaryDirectory() as d:
        d=pathlib.Path(d); (d/'a.nl').write_text(s)
        for c in COMP:
            p=subprocess.run([c,'--check','a.nl'],cwd=d,capture_output=True,text=True); m=re.search(r'\[([A-Z0-9-]+)\]',p.stderr); run_='-'
            if p.returncode==0 and ok:
                e=subprocess.run([c,'--emit-c-library','l','a.nl'],cwd=d,capture_output=True,text=True)
                if e.returncode: run_='NO C'
                else:
                    (d/'m.c').write_text('#include "l.h"\n#include <stdio.h>\nint main(void){unsigned char b[8]={10,11,12,13,14,15,16,17};int bad=0;\n'+''.join(f'bad|=go((void*)b,{l}u,{n}ull)!={v%2**64}ull;\n' for n,l,v in V)+'return bad;}')
                    g=subprocess.run(['gcc','-std=c17','-O1','-fsanitize=address,undefined','-fno-sanitize-recover=all','l.c','m.c','-o','x'],cwd=d,capture_output=True,text=True)
                    run_='BUILD '+g.stderr[:300] if g.returncode else ('right' if subprocess.run(['./x'],cwd=d,capture_output=True).returncode==0 else 'VALUE')
            out.append((p.returncode,m and m[1],run_))
    return seed,kind,ok,plain,out,s
if __name__=='__main__':
    COMP=[os.path.abspath(c) for c in sys.argv[1].split(',')]; S,N=int(sys.argv[2]),int(sys.argv[3]); C=[collections.defaultdict(collections.Counter) for _ in COMP]; W=[]
    with ThreadPoolExecutor(4) as ex:
        for seed,kind,ok,plain,out,s in ex.map(one,[S*10**6+i for i in range(N)]):
            for i,(rc,code,ran) in enumerate(out):
                c=C[i][kind]; c['right' if ok else 'wrong']+=1
                if rc not in(0,3): c['ODD EXIT']+=1; W.append((seed,i,rc))
                if ok: c['right accepted']+=rc==0; c['C right']+=ran=='right'; c['BAD C']+=ran not in('-','right')
                if ok and rc: c['refused '+str(code)]+=1
                if not ok and rc==0: c['WRONG ACCEPTED']+=1
                if (not ok and rc==0) or ran not in('-','right'): W.append((seed,i,ran)); pathlib.Path(f'/tmp/wholes-{seed}.nl').write_text(s)
    for c,x in zip(sys.argv[1].split(','),C):
        for k in sorted(x): print(os.path.basename(c),k,dict(x[k]))
    print('to look at',W[:10])
