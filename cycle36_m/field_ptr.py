"""A result that carries a ptr to a field of the root that it gives back.  usage: field_ptr.py NEWLANGC..."""
import sys,subprocess,tempfile,os
P='''struct In { v: u8 }
struct Ou { i: In, b: In }
struct Own { r: ptr<Ou>, a: Allocation, d: LifetimeDomain }
struct Res { r: ptr<Ou>, a: Allocation, d: LifetimeDomain, p: ptr<In> }
fn f(o: Own) -> Res {
  let Own { r: r, a: a, d: d } = o;
  let p = loan_read(d) { |s| let q = ref_from_ptr(write, r, s); ptr_from_ref(q@i) };
  Res { r: r, a: a, d: d, p: p }
}
fn main() -> u8 {
  match try_allocate_one<Ou>() {
    None => { u8(0) },
    Some(g) => {
      let OneBacking { allocation: m, raw: w } = g;
      let n = lifetime_domain();
      let c = into_slot<Ou>(w);
      let t = loan_read(n) { |s| initialize(c, Ou { i: In { v: u8(1) }, b: In { v: u8(2) } }, s) };
      let Res { r: r, a: a, d: d, p: p } = f(Own { r: t, a: m, d: n });
      BODY
    },
  }
}
'''
END='let e = loan_exclusive_read(d) { |x| destroy(r, x) }; finalize_domain(d); deallocate(a, erase_slot<Ou>(e)); '
W=lambda e,v:f'loan_read(d) {{ |s| {e}; store(q@{v[0]}, u8({v[1]})) }}; '
jp='let q = ref_from_ptr(read, p, s)'; ir='let q0 = ref_from_ptr(write, r, s); let q = q0@'
rd=lambda e:f'let z = loan_read(d) {{ |s| {e}; read(q@v) }}; '
A='let h: Array<u8, 4> = [u8(1); 4]; let y = read(h@[z]); '
at='let h = repeat_array<u8, 4>(u8(1)); '
C=[('end by the root',1,END+'u8(1)'),
('read by p',1,rd(jp)+END+'z'),
('end by the field ptr',0,END.replace('destroy(r, x)','destroy(p, x)').replace('erase_slot<Ou>','erase_slot<In>')+'u8(1)'),
('read by p after the end',0,'let e = loan_exclusive_read(d) { |x| destroy(r, x) }; '+rd(jp)+'finalize_domain(d); deallocate(a, erase_slot<Ou>(e)); z'),
('write 250 by the root, subtract from 3 what p holds',0,W(ir+'i','v3')+W(ir+'i',('v',250))+rd(jp)+END+'u8(3) - z'),
('write 3 by the root, subtract from 3 what p holds',1,W(ir+'i','v3')+rd(jp)+END+'u8(3) - z'),
('write 3 to the other field, subtract from 3 what p holds',0,W(ir+'i',('v',250))+W(ir+'b','v3')+rd(jp)+END+'u8(3) - z')]
for nm,ok,b in C:
    src=P.replace('BODY',b); f=tempfile.mktemp('.nl'); open(f,'w').write(src); o=[]
    for v in sys.argv[1:]:
        r=subprocess.run([v,'--check',f],capture_output=True,text=True,timeout=60); o.append('accept' if r.returncode==0 else (r.stderr+r.stdout).split(']')[0].split('[')[-1])
    print('good' if ok else 'bad ',nm,o)
    os.unlink(f)
