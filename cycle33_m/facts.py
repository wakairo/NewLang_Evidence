import subprocess,sys
N=sys.argv[1]
C={
'前の値':'fn f(s: ref<write,u8>, v: u8) -> u8 { replace(s, v) }\nfn main() -> unit { let v = u8(3); let o = loan_write(v) { |w| f(w, u8(7)) }; let z = o + u8(200); unit }',
'置いた値':'fn f(s: ref<write,u8>, v: u8) -> unit { store(s, v) }\nfn main() -> unit { let v = u8(3); loan_write(v) { |w| f(w, u8(7)) }; let z = v + u8(200); unit }',
'書かない引数':'fn f(s: ref<read,u8>) -> u8 { read(s) }\nfn main() -> unit { let v = u8(3); let o = loan_read(v) { |w| f(w) }; let z = v + u8(200); unit }',
'読んだ値を返す':'fn f(s: ref<read,u8>) -> u8 { read(s) }\nfn main() -> unit { let v = u8(3); let o = loan_read(v) { |w| f(w) }; let z = o + u8(200); unit }',
'積の欄の組':'struct P { a: u8, b: u8 }\nfn f(a: u8, b: u8) -> P { P { a: b, b: a } }\nfn main() -> unit { let P { a, b } = f(u8(3), u8(250)); let z = b + u8(200); unit }',
'bool が比べの答え':'fn f(a: u8, b: u8) -> bool { a < b }\nfn g(a: u8) -> u8 { if (f(a, u8(50))) { a + u8(200) } else { u8(0) } }\nfn main() -> unit { let z = g(u8(3)); unit }',
'直和の腕と範囲':'fn f(a: u8) -> Option<u8> { if (a < u8(50)) { Option<u8>::Some(a) } else { Option<u8>::None } }\nfn g(a: u8) -> u8 { match f(a) { None => { u8(0) }, Some(x) => { x + u8(200) }, } }\nfn main() -> unit { let z = g(u8(3)); unit }',
'計算の式':'fn f(a: u8) -> u8 { a / u8(4) }\nfn main() -> unit { let z = f(u8(31)) - u8(2); unit }',
'和':'fn f(a: u8) -> u8 { if (a < u8(100)) { a + u8(1) } else { a } }\nfn main() -> unit { let z = f(u8(3)) + u8(200); unit }',
'2つの ref が重なる':'fn f(a: ref<write,u8>, b: ref<write,u8>) -> u8 { store(a, u8(9)); read(b) }\nfn main() -> unit { let v = u8(3); let o = loan_write(v) { |w| f(w, w) }; unit }',
'span の一部だけ書く':'fn f(s: span<write,u8>) -> unit { if (len(s) > usize(0)) { store(element(s, usize(0)), u8(1)) } else { unit } }\nfn main() -> unit { let a = Array<u8,4>{u8(1),u8(2),u8(3),u8(4)}; let z = loan_write(a) { |r| let s = array_span(r); f(s); read(element(s, usize(3))) + u8(200) }; unit }',
}
for k,s in C.items():
    open('/tmp/x.nl','w').write(s+'\n'); r=subprocess.run([N,'--trace-definition-proofs','/tmp/x.nl'],capture_output=True,text=True); o=r.stdout+r.stderr
    t=[l.split('\t') for l in o.split('\n') if l.count('\t')>=7 and l.split('\t')[0] in('main','g')]
    print(k,'|','受理' if r.returncode==0 else '断る','|',' / '.join(f'{x[0]}:{x[1]}-{x[2]}-{x[3]}' for x in t), '' if r.returncode==0 else [l for l in o.split('\n') if 'error' in l][0][-160:])
