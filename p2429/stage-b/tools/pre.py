import sys,subprocess,os
def nodes(n,body,decl="struct Node { v: u16, pv: Option<ptr<Node>>, on: bool, nx: Option<ptr<Node>> }\n",T="Node",init=lambda i:f"v: u16({(i+1)*100}), pv: Option<ptr<Node>>::None, on: true, nx: Option<ptr<Node>>::None",fns="",free=None,fin=True):
    free=free if free is not None else list(range(n))
    def rel(i): return f"let e{i} = loan_exclusive_read(d) {{ |z| destroy(p{i}, z) }}; let r{i} = erase_slot<{T}>(e{i}); deallocate(a{i}, r{i});\n"
    def nest(i):
        if i==n: return body+''.join(rel(j) for j in free)+("finalize_domain(d);\n" if fin else "")+"unit"
        back=''.join(rel(j) for j in range(i))+('finalize_domain(d);' if i else '')
        return f"match try_allocate_one<{T}>() {{ None => {{ {back} unit }}, Some(g{i}) => {{\n"+("let d = lifetime_domain();\n" if i==0 else "")+f"let OneBacking {{ allocation, raw }} = g{i}; let a{i} = allocation; let s{i} = into_slot<{T}>(raw);\nlet p{i} = loan_read(d) {{ |s| initialize(s{i}, {T} {{ {init(i)} }}, s) }};\n"+nest(i+1)+" }, }"
    return decl+fns+"fn main() -> unit {\n"+nest(0)+"\n}\n"
L="Option<ptr<Node>>"
def setl(p,f,v): return f"let _t = loan_read(d) {{ |s| let w = ref_from_ptr(write, {p}, s); store(w@{f}, {v}) }};\n".replace('let _t = ','')
P={}
link=setl('p0','nx',L+'::Some(p1)')+setl('p1','pv',L+'::Some(p0)')
P['store']=nodes(2,link)
P['wholeread']=nodes(2,link+"let n = loan_read(d) { |s| let r = ref_from_ptr(read, p0, s); read(r) }; let x = n@v; assert(x == u16(100));\n match n@nx { None => { assert(false); unit }, Some(q) => { let v = loan_read(d) { |s| let r = ref_from_ptr(read, q, s); read(r@v) }; assert(v == u16(200)); unit }, };\n")
P['follow-write']=nodes(2,link+"let l = loan_read(d) { |s| let r = ref_from_ptr(read, p0, s); read(r@nx) }; match l { None => { unit }, Some(q) => { loan_read(d) { |s| let r = ref_from_ptr(write, q, s); store(r@v, u16(7)); store(r@pv, Option<ptr<Node>>::None) }; unit }, };\n let v = loan_read(d) { |s| let r = ref_from_ptr(read, p1, s); read(r@v) }; assert(v == u16(7));\n")
P['match-inline']=nodes(2,link+"loan_read(d) { |s| let r = ref_from_ptr(read, p0, s); match read(r@nx) { None => { assert(false); unit }, Some(q) => { let rq = ref_from_ptr(read, q, s); let a_rq = read(rq@v); assert(a_rq == u16(200)); unit }, } };\n")
P['helper-ref']=nodes(2,link+"let v = loan_read(d) { |s| let r = ref_from_ptr(read, p0, s); value(r) }; assert(v == u16(100));\n",fns="fn value(n: ref<read, Node>) -> u16 { read(n@v) }\n")
P['helper-link']=nodes(2,"loan_read(d) { |s| let r = ref_from_ptr(write, p0, s); clear(r) };\n",fns="fn clear(n: ref<write, Node>) -> unit { store(n@nx, Option<ptr<Node>>::None); unit }\n")
P['helper-isnone']=nodes(2,link+"let v = loan_read(d) { |s| let r = ref_from_ptr(read, p0, s); last(r) }; if (v) { assert(false); unit } else { unit };\n",fns="fn last(n: ref<read, Node>) -> bool { match read(n@nx) { None => { true }, Some(q) => { false }, } }\n")
P['helper-setlink']=nodes(2,"loan_read(d) { |s| let r = ref_from_ptr(write, p0, s); setn(r, Option<ptr<Node>>::Some(p1)) };\n let l = loan_read(d) { |s| let r = ref_from_ptr(read, p0, s); read(r@nx) }; match l { None => { assert(false); unit }, Some(q) => { let v = loan_read(d) { |s| let r = ref_from_ptr(read, q, s); read(r@v) }; assert(v == u16(200)); unit }, };\n",fns="fn setn(n: ref<write, Node>, l: Option<ptr<Node>>) -> unit { store(n@nx, l); unit }\n")
P['two-step']=nodes(3,link+setl('p1','nx',L+'::Some(p2)')+"loan_read(d) { |s| let r = ref_from_ptr(read, p0, s); match read(r@nx) { None => { assert(false); unit }, Some(q) => { let rq = ref_from_ptr(read, q, s); match read(rq@nx) { None => { assert(false); unit }, Some(z) => { let rz = ref_from_ptr(read, z, s); let a_rz = read(rz@v); assert(a_rz == u16(300)); unit }, } }, } };\n")
P['remove-by-links']=nodes(3,link+setl('p1','nx',L+'::Some(p2)')+setl('p2','pv',L+'::Some(p1)')+"""loan_read(d) { |s| let r = ref_from_ptr(read, p1, s); let b = read(r@pv); let n = read(r@nx);
 match b { None => { unit }, Some(q) => { let w = ref_from_ptr(write, q, s); store(w@nx, n); unit }, };
 match n { None => { unit }, Some(q) => { let w = ref_from_ptr(write, q, s); store(w@pv, b); unit }, }; unit };
 let e9 = loan_exclusive_read(d) { |z| destroy(p1, z) }; let r9 = erase_slot<Node>(e9); deallocate(a1, r9);
 loan_read(d) { |s| let r = ref_from_ptr(read, p0, s); match read(r@nx) { None => { assert(false); unit }, Some(q) => { let rq = ref_from_ptr(read, q, s); let a_rq = read(rq@v); assert(a_rq == u16(300)); unit }, } };
""",free=[0,2])
P['free-by-link']=nodes(2,link+"let l = loan_read(d) { |s| let r = ref_from_ptr(read, p0, s); read(r@nx) }; match l { None => { unit }, Some(q) => { let e = loan_exclusive_read(d) { |z| destroy(q, z) }; let r = erase_slot<Node>(e); deallocate(a1, r); unit }, };\n",free=[0])
P['local-node']="struct Node { v: u16, nx: Option<ptr<Node>> }\nfn main() -> unit { let n = Node { v: u16(3), nx: Option<ptr<Node>>::None }; let v = n@v; assert(v == u16(3)); match n@nx { None => { unit }, Some(q) => { assert(false); unit }, }; unit }\n"
P['const-node']="struct Node { v: u16, nx: Option<ptr<Node>> }\nfn mk(v: u16) -> Node { Node { v: v, nx: Option<ptr<Node>>::None } }\nfn main() -> unit { let n = mk(u16(3)); let v = n@v; assert(v == u16(3)); unit }\n"
P['mk-init']=nodes(2,link,init=lambda i:"v: mk(), pv: Option<ptr<Node>>::None, on: true, nx: Option<ptr<Node>>::None",fns="fn mk() -> u16 { u16(9) }\n")
P['head']="struct Node { v: u16, nx: Option<ptr<Node>> }\nstruct Head { n: usize, first: Option<ptr<Node>> }\n"+nodes(1,"let h = Head { n: usize(1), first: Option<ptr<Node>>::Some(p0) }; let k = h@n; assert(k == usize(1)); match h@first { None => { assert(false); unit }, Some(q) => { let v = loan_read(d) { |s| let r = ref_from_ptr(read, q, s); read(r@v) }; assert(v == u16(5)); unit }, };\n",decl="",init=lambda i:"v: u16(5), nx: Option<ptr<Node>>::None")
P['mutual']="struct A { b: Option<ptr<B>>, x: u8 }\nstruct B { a: Option<ptr<A>>, y: u16 }\n"+nodes(1,"",decl="",T="A",init=lambda i:"b: Option<ptr<B>>::None, x: u8(1)")
P['nested-struct']="struct Node { d: Data, nx: Option<ptr<Node>> }\nstruct Data { a: u8, b: u16 }\n"+nodes(1,"let v = loan_read(d) { |s| let r = ref_from_ptr(read, p0, s); read(r@d) }; let b = v@b; assert(b == u16(5));\n",decl="",init=lambda i:"d: Data { a: u8(1), b: u16(5) }, nx: Option<ptr<Node>>::None")
P['if-link']=nodes(2,"let l = if (true) { Option<ptr<Node>>::Some(p1) } else { Option<ptr<Node>>::None }; "+setl('p0','nx','l'))
P['loop-count']=nodes(2,link+"let c = loop (i = usize(0)) { if (i < usize(3)) { loan_read(d) { |s| let w = ref_from_ptr(write, p0, s); store(w@v, u16(1)) }; continue (i + usize(1)); } else { break i; } }; assert(c == usize(3));\n")
NX="let l = loan_read(d) { |s| let r = ref_from_ptr(read, p0, s); read(r@nx) }; "
CHK="match l { None => { assert(false); unit }, Some(q) => { let v = loan_read(d) { |s| let r = ref_from_ptr(read, q, s); read(r@v) }; assert(v == u16(200)); unit }, };\n"
P['loop-link']=nodes(2,"let mode = loop (i = usize(0)) { if (i < usize(3)) { loan_read(d) { |s| let w = ref_from_ptr(write, p0, s); store(w@nx, Option<ptr<Node>>::Some(p1)) }; continue (i + usize(1)); } else { break i; } }; assert(mode == usize(3));\n"+link+NX+CHK)
P['loop-read']=nodes(2,link+"let c = loop (i = usize(0)) { if (i < usize(3)) { loan_read(d) { |s| let r = ref_from_ptr(read, p0, s); match read(r@nx) { None => { unit }, Some(q) => { let w = ref_from_ptr(write, q, s); store(w@v, u16(1)); unit }, } }; continue (i + usize(1)); } else { break i; } }; assert(c == usize(3));\n")
P['if-write']=nodes(2,"let c = u16(3); if (c == u16(3)) { "+setl('p0','nx',L+'::Some(p1)')+" unit } else { "+setl('p0','nx',L+'::Some(p1)')+" unit };\n"+NX+CHK)
P['if-write-other']=nodes(2,link+"let c = loan_read(d) { |s| let r = ref_from_ptr(read, p0, s); read(r@on) }; if (c) { loan_read(d) { |s| let w = ref_from_ptr(write, p0, s); store(w@v, u16(1)) }; unit } else { unit };\n"+NX+CHK)
P['if-write-one']=nodes(2,"let c = loan_read(d) { |s| let r = ref_from_ptr(read, p0, s); read(r@on) }; if (c) { "+setl('p0','nx',L+'::Some(p1)')+" unit } else { unit };\n"+NX+"match l { None => { unit }, Some(q) => { unit }, };\n")
P['if-ptr-same']=nodes(2,"let c = loan_read(d) { |s| let r = ref_from_ptr(read, p0, s); read(r@on) }; let l = if (c) { Option<ptr<Node>>::Some(p1) } else { Option<ptr<Node>>::Some(p1) };\n"+CHK)
P['match-value']=nodes(2,link+NX+"let v = match l { None => { u16(0) }, Some(q) => { loan_read(d) { |s| let r = ref_from_ptr(read, q, s); read(r@v) } }, }; assert(v == u16(200));\n")
P['match-node']=nodes(2,link+NX+"let n = match l { None => { Node { v: u16(0), pv: Option<ptr<Node>>::None, on: true, nx: Option<ptr<Node>>::None } }, Some(q) => { loan_read(d) { |s| let r = ref_from_ptr(read, q, s); read(r) } }, }; let v = n@v; assert(v == u16(200)); \n")
P['store-node']=nodes(2,link+"let n = loan_read(d) { |s| let r = ref_from_ptr(read, p0, s); read(r) }; loan_read(d) { |s| let w = ref_from_ptr(write, p1, s); store(w, n) }; let l = loan_read(d) { |s| let r = ref_from_ptr(read, p1, s); read(r@nx) };\n match l { None => { assert(false); unit }, Some(q) => { let v = loan_read(d) { |s| let r = ref_from_ptr(read, q, s); read(r@v) }; assert(v == u16(100)); unit }, };\n")
P['fn-insert']=nodes(2,"loan_read(d) { |s| let a = ref_from_ptr(write, p0, s); let b = ref_from_ptr(write, p1, s); join(a, b, p0, p1) };\n"+NX+CHK,fns="fn join(a: ref<write, Node>, b: ref<write, Node>, pa: ptr<Node>, pb: ptr<Node>) -> unit { store(a@nx, Option<ptr<Node>>::Some(pb)); store(b@pv, Option<ptr<Node>>::Some(pa)); unit }\n")
P['fn-ptr-link']=nodes(2,"let k = some(p1); "+setl('p0','nx','k')+NX+CHK,fns="fn some(p: ptr<Node>) -> Option<ptr<Node>> { Option<ptr<Node>>::Some(p) }\n")
P['fn-dom']=nodes(2,link+"let v = loan_read(d) { |s| next_value(p0, s) }; assert(v == u16(200));\n",fns="fn next_value(p: ptr<Node>, s: ref<read, LifetimeDomain>) -> u16 { let r = ref_from_ptr(read, p, s); match read(r@nx) { None => { u16(0) }, Some(q) => { let z = ref_from_ptr(read, q, s); read(z@v) }, } }\n")
P['match-ref']=nodes(2,link+"let v = loan_read(d) { |s| let r = ref_from_ptr(read, p0, s); let l = read(r@nx); match l { None => { u16(0) }, Some(q) => { let z = ref_from_ptr(read, q, s); read(z@v) }, } }; assert(v == u16(200));\n")
P['link-local-write']=nodes(2,"let l = Option<ptr<Node>>::None; loan_write(l) { |w| store(w, Option<ptr<Node>>::Some(p1)) };\n"+CHK)
P['node-local-write']=nodes(2,"let n = Node { v: u16(3), pv: Option<ptr<Node>>::None, on: true, nx: Option<ptr<Node>>::None }; loan_write(n@nx) { |w| store(w, Option<ptr<Node>>::Some(p1)) }; let l = n@nx;\n"+CHK)
P['loop-carry-link']=nodes(2,link+NX+"let c = loop (i = usize(0), k = l) { if (i == usize(3)) { break i; } else { continue (i + usize(1), k); } }; assert(c == usize(3));\n")
P['loop-carry2']=nodes(2,link+NX+"let c = loop (i = usize(0), k = l) { if (i < usize(3)) { continue (i + usize(1), k); } else { break k; } };\nmatch c { None => { assert(false); unit }, Some(q) => { let v = loan_read(d) { |s| let r = ref_from_ptr(read, q, s); read(r@v) }; assert(v == u16(200)); unit }, };\n")
P['loop-walk']=nodes(3,link+setl('p1','nx',L+'::Some(p2)')+NX+"let c = loop (i = usize(0), k = l) { if (i < usize(3)) { let n = match k { None => { Option<ptr<Node>>::None }, Some(q) => { loan_read(d) { |s| let r = ref_from_ptr(read, q, s); read(r@nx) } }, }; continue (i + usize(1), n); } else { break i; } }; assert(c == usize(3));\n")
P['loop-swap']=nodes(2,link+"let c = loop (i = usize(0)) { if (i < usize(3)) { loan_read(d) { |s| let w = ref_from_ptr(write, p0, s); if (i == usize(1)) { store(w@nx, Option<ptr<Node>>::None); unit } else { unit } }; continue (i + usize(1)); } else { break i; } }; assert(c == usize(3));\n"+NX+"match l { None => { unit }, Some(q) => { let v = loan_read(d) { |s| let r = ref_from_ptr(read, q, s); read(r@v) }; unit }, };\n")
P['loop-alloc']=nodes(2,"let c = loop (i = usize(0)) { if (i < usize(3)) { match try_allocate_one<Node>() { None => { unit }, Some(g) => { let OneBacking { allocation, raw } = g; let sl = into_slot<Node>(raw); let p = loan_read(d) { |s| initialize(sl, Node { v: u16(1), pv: Option<ptr<Node>>::Some(p1), on: false, nx: Option<ptr<Node>>::None }, s) }; loan_read(d) { |s| let w = ref_from_ptr(write, p0, s); store(w@nx, Option<ptr<Node>>::Some(p)) }; let e = loan_exclusive_read(d) { |z| destroy(p, z) }; let r = erase_slot<Node>(e); deallocate(allocation, r); unit }, }; continue (i + usize(1)); } else { break i; } }; assert(c == usize(3));\n")
P['loop-alloc-follow']=nodes(2,"let c = loop (i = usize(0)) { if (i < usize(3)) { match try_allocate_one<Node>() { None => { unit }, Some(g) => { let OneBacking { allocation, raw } = g; let sl = into_slot<Node>(raw); let p = loan_read(d) { |s| initialize(sl, Node { v: u16(1), pv: Option<ptr<Node>>::Some(p1), on: false, nx: Option<ptr<Node>>::None }, s) }; loan_read(d) { |s| let w = ref_from_ptr(write, p0, s); store(w@nx, Option<ptr<Node>>::Some(p)) }; let e = loan_exclusive_read(d) { |z| destroy(p, z) }; let r = erase_slot<Node>(e); deallocate(allocation, r); unit }, }; continue (i + usize(1)); } else { break i; } }; assert(c == usize(3));\n"+NX+"match l { None => { unit }, Some(q) => { let v = loan_read(d) { |s| let r = ref_from_ptr(read, q, s); read(r@v) }; unit }, };\n")
P['linkarg-local']=nodes(2,"let a = Option<ptr<Node>>::Some(p1); let b = a; "+setl('p0','nx','b')+setl('p0','pv','a'))
if __name__=='__main__':
    N=sys.argv[1]; only=sys.argv[2:]
    for k,s in P.items():
        if only and k not in only: continue
        f=f'/tmp/w/q/{k}.nl'; open(f,'w').write(s)
        r=subprocess.run([N,f],capture_output=True,text=True)
        if r.returncode: print(k,'\n   ','\n    '.join(r.stderr.splitlines()[:4])); continue
        open(f'/tmp/w/q/{k}.c','w').write(r.stdout)
        g=subprocess.run(['gcc-14','-std=c17','-O2','-Wall','-Wextra','-Werror','-pedantic','-fsanitize=address,undefined',f'/tmp/w/q/{k}.c','-o',f'/tmp/w/q/{k}.x'],capture_output=True,text=True)
        if g.returncode: print(k,'GCC',g.stderr[:600]); continue
        x=subprocess.run([f'/tmp/w/q/{k}.x'],capture_output=True,text=True); print(k,'native' if x.returncode==0 else 'RUN '+x.stderr[:500])
