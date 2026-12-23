import subprocess,sys
exec(open('/tmp/w/q/pre.py').read().split("P={}")[0])
FO="Some(q) => { let v = loan_read(d) { |s| let r = ref_from_ptr(read, q, s); read(r@v) }; unit }, };\n"
RD="let l = loan_read(d) { |s| let r = ref_from_ptr(read, p0, s); read(r@nx) }; match l { None => { unit }, "+FO
P={'none-follow':nodes(1,RD),
'sub':nodes(2,setl('p0','nx',L+'::Some(p1)')+"loan_read(d) { |s| let r = ref_from_ptr(write, p0, s); sf(r@nx); unit };\n"+RD.replace("None => { unit }","None => { unit }"),fns="fn sf(r: ref<write, Option<ptr<Node>>>) -> unit { store(r, Option<ptr<Node>>::None); unit }\n"),
'cp':nodes(2,setl('p0','nx',L+'::Some(p1)')+"loan_read(d) { |s| let r = ref_from_ptr(write, p1, s); let z = ref_from_ptr(read, p0, s); sf(r@pv, z@nx); unit };\n"+RD.replace('p0','p1').replace('@nx','@pv'),fns="fn sf(r: ref<write, Option<ptr<Node>>>, z: ref<read, Option<ptr<Node>>>) -> unit { store(r, read(z)); unit }\n"),
'sw':nodes(2,setl('p0','nx',L+'::Some(p1)')+"loan_read(d) { |s| let r = ref_from_ptr(write, p1, s); let z = ref_from_ptr(write, p0, s); sw(r, z); unit };\n"+RD.replace('p0','p1'),fns="fn sw(a: ref<write, Node>, b: ref<write, Node>) -> unit { let t = read(a@nx); let u = read(b@nx); store(a@nx, u); store(b@nx, t); unit }\n"),
'unl':nodes(3,setl('p1','nx',L+'::Some(p2)')+setl('p1','pv',L+'::Some(p0)')+"loan_read(d) { |s| let m = ref_from_ptr(read, p1, s); unl(m, s); unit };\n"+RD,fns="fn unl(m: ref<read, Node>, s: ref<read, LifetimeDomain>) -> unit { let n = read(m@nx); let b = read(m@pv); match n { None => { unit }, Some(q) => { let w = ref_from_ptr(write, q, s); store(w@pv, b); unit }, }; match b { None => { unit }, Some(q) => { let w = ref_from_ptr(write, q, s); store(w@nx, n); unit }, }; unit }\n"),
}
for k,s in P.items():
  open('k.nl','w').write(s); p=subprocess.run([sys.argv[1],'k.nl'],capture_output=True,text=True); print(k,'ok' if not p.returncode else p.stderr.splitlines()[0])
