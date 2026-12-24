"""Every struct of up to 3 fields over some types, in functions that return various types. usage: enum.py BIN..."""
import itertools,subprocess,sys,re,os,collections,concurrent.futures as cf
T={'u8':'u8(%d)','u16':'u16(%d)','usize':'usize(%d)','bool':'true','unit':None}
lit=lambda t,k:'true' if t=='bool' else T[t]%(k+1)
def programs():
    F=('u8','u16','usize','bool')
    for n in (1,2,3):
        for fs in itertools.product(F,repeat=n):
            if n==3 and len(set(fs))>2: continue
            decl='struct P { '+' '.join(f'f{i}: {t},' for i,t in enumerate(fs))+' }\n'
            make='P { '+', '.join(f'f{i}: {lit(t,i)}' for i,t in enumerate(fs))+' }'
            for ri,rt in [(i,t) for i,t in enumerate(fs)]+[(None,'unit'),(None,'u8')]:
                val=f'p@f{ri}' if ri is not None else ('unit' if rt=='unit' else 'let x = p@f0; u8(9)')
                body=f'let p = {make}; {val}'
                two=f'let q = {make}; let p = q; {val}'
                for form,b in (('one',body),('copy',two)):
                    yield (fs,ri,rt,form,'main'),decl+f'fn main() -> {rt} {{ {b} }}\n'
                    use='unit' if rt=='unit' else {'bool':'assert(r); unit'}.get(rt,f'assert(r == {lit(rt,ri) if ri is not None else "u8(9)"}); unit')
                    yield (fs,ri,rt,form,'called'),decl+f'fn f() -> {rt} {{ {b} }}\nfn main() -> unit {{ let r = f(); {use} }}\n'
                    if rt!='unit': yield (fs,ri,rt,form,'argument'),decl+f'fn f(k: u8) -> {rt} {{ {b} }}\nfn main() -> unit {{ let r = f(u8(3)); {use} }}\n'
                    if form=='one' and ri is not None:
                        yield (fs,ri,rt,'write','called'),decl+f'fn f() -> {rt} {{ let p = {make}; loan_write(p@f{ri}) {{ |w| store(w, {lit(rt,ri)}) }}; {val} }}\nfn main() -> unit {{ let r = f(); {use} }}\n'
                        yield (fs,ri,rt,'param','called'),decl+f'fn f(p: P) -> {rt} {{ {val} }}\nfn main() -> unit {{ let r = f({make}); {use} }}\n'
def go(a):
    i,(k,s)=a; p=f'/tmp/w/e{i}.nl'; open(p,'w').write(s); o=[]
    for b in sys.argv[1:]:
        for m in (['--check'],[]):
            r=subprocess.run([b,*m,p],capture_output=True,text=True)
            o.append((r.returncode,(re.findall(r'\[([A-Z0-9-]+)\]',r.stderr) or ['-'])[0]))
    os.remove(p); return k,s,o
P=list(programs())
with cf.ThreadPoolExecutor(4) as ex: R=list(ex.map(go,enumerate(P)))
c=collections.Counter(tuple(o) for _,_,o in R); print(len(P)); [print(v,k) for k,v in c.most_common()]
seen=set()
if '-v' in os.environ.get('V',''):
    q=collections.Counter(); g=collections.Counter()
    for k,s,o in R:
        key=('u8x%d'%len(k[0]) if set(k[0])=={'u8'} else 'mixed%d'%len(k[0]) if len(k[0])>1 else k[0][0],k[2],k[3],k[4]); g[key]+=1; q[key]+= o[-1][0]==4
    [print(a,q[a],'of',g[a]) for a in sorted(g) if q[a]]
for k,s,o in R:
    if any('INTERNAL' in x[1] or 'EVIDENCE' in x[1] for x in o[-2:]) or o[-2][0]:
        if tuple(o) in seen: continue
        seen.add(tuple(o)); print(k,o); print(s)
