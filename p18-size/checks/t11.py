import itertools
exec(open('/tmp/p18/t8.py').read().split("for n,(D,g,b)")[0])
ST3='fn h(a: span<write,u8>) -> unit { if (usize(1) < len(a)) { store(element(a, usize(1)), u8(3)) } else { unit } }'
C9='let c = Array<u8,3>{u8(9),u8(9),u8(9)}; '
A={
'open':(ST3,C9+'loan_write(c) { |z| h(array_span(z)) }; '+R1('c'),C9+'if (n <= usize(3)) { loan_write(c) { |z| h(subspan(array_span(z), usize(0), n)) } } else { unit }; '+R1('c')),
'open, shorter':(ST3,C9+'if (n <= usize(3)) { if (usize(2) <= n) { loan_write(c) { |z| h(subspan(array_span(z), usize(0), n)) } } else { store_all(n) } } else { unit }; '+R1('c'),''),
'three':('sum E { A, B, C }\nfn h(e: ref<read,E>) -> usize { match e { A => { usize(3) }, B => { usize(3) }, C => { usize(9) }, } }','let e = E::A; let r = loan_read(e) { |x| h(x) };'+IX,'let e = E::C; let r = loan_read(e) { |x| h(x) };'+IX),
'some':('fn h(o: Option<usize>) -> usize { match o { None => { usize(9) }, Some(v) => { usize(3) }, } }','let r = h(Option<usize>::Some(n));'+IX,'let r = h(Option<usize>::None);'+IX),
}
del A['open, shorter']
for n,(D,g,b) in A.items():
    b0=[run('/tmp/p18/nloff',f(P(D,g),*q)) for q in Q(g,b)]
    print(n,[x[0] for x in b0],b0[0][1][11:120],'|',b0[1][1][11:120])
    def t(c): return c,any(subprocess.run(['/tmp/p18/nl_m3','--check','/dev/stdin'],input=f(P(D,g),*q),capture_output=True,text=True,env={**os.environ,'XC':'0','XF':','.join(map(str,c))}).returncode==0 for q in Q(g,b)[2:])
    with ThreadPoolExecutor(4) as e: 
        s1=[c for c,r in e.map(t,[(i,) for i in range(1,51)]) if r]; print('  ',s1)
        print('  ',[c for c,r in e.map(t,itertools.combinations([i for i in(6,7,8,10,11,12,13,16,19,20)],2)) if r and not any((x,) in s1 for x in c)])
