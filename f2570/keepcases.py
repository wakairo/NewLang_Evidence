import subprocess,sys,re
# 書いていない欄の事実（#2569）の手書きの例。 !!! は断るはずなのに受理（「持つ配列、別の束ね」は、呼出しの検査が守る。keepheap.py で確かめる）、残 は受理が望ましい形
S='struct Q { u: u8, v: u8 }\nstruct P { x: u8, y: u8, q: Q }\nsum T { A(u8), B, C(u8) }\nstruct Buf { data: HeapArray<P>, used: usize }\nunchecked extern(c) fn poke(s: span<write,u8>) -> unit;\n'
g='if (read(e@x) == u8(0)) { return u8(0); } else { unit }; '
H='if (i < len(s) && j < len(s)) { let e = element(s, i); '
E=' } else { u8(0) } }\n'
sig='fn f(s: span<write,P>, t: span<write,P>, i: usize, j: usize, n: u8) -> u8 { '
C={
# 名前: (本体, 受理してよいか)
'別の範囲の同じかもしれない要素へ':(sig+H+g+'if (j < len(t)) { let d = element(t, j); store(d@x, n) } else { unit }; u8(1) / read(e@x)'+E,0),
'別の範囲のほかの欄へ':(sig+H+g+'if (j < len(t)) { let d = element(t, j); store(d@y, n) } else { unit }; u8(1) / read(e@x)'+E,1),
'部分の範囲から':(sig+H+g+'let m = subspan(s, usize(0), i); if (usize(0) < len(m)) { let d = element(m, usize(0)); store(d@x, n) } else { unit }; u8(1) / read(e@x)'+E,None),
'部分の範囲、同じかもしれない':(sig+H+g+'let m = subspan(s, usize(0), len(s)); if (j < len(m)) { let d = element(m, j); store(d@x, n) } else { unit }; u8(1) / read(e@x)'+E,0),
'くり返しの前の周の番号':(sig+H+'loop (k = usize(0)) { if (k < len(s)) { let d = element(s, k); if (usize(0) < k) { let z = u8(1) / read(d@x); unit } else { unit }; if (read(d@x) == u8(0)) { return u8(0); } else { unit }; continue(k + usize(1)); } else { break unit; } }; u8(1)'+E,0),
'くり返しの前の周で書く':(sig+H+g+'loop (k = usize(0)) { if (k < usize(3)) { let z = u8(1) / read(e@x); let d = element(s, j); store(d@x, n); continue(k + usize(1)); } else { break unit; } }; u8(1)'+E,0),
'くり返しで別の欄だけ書く':(sig+H+g+'loop (k = usize(0)) { if (k < usize(3)) { let z = u8(1) / read(e@x); let d = element(s, j); store(d@y, n); continue(k + usize(1)); } else { break unit; } }; u8(1)'+E,1),
'入替え':(sig+H+g+'let d = element(s, j); swap(e@x, d@x); u8(1) / read(e@x)'+E,0),
'入替え、全体':(sig+H+g+'let d = element(s, j); swap(e, d); u8(1) / read(e@x)'+E,0),
'取替え':(sig+H+g+'let d = element(s, j); let o = replace(d@x, n); u8(1) / read(e@x)'+E,0),
'取替え、写しを戻す':(sig+H+g+'let p = read(e); let o = replace(e, P { x: p@x, y: n, q: p@q }); u8(1) / read(e@x)'+E,1),
'古い写しを戻す':(sig+H+'let p = read(e); store(e@x, u8(4)); store(e, P { x: p@x, y: n, q: p@q }); u8(1) / read(e@x)'+E,0),
'古い写しを、別の要素へ':(sig+H+g+'let d = element(s, j); let p = read(d); store(e, P { x: p@x, y: n, q: p@q }); u8(1) / read(e@x)'+E,0),
'欄の入れ違い':(sig+H+g+'let p = read(e); store(e, P { x: p@y, y: p@x, q: p@q }); u8(1) / read(e@x)'+E,0),
'古い写し（2回読む間に書く）':(sig+H+'let p = read(e); let d = element(s, j); store(d@x, n); if (read(e@x) == u8(0)) { return u8(0); } else { unit }; store(e, P { x: p@x, y: n, q: p@q }); u8(1) / read(e@x)'+E,0),
'写す':(sig+H+g+'if (len(s) == len(t)) { copy_elements(s, t) } else { unit }; u8(1) / read(e@x)'+E,0),
'番号を作り直す':(sig+H+g+'let k = i % len(s); let d = element(s, k); store(d@x, n); u8(1) / read(e@x)'+E,0),
'タグを変える':('fn f(s: span<write,T>, i: usize, j: usize, n: u8) -> u8 { '+H+'let w = read(e); match w { A(z) => { if (z == u8(0)) { return u8(0); } else { unit } }, B => { return u8(0); }, C(z) => { return u8(0); }, }; let d = element(s, j); store(d, T::A(n)); match read(e) { A(z) => { u8(1) / z }, B => { u8(0) }, C(z) => { u8(0) }, }'+E,0),
'Cが書く':('fn f(s: span<write,u8>, i: usize, j: usize, n: u8) -> u8 { '+H+'if (read(e) == u8(0)) { return u8(0); } else { unit }; poke(s); u8(1) / read(e)'+E,0),
'持つ配列、別の束ね':('fn f(b: ref<write,Buf>, c: ref<write,Buf>, i: usize, j: usize, n: u8) -> u8 { let s = array_span(b@data); let t = array_span(c@data); if (i < len(s) && j < len(t)) { let e = element(s, i); '+g+'let d = element(t, j); store(d@x, n); u8(1) / read(e@x)'+E,0),
'持つ配列、ほかの欄':('fn f(b: ref<write,Buf>, c: ref<write,Buf>, i: usize, j: usize, n: u8) -> u8 { let s = array_span(b@data); let t = array_span(c@data); if (i < len(s) && j < len(t)) { let e = element(s, i); '+g+'let d = element(t, j); store(d@y, n); u8(1) / read(e@x)'+E,1),
'別の型の ref が中を指す':('fn f(s: span<write,P>, r: ref<write,u8>, i: usize, j: usize, n: u8) -> u8 { '+H+g+'store(r, n); u8(1) / read(e@x)'+E,None),
}
for N in sys.argv[1:]:
    print('==',N)
    for k,(t,w) in C.items():
        q=subprocess.run([N,'--check','/dev/stdin'],input=S+t+'fn main() -> unit { unit }\n',capture_output=True,text=True); m=re.findall(r'\[([\w-]+)\](.{0,60})',q.stderr); ok=q.returncode==0
        print('!!!' if w==0 and ok else '残' if w==1 and not ok else '  ',k,'受理' if ok else m[0] if m else q.stderr[:110])
