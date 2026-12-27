import subprocess,sys,re
exe=sys.argv[1]
H='''struct P { a: u8, b: usize }
struct O { p: P, q: P }
fn setb(p: ref<write,P>, v: usize) -> unit { store(p@b, v) }
fn seta(p: ref<write,P>, v: u8) -> unit { store(p@a, v) }
fn setu(p: ref<write,usize>, v: usize) -> unit { store(p, v) }
fn mid(p: ref<write,P>, v: usize) -> unit { setb(p, v) }
fn swapf(p: ref<write,O>) -> unit { let k = read(p@p); store(p@q, k) }
'''
DIV='let now = read(q@b); usize(20) / now'
T={}
def fn(name,sig,body): T[name]=H+'fn f(%s) -> usize { %s }\nfn main() -> unit { unit }\n'%(sig,body)
G='if (i < len(t)) { if (j < len(t)) { let q = element(t, j); let old = read(q@b); if (old != usize(0)) { %s } else { usize(1) } } else { usize(2) } } else { usize(3) }'
S='t: span<write,P>, i: usize, j: usize, n: usize'
def g(name,w): fn(name,S,G%(w+DIV if '@@' not in w else w.replace('@@',DIV)))
def gp(name,w): # good
    g('+'+name,w)
g('same',"store(q@b, n); ")
g('other',"let p = element(t, i); store(p@b, n); ")
g('whole',"store(element(t, i), P { a: u8(1), b: n }); ")
g('call',"setb(element(t, i), n); "); g('mid',"mid(element(t, i), n); "); g('callf',"let p = element(t, i); setu(p@b, n); ")
g('replace',"let p = element(t, i); let z = replace(p@b, n); ")
g('arm',"if (n < usize(5)) { let p = element(t, i); store(p@b, n); } else { unit }; ")
g('loop1',"let z = loop (k = usize(0)) { if (k < n) { if (k < len(t)) { let p = element(t, k); store(p@b, k); continue(k + usize(1)); } else { break k; } } else { break k; } }; ")
g('loopin',"loop (k = usize(0)) { if (k < n) { let now = read(q@b); let z = usize(20) / now; store(q@b, k); if (k < usize(9)) { continue(k + usize(1)); } else { break z; } } else { break k; } } @@".replace(' @@','')+'@@' if 0 else "loop (k = usize(0)) { if (k < n) { let now = read(q@b); let z = usize(20) / now; store(q@b, k); if (k < usize(9)) { continue(k + usize(1)); } else { break z; } } else { break k; } }")
T['loopin']=H+'fn f(%s) -> usize { %s }\nfn main() -> unit { unit }\n'%(S,G%"loop (k = usize(0)) { if (k < n) { let now = read(q@b); let z = usize(20) / now; store(q@b, k); if (k < usize(9)) { continue(k + usize(1)); } else { break z; } } else { break k; } }")
T['+loopa']=T['loopin'].replace('store(q@b, k)','store(q@a, u8(0))')
fn('loopref','q: ref<write,P>, n: usize',"let old = read(q@b); if (old != usize(0)) { loop (k = usize(0)) { if (k < n) { let now = read(q@b); let z = usize(20) / now; store(q@b, k); if (k < usize(9)) { continue(k + usize(1)); } else { break z; } } else { break k; } } } else { n }")
T['+looprefa']=T['loopref'].replace('store(q@b, k)','store(q@a, u8(0))')
g('old2',"let v = n; let p = element(t, i); store(p@b, v); ")
g('copyel',"copy_elements(t, t); ")
g('otherread',"let p = element(t, i); let now = read(p@b); usize(20) / now ##")
T['otherread']=T['otherread'].split('##')[0].replace('usize(20) / now ','usize(20) / now')+T['otherread'].split('##')[1].replace(DIV,'',1)
gp('idx',"let p = element(t, j); let now = read(p@b); usize(20) / now ##"); T['+idx']=T['+idx'].split('##')[0]+T['+idx'].split('##')[1].replace(DIV,'',1)
gp('arma',"if (n < usize(5)) { let p = element(t, i); store(p@a, u8(3)); } else { unit }; ")
gp('loopa2',"let z = loop (k = usize(0)) { if (k < n) { if (k < len(t)) { let p = element(t, k); store(p@a, u8(1)); continue(k + usize(1)); } else { break k; } } else { break k; } }; ")
gp('a',"let p = element(t, i); store(p@a, u8(3)); ")
fn('whole read','t: span<write,P>, i: usize, n: usize','if (i < len(t)) { let q = element(t, i); let k = read(q); let o = k@b; if (o != usize(0)) { store(q@b, n); let now = read(q@b); usize(20) / now } else { n } } else { n }')
T['+whole read']=T['whole read'].replace('store(q@b, n)','store(q@a, u8(0))')
fn('+back','t: span<write,P>, i: usize, n: usize','if (i < len(t)) { let q = element(t, i); let k = read(q); let P { a, b } = k; if (b != usize(0)) { store(q, P { a: u8(1), b: b }); let now = read(q@b); usize(20) / now } else { n } } else { n }')
T['back']=T['+back'].replace('b: b }','b: n }')
fn('back other','t: span<write,P>, i: usize, j: usize, n: usize','if (i < len(t)) { if (j < len(t)) { let q = element(t, i); let p = element(t, j); let o = read(p@b); if (o != usize(0)) { let k = read(q); let P { a, b } = k; store(p, P { a: u8(1), b: b }); let now = read(p@b); usize(20) / now } else { n } } else { n } } else { n }')
NN='let old = read(q@q); let o = old@b; if (o != usize(0)) { %s let r = read(q@q); let now = r@b; usize(20) / now } else { usize(1) }'
fn('+nest','t: span<write,O>, i: usize, n: usize','if (i < len(t)) { let q = element(t, i); '+NN%'let z = P { a: u8(1), b: n }; store(q@p, z);'+' } else { n }')
fn('nest','t: span<write,O>, i: usize, n: usize','if (i < len(t)) { let q = element(t, i); '+NN%'let z = P { a: u8(1), b: n }; store(q@q, z);'+' } else { n }')
fn('nestcall','t: span<write,O>, i: usize, n: usize','if (i < len(t)) { let q = element(t, i); '+NN%'swapf(q);'+' } else { n }')
# aliased arguments
T['alias']=H+'fn g(p: ref<write,P>, q: ref<write,P>, n: usize) -> usize { let old = read(q@b); if (old != usize(0)) { store(p@b, n); let now = read(q@b); usize(20) / now } else { n } }\nfn f(t: span<write,P>, i: usize, j: usize, n: usize) -> usize { if (i < len(t)) { if (j < len(t)) { g(element(t, i), element(t, j), n) } else { n } } else { n } }\nfn main() -> unit { unit }\n'
T['alias1']=H+'fn g(p: ref<write,P>, q: ref<write,P>, n: usize) -> usize { let old = read(q@b); if (old != usize(0)) { store(p@b, n); let now = read(q@b); usize(20) / now } else { n } }\nfn f(c: P, n: usize) -> usize { let x = c; loan_write(x) { |w| g(w, w, n) } }\nfn main() -> unit { unit }\n'
T['aliasspan']=H+'fn g(s: span<write,P>, t: span<write,P>, n: usize) -> usize { if (usize(0) < len(s)) { if (usize(0) < len(t)) { let q = element(t, usize(0)); let old = read(q@b); if (old != usize(0)) { let p = element(s, usize(0)); store(p@b, n); let now = read(q@b); usize(20) / now } else { n } } else { n } } else { n } }\nfn f(t: span<write,P>, n: usize) -> usize { g(t, t, n) }\nfn main() -> unit { unit }\n'
T['+aliasspana']=T['aliasspan'].replace('store(p@b, n)','store(p@a, u8(0))')
T['+aliasa']=T['alias1'].replace('store(p@b, n)','store(p@a, u8(0))')
ok=0
for k,s in T.items():
    open('x.nl','w').write(s)
    r=subprocess.run([exe,'--check','x.nl'],capture_output=True,text=True)
    m=re.search(r'\[(.*?)\]: (.*)',r.stderr); want=k[0]=='+'
    d=m.group(1) if m and r.returncode else ''
    bad=(r.returncode==0)!=want or (not want and 'DIVISION' not in d)
    print('%-3s %-14s %d %s'%('!!' if bad else '',k,r.returncode,(d+' '+m.group(2)[:80]+' '+r.stderr.split(':')[1]+':'+r.stderr.split(':')[2]) if d else ''))
