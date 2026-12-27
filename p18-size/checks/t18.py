exec(open('/tmp/p18/t8.py').read().split("for n,(D,g,b)")[0])
S='sum E { A(usize), B(usize) }\n'
A={'w match':(S+'fn h(p: ref<write,E>) -> usize { match p { A(v) => { usize(1) }, B(v) => { usize(2) }, } }','let e = E::A(usize(1)); let r = loan_write(e) { |x| h(x) };','let e = E::A(usize(1)); let r = loan_write(e) { |x| match x { A(w) => { let k = h(x); let q = read(w); k }, B(w) => { usize(1) }, } };'),
'w match store':(S+'fn h(p: ref<write,E>) -> usize { match p { A(v) => { store(v, usize(3)); usize(1) }, B(v) => { usize(2) }, } }','let e = E::A(usize(1)); let r = loan_write(e) { |x| h(x) };','let e = E::A(usize(1)); let r = loan_write(e) { |x| match x { A(w) => { let k = h(x); let q = read(w); k }, B(w) => { usize(1) }, } };'),
'no payload':('sum E { A, B(usize) }\nfn mk(n: usize) -> E { if (n < usize(1)) { E::A } else { E::B(usize(1)) } }\nfn h(p: ref<write,E>) -> unit { store(p, E::A) }','let e = mk(n); loan_write(e) { |x| h(x) };','let e = mk(n); loan_write(e) { |x| match x { A => { unit }, B(w) => { h(x); let q = read(w); unit }, } };'),
}
for n,(D,g,b) in A.items():
    b0=[run('/tmp/p18/nloff',f(P(D,g),*q)) for q in Q(g,b)]; c=[run('/tmp/p18/nl_h',f(P(D,g),*q)) for q in Q(g,b)]
    print(n,[x[0] for x in b0],[x[0] for x in c],b0[0][1][11:120],'|',b0[1][1][11:120],[i for i in range(1,51) if any(subprocess.run(['/tmp/p18/nl_m3','--check','/dev/stdin'],input=f(P(D,g),*q),capture_output=True,text=True,env={**os.environ,'XC':'0','XF':str(i)}).returncode==0 for q in Q(g,b)[1:])])
