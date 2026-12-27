# 使い回しと、貸した HeapArray の長さ・中身・入替え（#2567、PR 2588）。良い呼び方と悪い呼び方を、いろいろな順に並べる
#   python3 lenkey.py newlangc…
import subprocess,sys,itertools
T='struct T { data: HeapArray<usize>, used: usize }\nstruct O { t: T, k: usize }\nfn end(t: T) -> unit { let T { data, used } = t; release_heap(data) }\nfn rep(t: ref<write,T>, n: usize) -> unit { if (n < usize(9)) { match try_heap_array<usize>(n) { None => { unit }, Some(h) => { release_heap(replace(t@data, h)); unit }, } } else { unit } }\n'
def prog(h,body): return T+h+'\nfn main() -> unit { match try_heap_array<usize>(usize(3)) { None => { unit }, Some(d) => { let t = T { data: d, used: usize(3) }; match try_heap_array<usize>(usize(9)) { None => { unit }, Some(e) => { let u = T { data: e, used: usize(9) }; let g = Array<usize,8>{'+', '.join(['usize(1)']*8)+'}; loan_read(g) { |z| let s = array_span(z); loan_write(t) { |w| loan_write(u) { |x| '+body+' unit }; }; }; end(u) }, }; end(t) }, } }\n'
AS='array_span(%s@data)'
C=[ # 名前, 宣言, 良, 悪（# は通し番号）
('長さを返す','fn h(t: ref<read,T>) -> usize { len(array_span(t@data)) }','let r# = h(w); let y# = read(element(s, r#));','let r# = h(x); let y# = read(element(s, r#));'),
('長さを返す、2段','fn h0(t: ref<read,T>) -> usize { len(array_span(t@data)) }\nfn h(t: ref<read,T>) -> usize { h0(t) }','let r# = h(w); let y# = read(element(s, r#));','let r# = h(x); let y# = read(element(s, r#));'),
('欄の値','fn h(t: ref<read,T>) -> usize { read(t@used) }','let r# = h(w); let y# = read(element(s, r#));','let r# = h(x); let y# = read(element(s, r#));'),
('呼ぶ側が範囲を持つ','fn h(t: ref<write,T>) -> unit { rep(t, usize(3)) }','h(w);','let c# = '+AS%'w'+'; h(w);'),
('呼ぶ側が要素の ref を持つ','fn h(t: ref<write,T>) -> unit { rep(t, usize(3)) }','h(w);','rep(w, usize(3)); if (usize(1) < len('+AS%'w'+')) { let c# = element('+AS%'w'+', usize(1)); h(w); let v# = read(c#); unit } else { unit };'),
('違う物の範囲なら良い','fn h(t: ref<write,T>) -> unit { rep(t, usize(3)) }','{ let c# = '+AS%'x'+'; h(w); let n# = len(c#); };','{ let c# = '+AS%'w'+'; h(w); let n# = len(c#); };'),
('古い長さ','fn h(t: ref<write,T>) -> unit { rep(t, usize(1)) }','if (usize(1) < len('+AS%'w'+')) { let v# = read(element('+AS%'w'+', usize(1))); h(w); unit } else { unit };','if (usize(1) < len('+AS%'w'+')) { h(w); let v# = read(element('+AS%'w'+', usize(1))); unit } else { unit };'),
('別名','fn h(a: ref<write,T>, b: ref<write,T>) -> usize { if (usize(0) < len(array_span(b@data))) { let q = array_span(b@data); rep(a, usize(3)); read(element(q, usize(0))) } else { usize(0) } }','let r# = h(w, x);','let r# = h(w, w);'),
('要素の書込みの後の値','fn h(t: ref<write,T>, v: usize) -> unit { if (usize(1) < len(array_span(t@data))) { store(element(array_span(t@data), usize(1)), v); unit } else { unit } }','if (usize(1) < len('+AS%'w'+')) { h(w, usize(3)); let v# = read(element('+AS%'w'+', usize(1))); if (v# != usize(0)) { let q# = usize(9) / v#; unit } else { unit } } else { unit };','if (usize(1) < len('+AS%'w'+')) { store(element('+AS%'w'+', usize(1)), usize(3)); h(w, usize(0)); let v# = read(element('+AS%'w'+', usize(1))); let q# = usize(9) / v#; unit } else { unit };'),
]
for k in sys.argv[1:]:
    bad=0; n=0
    for nm,h,g,b in C:
        ref=None
        for q in('良','良良','悪','良悪','悪良','悪悪','良良悪'):
            t=prog(h,' '.join((g if c=='良' else b).replace('#',str(i)) for i,c in enumerate(q))); open('/tmp/lk.nl','w').write(t); r=subprocess.run([k,'--check','/tmp/lk.nl'],capture_output=True,text=True); code=r.stderr[r.stderr.find('[')+1:r.stderr.find(']')] if r.returncode else '受理'
            if q=='悪': ref=code
            n+=1; w=code!='受理' if '悪' not in q else (code=='受理' or code!=ref)
            if w: bad+=1; print('!!!',nm,q,code,r.stderr[:160])
    print(k,n,'本、食い違い',bad)
