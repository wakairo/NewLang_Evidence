"""small.py NEWLANGC: short ordinary programs that CHECK accepts and that get no C (G1). What a helper does x how main uses it x what else main holds."""
import tempfile,itertools,subprocess,collections,os,sys
from concurrent.futures import ThreadPoolExecutor
N=sys.argv[1]; D=tempfile.mkdtemp()
def F(t):
    o={'same':'x','div':f'x / {t}(5)','rem':f'x % {t}(5)','less':f'if (x < {t}(9)) {{ {t}(1) }} else {{ x }}','fixed':f'{t}(7) * {t}(3)','div2':f'let a = x / {t}(5); a % {t}(3)','unused':f'let a = x / {t}(5); {t}(4)'}
    return o
MAIN={'called':'h({v});','bound':'let r = h({v});','bound, copied':'let r = h({v}); let s = r;','asserted':'let r = h({v}); assert(r == r);','nested':'let r = h(h({v}));','twice':'let r = h({v}); let s = h(r);'}
ELSE={'nothing':'','a u8':'let t = u8(19);','a unit':'let t = unit;','a bool':'let t = {v} < {v};','a struct':'let t = S { a: u8(1), b: u8(2) };','a call':'u();'}
J=[]
for t in ('usize','u32','bool','u8','S'):
    fs=F(t) if t not in('bool','S') else {'same':'x','copied':'let a = x; a'}
    for (fn,b),(mn,m),(en,e) in itertools.product(fs.items(),MAIN.items(),ELSE.items()):
        if mn=='asserted' and t in('bool','S'): continue
        v={'bool':'usize(4) < usize(13)','S':'S { a: u8(3), b: u8(4) }'}.get(t,f'{t}(37)')
        e2=e.replace('{v}',f'usize(3)')
        s=('struct S { a: u8, b: u8 }\n' if t=='S' or en=='a struct' else '')+('fn u() -> unit { unit }\n' if en=='a call' else '')+f'fn h(x: {t}) -> {t} {{ {b} }}\nfn main() -> unit {{ let v = {v}; {e2} {m.replace("{v}","v")} unit }}\n'
        J.append((t,fn,mn,en,s))
def one(j):
    p=f'{D}/{abs(hash(j))}.nl'; open(p,'w').write(j[4])
    c=subprocess.run([N,'--check',p],capture_output=True); g=subprocess.run([N,p],capture_output=True); os.unlink(p)
    return 'refused' if c.returncode else 'ok' if not g.returncode else 'NO C'
with ThreadPoolExecutor(4) as e: R=list(e.map(one,J))
print(len(J),collections.Counter(R))
for k in range(4):
    T=collections.defaultdict(collections.Counter)
    for j,r in zip(J,R): T[j[k]][r]+=1
    for a,b in T.items(): print(k,a,dict(b))
bad=[j for j,r in zip(J,R) if r=='NO C']
for t in ('usize','u32','bool','u8','S'):
    b=[j for j in bad if j[0]==t]
    if b: print(min(b,key=lambda j:len(j[4]))[4])
