import subprocess,sys,time
N="/home/user/w/%s/newlangc"%sys.argv[1]
HEAD='''struct Node { next: Option<ptr<Node>>, key: u8 }
fn chance() -> bool {
    match try_allocate_one<u8>() { None => { false }, Some(g) => { let OneBacking { allocation, raw } = g; deallocate(allocation, raw); true }, }
}
fn count() -> u8 { let a = if (chance()) { u8(1) } else { u8(0) }; a }
fn key(p: ptr<Node>, s: ref<read,LifetimeDomain>) -> u8 { let r = ref_from_ptr(read, p, s); read(r@key) }
fn link(p: ptr<Node>, q: Option<ptr<Node>>, s: ref<read,LifetimeDomain>) -> unit { let r = ref_from_ptr(write, p, s); let o = replace(r@next, q); unit }
fn next(p: ptr<Node>, s: ref<read,LifetimeDomain>) -> Option<ptr<Node>> { let r = ref_from_ptr(read, p, s); read(r@next) }
'''
def free(i): return f"let e{i} = loan_exclusive_read(life) {{ |e| destroy(p{i}, e) }}; deallocate(h{i}, erase_slot<Node>(e{i}));\n"
def prog(n,body,extra='',early=None,pre=''):
    s=HEAD+"".join(f"struct G{i} {{ h{i}: Allocation, w{i}: Storage }}\nfn open{i}(g: OneBacking) -> G{i} {{ let OneBacking {{ allocation, raw }} = g; G{i} {{ h{i}: allocation, w{i}: raw }} }}\n" for i in range(n))+extra+"fn main() -> unit {\n"+pre
    for i in range(n):
        back="".join(f"let OneBacking {{ allocation, raw }} = g{j}; deallocate(allocation, raw); " .replace('let One','{ let One').replace('raw); ','raw); }; ') for j in range(i))
        s+=f"let g{i} = match try_allocate_one<Node>() {{ None => {{ {back}return unit; }}, Some(g) => {{ g }}, }};\n"
    for i in range(n): s+=f"let G{i} {{ h{i}, w{i} }} = open{i}(g{i}); let r{i} = into_slot<Node>(w{i});\n"
    s+="let life = lifetime_domain();\n"
    for i in range(n): s+=f"let p{i} = loan_read(life) {{ |s| initialize(r{i}, Node {{ next: Option<ptr<Node>>::None, key: u8({i+1}) }}, s) }};\n"
    s+=body[0]
    if early is not None: s+=free(early)
    s+=body[1]
    for i in range(n):
        if i!=early: s+=free(i)
    return s+"finalize_domain(life)\n}\n"
FOLLOW="let m = loan_read(life) { |s| next(p0, s) };\nlet v = match m { None => { u8(0) }, Some(t) => { loan_read(life) { |s| key(t, s) } }, };\n"
def worlds(k): return "let pick = chance();\n"+"".join("if (pick) { loan_read(life) { |s| link(p0, Option<ptr<Node>>::Some(p1), s) } } else { loan_read(life) { |s| link(p0, Option<ptr<Node>>::None, s) } };\n" for _ in range(k)),FOLLOW
def edges(k):
    f="fn many(k: u8, p: ptr<Node>, q: ptr<Node>, s: ref<read,LifetimeDomain>) -> unit {\n"+"".join(f"if (k == u8({i})) {{ {'link(p, Option<ptr<Node>>::Some(q), s); ' if i==k-1 else ''}return unit; }} else {{ unit }};\n" for i in range(k))+"unit }\n"
    return f,("let n = count();\nloan_read(life) { |s| many(n, p0, p1, s) };\n",FOLLOW)
def alts(k):
    e=f"p{k-1}"
    for i in reversed(range(k-1)): e=f"if (k == u8({i})) {{ p{i} }} else {{ {e} }}"
    f="fn pickone(k: u8, "+", ".join(f"p{i}: ptr<Node>" for i in range(k))+") -> ptr<Node> { "+e+" }\n"
    return "let k = count();\nlet t = "+e+";\n","let v = loan_read(life) { |s| key(t, s) };\n"
def show(name,text):
    p=f'/tmp/lm_{name}.nl'; open(p,'w').write(text); t=time.time()
    r=subprocess.run([N,'--check',p],capture_output=True,text=True)
    import re
    print(name,'ACCEPT' if r.returncode==0 else re.findall(r'error.*?\]',r.stderr) or r.stderr[-200:],round(time.time()-t,2),flush=True)
if __name__=='__main__':
    for k in (3,4,5,64,65,66):
        for d in (None,1): show(f'worlds{k}{"_BAD" if d else ""}',prog(2,worlds(k),early=d))
    for k in (2,61,62,63,64,65,66):
        f,b=edges(k)
        for d in (None,1): show(f'edges{k}{"_BAD" if d else ""}',prog(2,b,f,early=d))
    for k in (2,15,16,17,18):
        for d in (None,k-1): show(f'alts{k}{"_BAD" if d else ""}',prog(k,alts(k),early=d))
