# unchecked-axis probe: a function (or inline body) borrows with/without `unchecked`, follows a link, writes; the caller then trusts a value.
import itertools,subprocess,sys,os,concurrent.futures as cf
NL="/tmp/new/b/newlangc"; out="/tmp/u/w"; os.makedirs(out,exist_ok=True)
H="""struct N { k: u8, next: Option<ptr<N>> }
fn getr(r: ref<read,N>) -> u8 { read(r@k) }
fn getk(p: ptr<N>, s: ref<read,LifetimeDomain>) -> u8 { let r = %sref_from_ptr(read, p, s); read(r@k) }
fn link(r: ref<read,N>) -> Option<ptr<N>> { read(r@next) }
fn setk(p: ptr<N>, v: u8, s: ref<read,LifetimeDomain>) -> unit { let w = ref_from_ptr(write, p, s); store(w@k, v) }
fn setn(p: ptr<N>, t: ptr<N>, s: ref<read,LifetimeDomain>) -> unit { let w = ref_from_ptr(write, p, s); let o = replace(w@next, Option<ptr<N>>::Some(t)); unit }
"""
# p, q: pointers in the same Domain; bodies of act(p,q,c,s)
LINK={"field":"read(r@next)","call":"link(r)"}
WRITE={"inline":"let w = ref_from_ptr(write, n, s); store(w@k, V)","call":"setk(n, V, s)"}
PRE={"none":"","arm":"if (c) { setn(q, p, s) } else { unit }; ","armfollow":"if (c) { let r1 = UNref_from_ptr(read, q, s); let z = read(r1@k); setn(q, p, s) } else { unit }; ","always":"setn(q, p, s); "}
def act(un,pre,ln,wr): return ("fn act(p: ptr<N>, q: ptr<N>, c: bool, s: ref<read,LifetimeDomain>) -> unit { "+PRE[pre].replace("UN",un)+
 f"match {{ let r = {un}ref_from_ptr(read, q, s); {LINK[ln]} }} {{ None => {{ unit }}, Some(n) => {{ {WRITE[wr]}; unit }}, }}; unit }}\n")
PICK={"a":"a","if":"if (c) { a } else { b }"}
READ={"getk":"getk(P, s)","getr":"let r = UNref_from_ptr(read, P, s); getr(r)","field":"let r = UNref_from_ptr(read, P, s); read(r@k)","ret":"let r = UNref_from_ptr(read, P, s); let v = getr(r); let y = v; y"}
def prog(un,pre,ln,wr,tgt,rd,v):
 body=f"loan_read(d) {{ |s| act(a, b, c, s); unit }}; let p = {PICK[tgt]}; let x = loan_read(d) {{ |s| {READ[rd].replace('UN',un).replace('P',"p")} }}; let t = Array<u8,4> {{ u8(1), u8(2), u8(3), u8(4) }}; let u = loan_read(t) {{ |z| read(element(array_span(z), usize(x))) }};"
 e=lambda n:f"let z{n} = loan_exclusive_read(d) {{ |x| destroy({n}, x) }}; deallocate(m{n}, erase_slot<N>(z{n})); "
 mk=lambda n,l:f"let OneBacking {{ allocation: m{n}, raw: w{n} }} = g{n}; let e{n} = into_slot<N>(w{n}); let {n} = loan_read(d) {{ |s| initialize(e{n}, N {{ k: u8(1), next: {l} }}, s) }}; "
 return (H%un+act(un,pre,ln,wr).replace("V",f"u8({v})")+"export(c) fn go(c: bool) -> u8 { let d = lifetime_domain(); let out = match try_allocate_one<N>() { None => { u8(0) }, Some(ga) => { "+mk("a","Option<ptr<N>>::None")+
 "match try_allocate_one<N>() { None => { "+e("a")+"u8(0) }, Some(gb) => { "+mk("b","Option<ptr<N>>::None")+body+e("a")+e("b")+"u }, } }, }; finalize_domain(d); out }\n")
DRV='#include <stdbool.h>\n#include <stdint.h>\nuint8_t go(bool);int main(){go(0);go(1);return 0;}'
open("/tmp/u/drv.c","w").write(DRV)
def run(a):
 k=",".join(map(str,(a[0].strip() or "-",)+a[1:])); f=f"{out}/{k.replace(',','_')}"; open(f+".nl","w").write(prog(*a))
 r=subprocess.run([NL,"--check",f+".nl"],capture_output=True,text=True,timeout=20)
 if r.returncode: return k,"REFUSED",r.stderr.split("]")[0].split("[")[-1]
 r=subprocess.run([NL,"--emit-c-library",f,f+".nl"],capture_output=True,text=True)
 if r.returncode: return k,"NOC",r.stderr[:120]
 r=subprocess.run(["gcc-14","-O1","-fsanitize=address,undefined","-fno-sanitize-recover=all",f+".c","/tmp/u/drv.c","-o",f+".x"],capture_output=True,text=True)
 if r.returncode: return k,"CCFAIL",r.stderr[:200]
 r=subprocess.run([f+".x"],capture_output=True,text=True,timeout=10)
 return k,"OK" if r.returncode==0 else "FALSE-ACCEPT",r.stderr.replace("\n"," ")[:120]
A=[a for a in itertools.product(["","unchecked "],PRE,LINK,WRITE,PICK,READ,[3,200])]
with cf.ThreadPoolExecutor(8) as ex: R=list(ex.map(run,A))
open("/tmp/u/results.txt","w").write("\n".join("\t".join(r) for r in R))
import collections
print(len(R)); c=collections.Counter((r[0].split(",")[0],"v="+r[0].split(",")[-1],r[1],r[2][:60] if r[1]!="OK" else "") for r in R)
for k,v in sorted(c.items()): print(v,k)
