import subprocess,itertools,pathlib,concurrent.futures as cf,collections
N='/tmp/s/b/newlangc'; D=pathlib.Path('/tmp/s/eq'); D.mkdir(exist_ok=True)
ops='+-*/%'
def src(ty,o1,o2,side,form,g):
    A={'full':['']*3,'small':[f'assert({v} < {ty}(6)); ' for v in 'abc'],'pos':[f'assert({v} < {ty}(6)); assert({v} > {ty}(0)); ' for v in 'abc'],'order':['assert(a < %s(40)); '%ty,'assert(b < a); ','assert(c < b); assert(c > %s(0)); '%ty]}[g]
    pre=''.join(A)
    if form=='block': e=f'{{ a {o1} b }} {o2} c' if side=='L' else f'a {o1} {{ b {o2} c }}'
    else: e=f'let t = a {o1} b; t {o2} c' if side=='L' else f'let t = b {o2} c; a {o1} t'
    return f'fn f(a: {ty}, b: {ty}, c: {ty}) -> {ty} {{ {pre}{e} }}\nfn main() -> unit {{ unit }}\n'
def one(k):
    r=[]
    for form in('block','let'):
        p=D/('_'.join(map(str,[k[0],ops.index(k[1]),ops.index(k[2]),*k[3:]]))+form+'.nl'); p.write_text(src(*k[:4],form,k[4]))
        x=subprocess.run([N,'--check',str(p)],capture_output=True,text=True); m=x.stderr+x.stdout
        r.append((x.returncode,m[m.find('['):m.find(']')+1] if '[' in m else ''))
    return k,r
K=list(itertools.product(['u8','i32','usize','m16'],ops,ops,'LR',['full','small','pos','order']))
K=[k for k in K if k[0]!='m16' or (k[1] in '+-*' and k[2] in '+-*' and k[4]=='full')]
with cf.ThreadPoolExecutor(6) as e: R=list(e.map(one,K))
print(len(R),collections.Counter((b[0]==0,l[0]==0) for _,(b,l) in R)); d=[(k,b,l) for k,(b,l) in R if b!=l]; print(len(d),d[:8])
