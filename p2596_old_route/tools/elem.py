"""the element of a fixed Array lent to a function that returns Option or a product: the answer must be that of the same
function returning a number, and the values those of a model"""
import itertools,subprocess,sys,collections,tempfile,os
B=sys.argv[1]
T='struct P { a: u32, b: u32 }\nstruct Q { k: u32, m: u32 }\n'
RES={'num':('u32','%s','v'),'opt':('Option<u32>','Option<u32>::Some(%s)','match v { None => { u32(0) }, Some(q) => { q }, }'),'prod':('P','P { a: %s, b: u32(5) }','v@a')}
# params, body result expr (stmts;expr)
FN={'read':('r: ref<read,u32>','','read(r)'),
 'write':('r: ref<write,u32>','let o = replace(r, u32(9)); ','o'),
 'rr':('r: ref<read,u32>, s: ref<read,u32>','let x = read(s); let y = read(r); ','if (x < y) { x } else { y }'),
 'wr':('r: ref<write,u32>, s: ref<read,u32>','let o = replace(r, u32(9)); let x = read(s); ','x'),
 'ww':('r: ref<write,u32>, s: ref<write,u32>','let o = replace(r, u32(9)); let x = replace(s, u32(8)); ','x'),
 'wspan':('r: ref<write,u32>, s: span<read,u32>','let o = replace(r, u32(9)); let x = if (usize(1) < len(s)) { let e = element(s, usize(1)); read(e) } else { u32(0) }; ','x'),
 'rspan':('r: ref<read,u32>, s: span<read,u32>','let o = read(r); let x = if (usize(1) < len(s)) { let e = element(s, usize(1)); read(e) } else { u32(0) }; ','x'),
 'rwspan':('r: ref<read,u32>, s: span<write,u32>','if (usize(1) < len(s)) { let e = element(s, usize(1)); store(e, u32(9)) } else { unit }; let x = read(r); ','x')}
L=lambda a,w='read',n='s': f'let {n} = element(array_span({a}), %s); '
def prog(fn,res,args,after,arr,known,own):
    par,st,ex=FN[fn]; rt,wrap,un=RES[res]
    f=f'fn f({par}) -> {rt} {{ {st}{wrap%ex if fn!="rr" or True else ""} }}\n'
    if fn=='rr': f=f'fn f({par}) -> {rt} {{ {st}let m = {ex}; {wrap%"m"} }}\n'
    need='write' if 'write' in par else 'read'
    call=f'loan_{need}(a) {{ |z| f({args}) }}'
    A=f'let a = Array<u32,4> {{ u32(1), u32(2), u32(3), u32(0) }};'
    idx='' if known else 'if (i < usize(4)) { '
    return T+f+(f'fn run(i: usize) -> u32 {{ {A} {idx}let v = {call}; let n = {un}; {after} n {"} else { u32(7) }" if not known else ""} }}\n')+'fn main() -> unit { let t = run(usize(1)); assert(%s); }\n'
E1='element(array_span(z), usize(1))'; E2='element(array_span(z), usize(2))'; EI='element(array_span(z), i)'; SP='array_span(z)'
AR={1:[E1,E2,EI],2:[f'{x}, {y}' for x in(E1,E2,EI) for y in(E1,E2,EI)],'s':[f'{x}, {SP}' for x in(E1,E2,EI)]}
AF=['','let old = a[1]; assert(old == u32(2)); ','let b = Array<u8,4> { u8(1), u8(2), u8(3), u8(4) }; let at = a[1]; ']
AF=['','let w = loan_read(a) { |z| read(element(array_span(z), usize(1))) }; assert(w == u32(2)); ','let w = loan_read(a) { |z| read(element(array_span(z), usize(1))) }; assert(w == u32(9)); ','let w = loan_read(a) { |z| read(element(array_span(z), usize(2))) }; assert(w == u32(3)); ']
def val(fn,args,i=1):
    a=[1,2,3,0]; e={E1:1,E2:2,EI:i}; p=args.split(', e') ; p=[x if k==0 else 'e'+x for k,x in enumerate(args.replace(', array_span(z)','|S').replace('), element','|element').split('|'))]
    x=args; n=[]
    while x:
        for s in(E1,E2,EI,SP):
            if x.startswith(s): n.append(e.get(s,'S')); x=x[len(s):].lstrip(', '); break
    r=n[0]; s=n[1] if len(n)>1 else None
    if fn=='read': return a[r],a
    if fn=='write': o=a[r]; a[r]=9; return o,a
    if fn=='rr': return min(a[s],a[r]),a
    if fn=='wr': a[r]=9; return a[s],a
    if fn=='ww': a[r]=9; x=a[s]; a[s]=8; return x,a
    if fn=='wspan': a[r]=9; return a[1],a
    if fn=='rspan': return a[1],a
    a[1]=9; return a[r],a
def same(fn,args): # lent twice with a write
    p=[k for k in range(1)]
    return None
def check(p,run):
    with tempfile.TemporaryDirectory(dir='/dev/shm') as d:
        open(d+'/a.nl','w').write(p); q=subprocess.run([B,'--check',d+'/a.nl'],capture_output=True,text=True)
        c=q.stderr.split('[')[1].split(']')[0] if '[' in q.stderr else '-'
        if q.returncode or not run: return q.returncode,c,q.stderr
        g=subprocess.run([B,d+'/a.nl'],capture_output=True)
        if g.returncode: return 'noC',c,g.stderr.decode()
        open(d+'/a.c','wb').write(g.stdout); subprocess.run(['gcc-14','-std=c17','-w','-O1','-fsanitize=address,undefined','-fno-sanitize-recover=all','-o',d+'/a',d+'/a.c'],check=True)
        r=subprocess.run([d+'/a'],capture_output=True); return 0,'ran%d'%r.returncode,r.stderr.decode()[-200:]
from concurrent.futures import ThreadPoolExecutor
J=[]
for fn in FN:
    n=1 if FN[fn][0].count('ref')==1 and 'span' not in FN[fn][0] else 's' if 'span' in FN[fn][0] else 2
    for args in AR[n]:
        for k,af in enumerate(AF): J.append((fn,args,k))
def one(j):
    fn,args,k=j; r,a=val(fn,args); known=' i)' not in args; true=[True,a[1]==2,a[1]==9,a[2]==3][k]; out=[]
    for res in RES:
        p=prog(fn,res,args,AF[k],None,known,None)%(f't == u32({r})')
        out.append(check(p,True))
    return j,true,out,prog(fn,'opt',args,AF[k],None,known,None)%(f't == u32({r})')
C=collections.Counter()
with ThreadPoolExecutor(3) as ex:
    for j,true,o,p in ex.map(one,J):
        n,op,pr=o
        if n[1].startswith('ran') and n[1]!='ran0' and not true: pass
        k=('same' if n[:2]==op[:2]==pr[:2] else 'DIFF',n[0],op[0],pr[0],op[1],'true' if true else 'false'); C[k]+=1
        if k[0]=='DIFF' or (op[0]==0 and op[1]!='ran0'and true) or '-v' in sys.argv: print(j[0],j[1].replace('array_span(z)','z'),j[2],[x[:2] for x in o],true,op[2][:200] if op[0]!=0 else '')
for k in sorted(C,key=str): print(k,C[k])
