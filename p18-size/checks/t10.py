exec(open('/tmp/p18/t8.py').read().split("for n,(D,g,b)")[0])
def cnt(D,*c):
    p=subprocess.run(['/tmp/p18/nl_e3','--check','/dev/stdin'],input=f(D,*c),capture_output=True,text=True,env={**os.environ,'XR':'1','XC':'0'}); return p.stderr[:260]
S='sum E { A(usize), B(usize) }\n'
g='let e = E::A(usize(1)); loan_write(e) { |x| h(x) };'
print(cnt(S+'fn h(p: ref<write,E>) -> unit { store(p, E::B(usize(1))) }',g,g))
print(cnt(S+'fn h(p: ref<write,E>) -> unit { match p { A(w) => { store(w, usize(2)) }, B(w) => { unit }, } }',g,g))
print(cnt('sum E { A, B }\nfn h(p: ref<write,E>) -> unit { store(p, E::B) }',g.replace('(usize(1))',''),g.replace('(usize(1))','')))
print(cnt('fn h(p: ref<write,usize>) -> unit { store(p, usize(2)) }',*['let e = E::A(usize(1)); loan_write(e) { |x| match x { A(w) => { h(w) }, B(w) => { unit }, } };'.replace('E::',S and 'E::')]*2) if 0 else '')
