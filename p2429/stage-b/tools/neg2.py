import subprocess,sys
exec(open('/tmp/w/q/pre.py').read().split("P={}")[0])
FO="Some(q) => { let v = loan_read(d) { |s| let r = ref_from_ptr(read, q, s); read(r@v) }; unit }, };\n"
RD="let l = loan_read(d) { |s| let r = ref_from_ptr(read, p0, s); read(r@nx) }; match l { None => { unit }, "+FO
K="let c = loan_read(d) { |s| let r = ref_from_ptr(read, p0, s); read(r@on) }; "
END=lambda i:f"let e{i} = loan_exclusive_read(d) {{ |z| destroy(p{i}, z) }}; let r{i} = erase_slot<Node>(e{i}); deallocate(a{i}, r{i});\n"
SOME=L+'::Some'; N=L+'::None'
MK="let ld = if (c) { %s } else { %s }; "
P={
'unknown':(nodes(2,K+"if (c) { "+setl('p0','nx',SOME+'(p1)')+" unit } else { "+setl('p0','nx',N)+" unit };\n"+RD),'P3-UNKNOWN-PROVENANCE'),
'unknown-ended':(nodes(2,K+"if (c) { "+setl('p0','nx',SOME+'(p1)')+" unit } else { "+setl('p0','nx',N)+" unit };\n"+END(1)+RD,free=[0]),'P3-UNKNOWN-PROVENANCE'),
'ended':(nodes(2,setl('p0','nx',SOME+'(p1)')+END(1)+RD,free=[0]),'P3-STALE-POINTER'),
'ended-rewritten':(nodes(2,setl('p0','nx',N)+RD.replace('v ','v0 ')+setl('p0','nx',SOME+'(p1)')+END(1)+RD.replace('let l','let k').replace('match l','match k'),free=[0]),'P3-STALE-POINTER'),
'alias':(nodes(2,setl('p1','pv',SOME+'(p0)')+setl('p0','nx',N)+"let b = loan_read(d) { |s| let r = ref_from_ptr(read, p1, s); read(r@pv) }; match b { None => { unit }, Some(q) => { loan_read(d) { |s| let r = ref_from_ptr(write, q, s); store(r@nx, "+SOME+"(p1)) }; unit }, };\n"+END(1)+RD,free=[0]),'P3-STALE-POINTER'),
'callee':(nodes(2,setl('p0','nx',N)+"loan_read(d) { |s| let r = ref_from_ptr(write, p0, s); setn(r, "+SOME+"(p1)) };\n"+END(1)+RD,free=[0],fns="fn setn(n: ref<write, Node>, l: Option<ptr<Node>>) -> unit { store(n@nx, l); unit }\n"),'P3-STALE-POINTER'),
'loop':(nodes(2,setl('p0','nx',N)+END(1)+"loop (i = usize(0)) { if (i < usize(2)) { "+RD+setl('p0','nx',SOME+'(p1)')+"continue(i + usize(1)); } else { break unit; } };\n",free=[0]),'P3-UNKNOWN-PROVENANCE'),
'loop-carry':(nodes(2,END(1)+"loop (i = usize(0), l = "+N+") { if (i < usize(2)) { match l { None => { unit }, "+FO+"continue(i + usize(1), "+SOME+"(p1)); } else { break unit; } };\n",free=[0]),'P3-UNKNOWN-PROVENANCE'),
'loop-after':(nodes(2,setl('p0','nx',N)+END(1)+"loop (i = usize(0)) { if (i < usize(2)) { "+setl('p0','nx',SOME+'(p1)')+"continue(i + usize(1)); } else { break unit; } };\n"+RD,free=[0]),'P3-UNKNOWN-PROVENANCE'),
'formal':("struct Node { v: u16, pv: Option<ptr<Node>>, on: bool, nx: Option<ptr<Node>> }\nfn go(l: Option<ptr<Node>>, d: u8) -> u8 { match l { None => { d }, Some(q) => { let z = lifetime_domain(); let v = loan_read(z) { |s| let r = ref_from_ptr(read, q, s); read(r@v) }; finalize_domain(z); d }, } }\nfn main() -> unit { let o = go("+N+", u8(1)); unit }\n",'any'),
'type':(nodes(1,RD.replace('read(r@v) };','read(r@v) }; let w = v + u8(1);')),'any'),
'name':(nodes(1,RD.replace('read(r@v)','read(r@zz)')),'any'),
'leak-in-arm':(nodes(1,RD.replace('Some(q) => {','Some(q) => { let dd = lifetime_domain(); ')),'any'),
'free-in-arm':(nodes(2,RD.replace('Some(q) => {','Some(q) => { '+END(1)),free=[0]),'any'),
'end-target':(nodes(1,RD.replace('Some(q) => {','Some(q) => { let e = loan_exclusive_read(d) { |z| destroy(q, z) }; ')),'any'),
'exit':(nodes(1,RD.replace('Some(q) => {','Some(q) => { return unit; ')),'any'),
}
import re
for k,(s,w) in P.items():
  open('n2.nl','w').write(s); p=subprocess.run([sys.argv[1],'n2.nl'],capture_output=True,text=True); print('OK ' if p.returncode and (w in p.stderr) else '-- ',k,w,'ACCEPTED' if not p.returncode else p.stderr.splitlines()[0])
