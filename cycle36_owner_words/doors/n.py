s=open('g.py').read()
i=s.index("def run(t,f"); exec(s[:i])
K="fn keep(s: ref<write,Maybe>, o: Own) -> unit { match replace(s, Maybe::Yes(o)) { No => { unit }, Yes(x) => { close(x) }, } }\n"
K2="fn giveback(s: ref<write,Maybe>, o: Own) -> u8 { match replace(s, Maybe::Yes(o)) { No => { u8(0) }, Yes(x) => { close(x); u8(1) }, } }\n"
K3="fn put(s: ref<write,Maybe>, o: Own) -> Maybe { replace(s, Maybe::Yes(o)) }\n"
K4="fn out(s: ref<write,Maybe>) -> Maybe { replace(s, Maybe::No) }\n"
good="match t { No => { unit }, Yes(x) => { close(x) }, }"
bad="match t { No => { unit }, Yes(x) => { let z = x; unit }, }"
P={}
def add(n,k,c):
    for w,e in (('ok',good),('bad',bad)): P[n+'_'+w]=(EX+k,alloc1("let t = Maybe::No; "+c+e+"; let c = %s; unit"))
add('keep',K,"loan_write(t) { |w| keep(w, own(g, u8(1))) }; ")
add('giveback',K2,"let n = loan_write(t) { |w| giveback(w, own(g, u8(1))) }; ")
add('put',K3,"let u = loan_write(t) { |w| put(w, own(g, u8(1))) }; match u { No => { unit }, Yes(x) => { close(x) }, }; ")
add('out',K3+K4,"let u = loan_write(t) { |w| put(w, own(g, u8(1))) }; match u { No => { unit }, Yes(x) => { close(x) }, }; let v = loan_write(t) { |w| out(w) }; match v { No => { unit }, Yes(x) => { close(x) }, }; ")
exec(s[i:].replace('print(l, t','print(l, r.stderr[:300], t'))
