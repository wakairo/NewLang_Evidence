s=open('g.py').read()
i=s.index("def run(t,f"); exec(s[:i])
S="struct M { k: u8 }\nstruct Ms { r: ptr<M>, a: Allocation, d: LifetimeDomain }\n"
small=S+"fn small(g: OneBacking) -> Ms { let OneBacking { allocation, raw } = g; let d = lifetime_domain(); let s = into_slot<M>(raw); let q = loan_read(d) { |t| initialize(s, M { k: u8(1) }, t) }; Ms { r: q, a: allocation, d: d } }\n"
H="struct H { o: Own, z: u8 }\n"
put=H+"fn put(h: ref<write, H>, o: Own) -> Own { replace(h@o, o) }\n"
put2=H+"fn put(h: ref<write, Own>, o: Own) -> Own { replace(h, o) }\n"
m="{ unit } //%s"
P={'small':(EX+small,"let c = %s; unit"),'put':(EX+put,"let c = %s; unit"),'put2':(EX+put2,"let c = %s; unit")}
exec(s[i:].replace('print(l, t','print(l, r.stderr[:300], t'))
