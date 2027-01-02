"""2つの変種がどちらも持ち主を運ぶ直和（#2596 の 37bab8d1）を、くり返し、入れ替え、return、関数の引数と組み合わせる。正解は手で付けた。usage: sumown36.py [-v] newlangc…"""
import sys,re,subprocess
H='''struct N { k: u8 }
struct O { r: ptr<N>, a: Allocation, d: LifetimeDomain, n: u8 }
sum G { A(O), B(O), C(u8), }
fn close(o: O) -> unit { let O { r, a, d, n } = o; let e = loan_exclusive_read(d) { |w| destroy(r, w) }; deallocate(a, erase_slot<N>(e)); finalize_domain(d) }
fn mk(g: OneBacking, v: u8) -> O { let OneBacking { allocation, raw } = g; let d = lifetime_domain(); let t = into_slot<N>(raw); let r = loan_read(d) { |s| initialize(t, N { k: v }, s) }; O { r: r, a: allocation, d: d, n: v } }
fn end(g: G) -> unit { match g { A(o) => { close(o) }, B(o) => { close(o) }, C(v) => { unit }, } }
'''
IX='{ let t = Array<u8,4>{u8(1),u8(2),u8(3),u8(4)}; loan_read(t) { |q| read(element(array_span(q), usize(%s))) } }'
def go(body):
    body=body.replace('at(n)',IX%'n').replace('at(y)',IX%'y'); h=H
    if 'C2:' in body: body=body.replace('C2:','')   # C が来ないのに、C の腕を書く形
    elif not re.search(r'G::C\(u8',body): h=h.replace(' C(u8),','').replace('C(v) => { unit }, ',''); body=re.sub(r' C\(v\) => \{ [^}]* \},','',body)
    return h+'export(c) fn go(c: bool, e: bool) -> u8 { match try_allocate_one<N>() { None => { u8(0) }, Some(ga) => { let a = mk(ga, u8(1)); match try_allocate_one<N>() { None => { close(a); u8(0) }, Some(gb) => { let b = mk(gb, u8(9)); '+body+' }, } }, } }\nfn main() -> unit { unit }\n'
AB='let g = if (c) { close(b); G::A(a) } else { close(a); G::B(b) }; '; AA='let g = if (c) { close(b); G::A(a) } else { close(b); G::B(a) }; '; A3='let g = if (c) { close(b); G::A(a) } else { if (e) { close(a); G::B(b) } else { close(a); close(b); G::C(u8(3)) } }; '
m=lambda x,A,B,C='v':f'match {x} {{ A(o) => {{ {A} }}, B(o) => {{ {B} }}, C(v) => {{ {C} }}, }}'
c='close(o); u8(1)'; n='let O { r, a: l, d, n } = o; let x = at(n); close(O { r: r, a: l, d: d, n: n }); x'
k='let O { r, a: l, d, n } = o; let y = loan_read(d) { |s| let w = ref_from_ptr(read, r, s); read(w@k) }; let x = at(y); close(O { r: r, a: l, d: d, n: n }); x'
keep='let O { r: pr, a: pa, d: pd, n: pn } = a; let a = O { r: pr, a: pa, d: pd, n: pn }; '.replace('let a = O','let a1 = O')
old='let z = lifetime_domain(); let y = loan_read(z) { |s| let w = ref_from_ptr(read, pr, s); read(w@k) }; finalize_domain(z); '
T=[('C は来ないのに腕がある',0,'C2:'+AB+m('g',c,c)),('両方終える',0,AB+m('g',c,c)),('Aで忘れる',1,AB+m('g','u8(1)',c)),('Bで忘れる',1,AB+m('g',c,'u8(1)')),('2度終える',1,AB+m('g','close(o); close(o); u8(1)',c)),
('match しない',1,AB+'u8(1)'),('Cもあり、両方終える',0,A3+m('g',c,c)),('Cもあり、Bで忘れる',1,A3+m('g',c,'u8(1)')),('終える関数へ渡す',0,A3+'end(g); u8(1)'),('2度渡す',1,A3+'end(g); end(g); u8(1)'),
('同じ人、Aで数の番号',0,AA+m('g',n,n)),('別の人、Bで数の番号',1,AB+m('g',n,n)),('別の人、Aだけ数の番号',2,AB+m('g',n,c)),('別の人、Bで k の番号',1,AB+m('g',c,k)),('同じ人、k の番号',0,AA+m('g',k,k)),
('入れ直す A→B',0,AB+'let h = '+m('g','G::B(o)','G::A(o)','G::C(v)')+'; '+m('h',c,c)),('入れ直して忘れる',1,AB+'let h = '+m('g','G::B(o)','G::C(u8(1))','G::C(v)')+'; '+m('h',c,c)),
('くり返しで入れ直す',0,AB+'let h = loop (i = u8(0), x = g) { if (i < u8(3)) { let y = '+m('x','G::B(o)','G::A(o)','G::C(v)')+'; continue(i + u8(1), y); } else { break x; } }; '+m('h',c,c)),
('くり返しの中で終え、また使う',1,AB+'let h = loop (i = u8(0), x = g) { if (i < u8(3)) { end(x); continue(i + u8(1), x); } else { break x; } }; '+m('h',c,c)),
('くり返しの中で終えて C',0,AB+'let h = loop (i = u8(0), x = g) { if (i < u8(3)) { end(x); continue(i + u8(1), G::C(u8(1))); } else { break x; } }; '+m('h',c,c)),
('くり返しの中で終えて C、A だけ忘れる',1,AB+'let h = loop (i = u8(0), x = g) { if (i < u8(3)) { let u = '+m('x','u8(1)',c)+'; continue(i + u8(1), G::C(u8(1))); } else { break x; } }; '+m('h',c,c)),
('くり返しで数が育つ',1,AA+'let h = loop (i = u8(0), x = g) { if (i < u8(5)) { let y = '+m('x','let O { r, a: l, d, n } = o; G::B(O { r: r, a: l, d: d, n: i })','G::A(o)','G::C(v)')+'; continue(i + u8(1), y); } else { break x; } }; '+m('h',n,n)),
('早い return で忘れる',1,AB+'if (e) { return u8(1); } else { unit }; '+m('g',c,c)),('早い return で終える',0,AB+'if (e) { end(g); return u8(1); } else { end(g); u8(1) }'),('早い return の腕で2度',1,AB+'if (e) { end(g); unit } else { unit }; end(g); u8(1)'),
('A の腕で return、B は外で終える',0,AB+'let o = '+m('g','close(o); return u8(1);','o','return u8(2);')+'; close(o); u8(1)'),('A の腕で忘れて return',1,AB+'let o = '+m('g','return u8(1);','o','return u8(2);')+'; close(o); u8(1)'),
('前の ptr を別の Domain で読む',1,keep+(AB+m('g',c,c)).replace('(a)','(a1)').replace('let g',old+'let g')),('終えた後に前の ptr',1,keep+(AB+'end(g); '+old+'u8(1)').replace('(a)','(a1)')),
('生きている間に前の ptr（選ばれていない時は終わっている）',1,keep+(AB+m('g','let O { r, a: l, d, n } = o; let y = loan_read(d) { |s| let w = ref_from_ptr(read, pr, s); read(w@k) }; close(O { r: r, a: l, d: d, n: n }); u8(1)','let O { r, a: l, d, n } = o; let y = loan_read(d) { |s| let w = ref_from_ptr(read, pr, s); read(w@k) }; close(O { r: r, a: l, d: d, n: n }); u8(1)')).replace('(a)','(a1)')),
('部品を入れ替える',1,'let O { r: r1, a: l1, d: d1, n: n1 } = a; let O { r: r2, a: l2, d: d2, n: n2 } = b; let g = if (c) { G::A(O { r: r1, a: l2, d: d1, n: n1 }) } else { G::B(O { r: r2, a: l1, d: d2, n: n2 }) }; '+m('g',c,c)),
('腕ごとに違う部品を忘れる',1,'let g = if (c) { G::A(a) } else { G::B(b) }; '+m('g',c,c))]
L=lambda y:'let h = loop (i = u8(0), x = g) { if (i < u8(3)) { '+y+' } else { break x; } }; '
K='continue(i + u8(1), x);'
T+=[('運ぶだけ、終える',0,AB+L(K)+m('h',c,c)),('運ぶだけ、Bで忘れる',1,AB+L(K)+m('h',c,'u8(1)')),('運ぶだけ、元も終える',1,AB+L(K)+'end(g); end(h); u8(1)'),('運ぶだけ、Bで数の番号',1,AB+L(K)+m('h',c,n)),('運ぶだけ、Bで k の番号',1,AB+L(K)+m('h',c,k)),('運ぶだけ、同じ人、数の番号',0,AA+L(K)+m('h',n,n)),
('Cもあり、運んで終える',0,A3+L(K)+m('h',c,c)),('Cもあり、運んでBで忘れる',1,A3+L(K)+m('h',c,'u8(1)')),('Cもあり、腕で終えて運ぶ',1,A3+L('if (e) { end(x); unit } else { unit }; '+K)+m('h',c,c)),('Cもあり、腕で終えて C か、そのまま',0,A3+L('if (e) { end(x); continue(i + u8(1), G::C(u8(1))); } else { '+K+' }')+m('h',c,c)),
('Cもあり、終えて C、外で C の数の番号',0,A3+L('end(x); continue(i + u8(1), G::C(u8(1)));')+m('h',c,c,IX%'v')),('Cもあり、終えて大きい C、数の番号',1,A3+L('end(x); continue(i + u8(1), G::C(u8(9)));')+m('h',c,c,IX%'v')),('break で忘れる',1,A3+'let h = loop (i = u8(0), x = g) { if (i < u8(3)) { break G::C(u8(1)); } else { break x; } }; '+m('h',c,c)),('break で終えて C',0,A3+'let h = loop (i = u8(0), x = g) { if (i < u8(3)) { end(x); break G::C(u8(1)); } else { break x; } }; '+m('h',c,c)),
('運んだ後に、前の ptr',1,keep+(AB+L(K)+m('h',c,c)).replace('(a)','(a1)').replace('close(o)','let y = { let O { r, a: l, d, n } = o; let y = loan_read(d) { |s| let w = ref_from_ptr(read, pr, s); read(w@k) }; close(O { r: r, a: l, d: d, n: n }); y }'))]
# '(a)' の置き換えは close(a) と G::A(a) に当たる
if __name__=='__main__':
    V='-v' in sys.argv
    for K in [x for x in sys.argv[1:] if x!='-v']:
        bad=0; lost=[]; ok=0
        for t,b,s in T:
            q=subprocess.run([K,'--check','/dev/stdin'],input=go(s),capture_output=True,text=True); w=re.search(r'\[([A-Z0-9-]+)\]',q.stderr); w=w and w[1]
            if q.returncode==0 and b==1: bad+=1; print('!!!',t)
            if q.returncode and b!=1: lost.append((t,w))
            ok+=q.returncode==0
            if V: print('  ',['良','悪','良（言えなくてよい）'][b],t,w or '受理')
        print(K,len(T),'本、受理',ok,'悪の受理',bad,'断る良',lost)
