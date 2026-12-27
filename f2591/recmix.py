# 再帰と、答えの使い回し、配列の入替え、直和の中身の重なりの手書き（PR 2592）
#   python3 recmix.py newlangc…
import subprocess,sys,tempfile
D='struct T { data: HeapArray<usize>, used: usize }\nstruct P { a: usize, b: usize }\nsum V { A(P), N, }\n'
R='fn r(s: span<write,usize>, n: usize) -> usize { if (n == usize(0)) { if (usize(0) < len(s)) { store(element(s, usize(0)), usize(0)); } else { unit }; return usize(0); } else { unit }; r(s, n - usize(1)) }\n'
Q='fn q(p: ref<write,usize>, n: usize) -> usize { if (n == usize(0)) { store(p, usize(0)); return usize(0); } else { unit }; q(p, n - usize(1)) }\n'
O='fn o(p: ref<read,usize>, n: usize) -> usize { if (n == usize(0)) { return read(p); } else { unit }; o(p, n - usize(1)) }\n'
REP='match try_heap_array<usize>(usize(9)) { None => { unit }, Some(x) => { release_heap(replace(t@data, x)); unit }, }'
U='match try_heap_array<usize>(usize(4)) { None => { unit }, Some(x) => { let t = T { data: x, used: usize(3) }; loan_write(t) { |w| BODY unit }; let T { data, used } = t; release_heap(data) }, }'
def heap(f,b): return D+R+Q+O+f+'fn main() -> unit { '+U.replace('BODY',b)+' }\n'
def loc(f,b): return D+R+Q+O+f+'fn main() -> unit { let x = usize(3); let p = P { a: usize(3), b: usize(3) }; let g = Array<usize,4>{usize(3), usize(3), usize(3), usize(3)}; let v = V::A(P { a: usize(3), b: usize(3) }); '+b+' unit }\n'
h1='fn h(t: ref<write,T>) -> unit { let k = r(array_span(t@data), usize(2)); '+REP+' }\n'
h2='fn h(t: ref<write,T>) -> usize { q(t@used, usize(2)) }\n'
h3='fn h(t: ref<write,T>) -> usize { r(array_span(t@data), usize(2)) }\n'
h4='fn h(t: ref<read,T>) -> usize { o(t@used, usize(2)) }\n'
k='fn k(p: ref<write,usize>, z: ref<write,usize>) -> usize { store(z, usize(3)); let c = q(p, usize(1)); usize(9) / read(z) }\n'
C='fn cy(p: ref<write,V>, z: ref<write,P>, n: usize) -> usize { if (n == usize(0)) { store(z, P { a: usize(1), b: usize(1) }); store(p, V::N); return usize(1); } else { unit }; cy(p, z, n - usize(1)) }\nfn h(p: ref<write,V>, z: ref<write,P>) -> usize { cy(p, z, usize(1)) }\n'
SE='store(w@used, usize(3)); '; EL='if (usize(0) < len(array_span(w@data))) { let e = element(array_span(w@data), usize(0)); store(e, usize(3)); '
E=[
('良','入替えと再帰',heap(h1,'h(w); h(w); let c = array_span(w@data); let n = len(c);')),
('悪','借りた範囲の間に入替え',heap(h1,'let c = array_span(w@data); h(w); let n = len(c);')),('悪','良い呼出しの後に、借りた範囲の間',heap(h1,'h(w); h(w); let c = array_span(w@data); h(w); let n = len(c);')),
('悪','要素の ref の間、2回目',heap(h1,'h(w); '+EL+'h(w); let n = read(e); unit } else { unit };')),
('悪','入替えの後に前の長さ',heap(h1,'h(w); if (usize(20) < len(array_span(w@data))) { h(w); let n = read(element(array_span(w@data), usize(20))); unit } else { unit };')),
('悪','欄の値',heap(h2,SE+'let c = h(w); let n = usize(9) / read(w@used);')),('悪','欄の値、2回目',heap(h2,SE+'let c = h(w); '+SE+'let d = h(w); let n = usize(9) / read(w@used);')),
('良','欄の値、書き直す',heap(h2,SE+'let c = h(w); '+SE+'let n = usize(9) / read(w@used);')),('良','読むだけ',heap(h4,SE+'let c = h(w); let d = h(w); let n = usize(9) / read(w@used);')),
('悪','読むだけの結果で割る',heap(h4,SE+'let c = h(w); let d = h(w); let n = usize(9) / d;')),
('悪','要素の値',heap(h3,EL+'let c = h(w); let n = usize(9) / read(e); unit } else { unit };')),('悪','要素の値、2回目',heap(h3,EL+'let c = h(w); store(e, usize(3)); let d = h(w); let n = usize(9) / read(e); unit } else { unit };')),
('良','別の場所',loc(k,'loan_write(x) { |a| loan_write(p) { |b| let n = k(a, b@a); }; };')),('悪','同じ場所',loc(k,'loan_write(x) { |a| let n = k(a, a); };')),('悪','別の場所の後に同じ場所',loc(k,'loan_write(x) { |a| loan_write(p) { |b| let n = k(a, b@a); let m = k(b@b, b@a); let l = k(b@a, b@a); }; };')),
('悪','配列の要素、同じ場所を後で',loc(k,'loan_write(g) { |z| let s = array_span(z); let n = k(element(s, usize(0)), element(s, usize(1))); let m = k(element(s, usize(1)), element(s, usize(1))); };')),
('良','直和、別の物',loc(C,'loan_write(v) { |a| loan_write(p) { |b| let n = h(a, b); let m = h(a, b); }; };')),
('悪','直和の中身と全体',loc(C,'loan_write(v) { |a| match a { A(c) => { let n = h(a, c); let y = read(c@a); unit }, N => { unit }, }; };')),('悪','直和、別の物の後に中身と全体',loc(C,'loan_write(v) { |a| loan_write(p) { |b| let n = h(a, b); }; match a { A(c) => { let m = h(a, c); let y = read(c@a); unit }, N => { unit }, }; };')),
('悪','くり返しの2周目',heap(h1,'let m = loop (i = usize(0)) { if (i < usize(2)) { if (usize(20) < len(array_span(w@data))) { h(w); let n = read(element(array_span(w@data), usize(20))); unit } else { h(w); unit }; continue(i + usize(1)); } else { break i; } };')),
]
for n in sys.argv[1:]:
    print('==',n); bad=0
    with tempfile.TemporaryDirectory() as d:
        for g,nm,t in E:
            open(d+'/a.nl','w').write(t); q=subprocess.run([n,d+'/a.nl'],capture_output=True,text=True); c='受理' if not q.returncode else q.stderr[q.stderr.find('['):][:110].split('\n')[0]
            if not q.returncode:
                open(d+'/a.c','w').write(q.stdout); subprocess.run(['gcc-14','-w','-O1','-fsanitize=address,undefined','-fno-sanitize-recover=all',d+'/a.c','-o',d+'/x'],check=True); c+=' 終了'+str(subprocess.run([d+'/x'],capture_output=True).returncode)
            m='!!!' if (g=='悪')!=bool(q.returncode) or '終了' in c and '終了0' not in c else ''; bad+=bool(m); print(' ',m,g,nm,c)
    print(len(E),'本 合わない',bad)
