s=open('g.py').read()
i=s.index("def run(t,f"); exec(s[:i])
S="struct M { k: u8 }\nstruct Ms { r: ptr<M>, a: Allocation, d: LifetimeDomain }\n"
small=S+"fn small(g: OneBacking) -> Ms { let OneBacking { allocation, raw } = g; let d = lifetime_domain(); let s = into_slot<M>(raw); let q = loan_read(d) { |t| initialize(s, M { k: u8(1) }, t) }; Ms { r: q, a: allocation, d: d } }\n"
H="struct H { o: Own, z: u8 }\n"
put=H+"fn put(h: ref<write, H>, o: Own) -> Own { replace(h@o, o) }\n"
put2=H+"fn put(h: ref<write, Own>, o: Own) -> Own { replace(h, o) }\n"
m="{ unit } //%s"

SM="let Ms { r, a, d } = small(%s); let x = loan_exclusive_read(d) { |w| destroy(r, w) }; "
ok="deallocate(a, erase_slot<M>(x)); finalize_domain(d)"
leak="finalize_domain(d); let z = a; unit"
mk=S+"sum Mm { No, Yes(Ms), }\nfn small(v: u8) -> Mm { match try_allocate_one<N>() { None => { Mm::No }, Some(g) => { let OneBacking { allocation, raw } = g; let d = lifetime_domain(); let s = into_slot<M>(raw); let q = loan_read(d) { |t| initialize(s, M { k: v }, t) }; Mm::Yes(Ms { r: q, a: allocation, d: d }) }, } }\n"
call2="match small(u8(1)) { No => { unit }, Yes(m) => { let Ms { r, a, d } = m; let x = loan_exclusive_read(d) { |w| destroy(r, w) }; "+"%s }, }; let c = "
P={}
for nm,fin in (('whole',ok),('asN',"deallocate(a, erase_slot<N>(x)); finalize_domain(d)"),('reN',"let y = into_slot<N>(erase_slot<M>(x)); deallocate(a, erase_slot<N>(y)); finalize_domain(d)")):
    P['recv_'+nm]=(EX+small,alloc1(SM%"g"+fin+"; let c = %s; unit"))
    P['made_'+nm]=(EX+mk,call2%fin+"%s; unit")
exec(s[i:].replace('print(l, t','print(l, r.stderr[:300], t'))
