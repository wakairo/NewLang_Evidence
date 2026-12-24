import subprocess,os,re,sys,tempfile,concurrent.futures as cf
F,A,B='/tmp/bfast/newlangc','/tmp/bcand/newlangc','/tmp/bbase/newlangc'
TR='/tmp/cand/tests/p2429/trace.c'
N="struct Node { next: Option<ptr<Node>>, key: u32 }\n"
NONE="Option<ptr<Node>>::None"
CH="""fn chance() -> bool {
  match try_allocate_one<u8>() { None => { false }, Some(b) => { let OneBacking { allocation, raw } = b; deallocate(allocation, raw); true }, }
}
fn key(p: ptr<Node>, s: ref<read,LifetimeDomain>) -> u32 { let r = ref_from_ptr(read, p, s); read(r@key) }
fn link(p: ptr<Node>, q: Option<ptr<Node>>, s: ref<read,LifetimeDomain>) -> unit { let r = ref_from_ptr(write, p, s); let o = replace(r@next, q); unit }
fn next(p: ptr<Node>, s: ref<read,LifetimeDomain>) -> Option<ptr<Node>> { let r = ref_from_ptr(read, p, s); read(r@next) }
"""
def node(n,k): return f"let {n} = loan_read(life) {{ |s| initialize({n}_s, Node {{ next: {NONE}, key: u32({k}) }}, s) }};\n"
def end(n,d='life'): return f"let {n}_e = loan_exclusive_read({d}) {{ |e| destroy({n}, e) }}; deallocate({n}_o, erase_slot<Node>({n}_e));\n"
def nodes(names):
    s='';prev=[]
    for i,n in enumerate(names):
        rel=''.join(f"let OneBacking {{ allocation, raw }} = {p}_g; deallocate(allocation, raw); " for p in reversed(prev))
        if prev: # wrap each release in block
            rel=''.join(f"{{ let OneBacking {{ allocation, raw }} = {p}_g; deallocate(allocation, raw); }}; " for p in reversed(prev))
        s+=f"let {n}_g = match try_allocate_one<Node>() {{ None => {{ {rel}return unit; }}, Some(g) => {{ g }}, }};\n"
        prev.append(n)
    for n in names: s+=f"let O{n} {{ {n}_o, {n}_r }} = own{n}({n}_g); let {n}_s = into_slot<Node>({n}_r);\n"
    return s
OWN=''.join(f"struct O{n} {{ {n}_o: Allocation, {n}_r: Storage }}\nfn own{n}(g: OneBacking) -> O{n} {{ let OneBacking {{ allocation, raw }} = g; O{n} {{ {n}_o: allocation, {n}_r: raw }} }}\n" for n in "abcd")
def run(cmd,**k):
    try: return subprocess.run(cmd,capture_output=True,text=True,timeout=k.pop('timeout',60),**k)
    except subprocess.TimeoutExpired: return subprocess.CompletedProcess(cmd,99,'','TIMEOUT')
def diag(r):
    m=re.search(r'error\((\w+)\)[^\n]*',r.stderr); return (m.group(0)[:150] if m else r.stderr[-200:].strip())
def one(name,src,limit=8):
    d=tempfile.mkdtemp(dir='/tmp/w'); p=f'{d}/x.nl'; open(p,'w').write(src)
    r=run([F,'--check',p]); out={'check':r.returncode,'d':diag(r) if r.returncode else ''}
    ra=run([A,'--check',p])
    if ra.returncode!=r.returncode or 'Sanitizer' in ra.stderr or 'runtime error' in ra.stderr: out['ASAN']=ra.stderr[:600]
    if r.returncode==0:
        g=f'{d}/x.c'; r=run([F,'--emit-c17-to',g,p]); out['emit']=r.returncode
        if r.returncode: out['d']=diag(r)
        else:
            out['c']=g; res=[]
            r=run(['gcc-14','-std=c17','-O1','-g','-Wall','-Wextra','-Werror','-pedantic-errors','-fsanitize=address,undefined','-fno-sanitize-recover=all','-fno-builtin-malloc','-fno-builtin-free',g,TR,'-Wl,--wrap=malloc,--wrap=free','-o',f'{d}/x'])
            if r.returncode: out['cc']=r.stderr[:500]
            else:
                for at in range(limit+1):
                    for l in ((0,) if not at else (0,1)):
                        q=run([f'{d}/x'],env=dict(os.environ,P2429_FAIL=str(at),P2429_LATER=str(l)))
                        ev=q.stdout.split(); a=sorted(e[1:] for e in ev if e[0]=='A'); f=sorted(e[1:] for e in ev if e[0]=='F')
                        if q.returncode or q.stderr or a!=f: res.append((at,l,q.returncode,(re.search(r'ERROR: AddressSanitizer: \S+|runtime error.*',q.stderr) or [q.stderr[-150:]])[0],q.stdout[:120]))
                out['native']=res or 'clean'
    return name,out
def go(cases,**k):
    with cf.ThreadPoolExecutor(4) as ex:
        for n,o in ex.map(lambda c: one(*c,**k),cases.items()): print(n,{a:b for a,b in o.items()},flush=True)
