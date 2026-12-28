import subprocess,sys
K=sys.argv[1]
G=lambda b:'export(c) fn go(n: usize, m: usize, c: bool) -> usize { '+b+' }\n'
P='struct P { i: usize, j: usize }\n'
ex={
'値':"fn f(n: usize, m: usize, c: bool) -> usize { if (c) { return n; } else { unit }; m }\n"+G("let r = f(n, m, c); if (n > usize(3)) { usize(9) / r } else { usize(0) }"),
'定数':"fn f(n: usize, c: bool) -> usize { if (c) { return usize(4); } else { unit }; n }\n"+G("usize(9) / f(n, c)"),
'場所':P+"fn f(a: ref<write,P>, n: usize, c: bool) -> unit { if (c) { store(a@i, usize(4)); return unit; } else { unit }; store(a@i, n) }\n"+G("let p = P { i: n, j: m }; let r = loan_write(p) { |w| f(w, n, c); usize(9) / read(w@i) }; r"),
'差':"fn f(n: usize, m: usize, c: bool) -> usize { if (c) { return m; } else { unit }; if (n < m) { n } else { m } }\n"+G("n - f(n, m, c)"),
'差2':"fn f(n: usize, m: usize, c: bool) -> usize { if (c) { return n; } else { unit }; m }\n"+G("n - f(n, m, c)"),
'差3':"fn f(n: usize, m: usize, c: bool) -> usize { if (c) { return m; } else { unit }; n }\n"+G("n - f(n, m, c)"),
}
S='sum V { A(usize), B, }\n'
M=lambda u:'match '+u+' { A(w) => { n - w }, B => { usize(0) }, }'
ex|={'中身':S+"fn f(n: usize, m: usize, c: bool) -> V { if (c) { return V::A(n); } else { unit }; V::A(m) }\n"+G(M('f(n, m, c)')),
'中身2':S+"fn f(n: usize, m: usize, c: bool) -> V { if (c) { return V::A(m); } else { unit }; V::A(n) }\n"+G(M('f(n, m, c)'))}
T='struct T { h: usize }\n'
ex|={'読んだ値':T+"fn f(a: ref<write,T>, n: usize, c: bool) -> usize { if (c) { return n; } else { unit }; let v = read(a@h); store(a@h, usize(0)); v }\n"+G("let t = T { h: m }; let k = loan_write(t) { |w| f(w, n, c) }; n - k"),
'商':"fn f(n: usize, m: usize, c: bool) -> usize { if (c) { return n; } else { unit }; m / usize(2) }\n"+G("n - f(n, m, c)"),
'和':"fn f(n: usize, m: usize, c: bool) -> usize { if (c) { return n; } else { unit }; if (m < usize(9)) { m + usize(1) } else { usize(1) } }\n"+G("n - f(n, m, c)"),
'ほかの物を呼ぶ':"fn h(n: usize, m: usize) -> usize { if (n < m) { n } else { m } }\nfn f(n: usize, m: usize, c: bool) -> usize { if (c) { return n; } else { unit }; h(m, m) }\n"+G("n - f(n, m, c)"),
'中身の商':S+"fn f(n: usize, m: usize, c: bool) -> V { if (c) { return V::A(n); } else { unit }; V::A(m / usize(2)) }\n"+G(M('f(n, m, c)')),
'欄の商':P+"fn f(n: usize, m: usize, c: bool) -> P { if (c) { return P { i: n, j: m }; } else { unit }; P { i: m / usize(2), j: n } }\n"+G("let P { i: a, j: b } = f(n, m, c); n - a"),
}
for k,s in ex.items():
    open('/tmp/w/clean/e.nl','w').write(s); r=subprocess.run([K,'--check','/tmp/w/clean/e.nl'],capture_output=True,text=True)
    print(k,r.returncode,(r.stdout+r.stderr).split('\n')[0][:140])
