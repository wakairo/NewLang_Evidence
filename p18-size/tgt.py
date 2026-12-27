import subprocess,sys,os
A8='let g = Array<u8,8>{u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0)}; '
IX=' let q = loan_read(g) { |z| read(element(array_span(z), r)) };'
W='struct W { size: usize, other: usize }\n'
C={ # name: (declarations, good call, bad call)
'98 caller knows an order':('fn h(m: usize, n: usize) -> usize { if (m <= n) { usize(3) } else { usize(9) } }','if (m <= n) { let r = h(m, n);'+IX+' unit } else { unit };','let r = h(m, n);'+IX),
'98 two levels':('fn k(m: usize, n: usize) -> usize { if (m <= n) { usize(3) } else { usize(9) } }\nfn h(m: usize, n: usize) -> usize { k(m, n) }','if (m <= n) { let r = h(m, n);'+IX+' unit } else { unit };','let r = h(m, n);'+IX),
'98 length':('fn h(s: span<read,u8>, n: usize) -> usize { if (n <= len(s)) { usize(3) } else { usize(9) } }','let v = loan_read(g) { |z| let s = subspan(array_span(z), usize(0), n % usize(9)); let r = h(s, len(s)); read(element(array_span(z), r)) };','let v = loan_read(g) { |z| let s = subspan(array_span(z), usize(0), n % usize(9)); let r = h(s, m); read(element(array_span(z), r)) };'),
'40 length value':('fn h(s: span<read,u8>) -> usize { len(s) }','let v = loan_read(g) { |z| let s = subspan(array_span(z), usize(0), usize(3)); let r = h(s); read(element(array_span(z), r)) };','let v = loan_read(g) { |z| let s = subspan(array_span(z), usize(0), usize(8)); let r = h(s); read(element(array_span(z), r)) };'),
'20 span start':('fn h(a: span<write,u8>, b: span<read,u8>) -> usize { if (len(a) > usize(0) && len(b) > usize(0)) { store(element(a, usize(0)), u8(3)); usize(read(element(b, usize(0)))) } else { usize(0) } }','let v = loan_write(g) { |z| let s = array_span(z); store(element(s, usize(4)), u8(3)); let r = h(subspan(s, usize(0), usize(2)), subspan(s, usize(4), usize(2))); read(element(s, r)) };','let v = loan_write(g) { |z| let s = array_span(z); store(element(s, usize(4)), u8(9)); let r = h(subspan(s, usize(0), usize(2)), subspan(s, usize(4), usize(2))); read(element(s, r)) };'),
'24 absent variant':('fn h(o: Option<usize>) -> usize { match o { None => { usize(9) }, Some(v) => { if (v < usize(8)) { v } else { usize(1) } }, } }','let o = if (n < usize(3)) { Option<usize>::Some(n) } else { Option<usize>::Some(usize(2)) }; let r = h(o);'+IX,'let o = if (n < usize(3)) { Option<usize>::Some(n) } else { Option<usize>::None }; let r = h(o);'+IX),
'43 payload facts':('fn h(o: Option<usize>) -> usize { match o { None => { usize(1) }, Some(v) => { v }, } }','let o = if (n < usize(3)) { Option<usize>::Some(n) } else { Option<usize>::None }; let r = h(o);'+IX,'let o = if (n < usize(30)) { Option<usize>::Some(n) } else { Option<usize>::None }; let r = h(o);'+IX),
'33 parent':(W+'fn h(p: ref<write,W>, f: ref<write,usize>) -> usize { store(p@size, usize(3)); store(f, usize(9)); read(p@size) }','let a = W { size: usize(1), other: usize(1) }; let r = loan_write(a) { |x| h(x, x@other) };'+IX,'let a = W { size: usize(1), other: usize(1) }; let r = loan_write(a) { |x| h(x, x@size) };'+IX),
'97 live loan':('fn h(a: ref<write,usize>) -> unit { store(a, usize(9)) }','let c = usize(3); loan_write(c) { |z| h(z) };','let c = usize(3); loan_write(c) { |z| loan_exclusive_read(c) { |y| h(z) } };'),
'99 excluded zero':('fn h(x: usize) -> usize { x }','if (n != usize(0)) { let r = h(n); let q = usize(9) / r; unit } else { unit };','let r = h(n); let q = usize(9) / r;'),
'93 excluded ones':('fn h(x: usize) -> usize { x }','if (n != usize(18446744073709551615)) { let r = h(n); let q = r + usize(1); unit } else { unit };','let r = h(n); let q = r + usize(1);'),
}
exe=sys.argv[1]; env=dict(os.environ,XC='0')
def run(t,**e):
    p=subprocess.run([exe,'--check','/dev/stdin'],input=t,capture_output=True,text=True,env={**env,**e}); return p.returncode,p.stderr.strip()[:110]
f=lambda D,*b:D+'\nfn t(n: usize, m: usize) -> unit {\n'+A8+'\n'+'\n'.join('{ '+x+' unit };' for x in b)+'\nunit }\nfn main() -> unit { unit }\n'
bad=0
for n,(D,g,b) in C.items():
    o=[run(f(D,*q),**e)[0] for q in((g,),(b,),(g,b),(b,g)) for e in({'NEWLANG_ANSWERS':'off'},{},{'NEWLANG_ANSWERS':'check'})]
    ok=all(o[i]==o[i+1]==o[i+2] for i in(0,3,6,9)); bad+=not ok
    if '-v' in sys.argv or not ok: print('  ' if ok else '!!',n,o, run(f(D,g),NEWLANG_ANSWERS='off')[1] if o[0] else '')
print('食い違い',bad)
