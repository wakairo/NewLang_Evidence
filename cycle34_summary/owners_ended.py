import subprocess
HEAD="""struct Cell { next: Option<ptr<Cell>>, payload: u8 }
struct Own { root: ptr<Cell>, room: Allocation, rule: LifetimeDomain, tag: u8 }
struct Pair { l: LifetimeDomain, a: Allocation }
sum Box { Empty, Full(Own), }
fn close(p: ptr<Cell>, a: Allocation, d: LifetimeDomain) -> u8 {
    let x = loan_read(d) { |s| let r = ref_from_ptr(read, p, s); read(r@payload) };
    let e = loan_exclusive_read(d) { |k| destroy(p, k) }; let f = erase_slot<Cell>(e); finalize_domain(d); deallocate(a, f); x }
fn shut(o: Own) -> u8 { let Own { root, room, rule, tag } = o; let x = close(root, room, rule); tag }
fn empty(b: Box) -> u8 { match b { Empty => { u8(0) }, Full(o) => { shut(o) }, } }
fn free1(g: OneBacking) -> unit { let OneBacking { allocation, raw } = g; deallocate(allocation, raw) }
fn pass(o: Own) -> Own { o }
fn pair() -> unit { unit }
"""
def two(body, k=2):
    s=body
    for i in range(k-1,-1,-1):
        clean="".join(f" let z{i}{j} = close(p{j}, a{j}, d{j});" for j in range(i))
        s=f"""match try_allocate_one<Cell>() {{ None => {{{clean} unit }}, Some(g{i}) => {{ let OneBacking {{ allocation: a{i}, raw: w{i} }} = g{i};
 let t{i} = into_slot<Cell>(w{i}); let d{i} = lifetime_domain(); let p{i} = loan_read(d{i}) {{ |s| initialize(t{i}, Cell {{ next: Option<ptr<Cell>>::None, payload: u8({i}) }}, s) }};
 {s} }}, }}"""
    return HEAD+"fn main() -> unit {\n"+s+"\n}\n"
own=lambda i:f"Own {{ root: p{i}, room: a{i}, rule: d{i}, tag: u8(3) }}"
cases={
 "ok close":("close(p0,a0,d0); close(p1,a1,d1); unit",1),
 "ok own":(f"shut({own(0)}); empty(Box::Full(pass({own(1)}))); unit",1),
 "ok read before":("let v = loan_read(d0) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) }; close(p0,a0,d0); close(p1,a1,d1); unit",1),
 "crossed domain":("close(p0,a0,d1); close(p1,a1,d0); unit",0),
 "crossed room":("close(p0,a1,d0); close(p1,a0,d1); unit",0),
 "crossed root":("close(p1,a0,d0); close(p0,a1,d1); unit",0),
 "crossed own":("shut(Own { root: p0, room: a1, rule: d0, tag: u8(1) }); shut(Own { root: p1, room: a0, rule: d1, tag: u8(1) }); unit",0),
 "same root twice":("close(p0,a0,d0); close(p0,a1,d1); unit",0),
 "twice":("close(p0,a0,d0); close(p0,a0,d0); close(p1,a1,d1); unit",0),
 "read after":("close(p0,a0,d0); let v = loan_read(d1) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) }; close(p1,a1,d1); unit",0),
 "leak":("close(p0,a0,d0); unit",0),
 "destroyed before":("let e = loan_exclusive_read(d0) { |k| destroy(p0, k) }; close(p0,a0,d0); close(p1,a1,d1); unit",0),
 "in loan":("let v = loan_read(d0) { |s| close(p0,a0,d0) }; close(p1,a1,d1); unit",0),
 "ref held":("let v = loan_read(d0) { |s| let r = ref_from_ptr(read, p0, s); close(p1,a1,d1); read(r@payload) }; close(p0,a0,d0); unit",1),
 "ref held own":("let v = loan_read(d1) { |s| let r = ref_from_ptr(read, p1, s); close(p1,a1,d1); read(r@payload) }; close(p0,a0,d0); unit",0),
 "two roots":("let d = d0; close(p0,a0,d); close(p1,a1,d1); unit",1),
 "pass then old":(f"let o = pass({own(0)}); close(p1,a1,d1); let v = loan_read(d0) {{ |s| let r = ref_from_ptr(read, p0, s); read(r@payload) }}; shut(o); unit",0),
 "pass keeps":(f"let o = pass({own(0)}); close(p1,a1,d1); let Own {{ root, room, rule, tag }} = o; let q = close(root, room, rule); unit",1),
 "pass crossed":("let o = pass(Own { root: p0, room: a1, rule: d0, tag: u8(1) }); let q = pass(Own { root: p1, room: a0, rule: d1, tag: u8(1) }); shut(o); shut(q); unit",0),
 "answer":("let x = close(p0,a0,d0); close(p1,a1,d1); assert(x == u8(0)); unit",1),
}
bad=0
for n,(b,ok) in cases.items():
    f="/tmp/neg/"+n.replace(' ','_')+".nl"; open(f,'w').write(two(b))
    r=[]
    for v in ("s42","p2","only4"):
        p=subprocess.run(["/tmp/"+v,"--check",f],capture_output=True,text=True); e=[l for l in p.stderr.splitlines() if 'error' in l]
        r.append((p.returncode, e[0].split(': ',1)[1][:60] if e else ''))
    a=subprocess.run(["/tmp/p2","--audit-summaries",f],capture_output=True,text=True).stdout.count("SUMMARY-WRONG\":{")
    print(n,ok,r,"WRONG" if a else ""); bad+= (r[2][0]==0)>(r[0][0]==0)
print("wrongly accepted",bad)
