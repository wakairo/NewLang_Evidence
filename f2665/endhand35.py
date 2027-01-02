"""終える権利を受け取る関数（#2557）を、後始末以外の形で壊す手の例。usage: endhand35.py newlangc"""
import sys; K=sys.argv[1]; sys.argv=['x']; import run
T='struct N { v: u8, k: u8 }\nstruct L { v: u8, next: Option<ptr<L>> }\nstruct O { y: ptr<N>, a: Allocation, d: LifetimeDomain }\n'; EX='exclusive ref<read,LifetimeDomain>'
FIN=f'fn fin(y: ptr<N>, a: Allocation, z: {EX}) -> unit {{ let e = destroy(y, z); deallocate(a, erase_slot<N>(e)) }}\n'
def two(b,ty='N',i='N { v: u8(1), k: u8(1) }',life='d'):
    return f'export(c) fn go(c: bool, d0: bool) -> u8 {{ match try_allocate_one<{ty}>() {{ None => {{ u8(0) }}, Some(g) => {{ let OneBacking {{ allocation: a1, raw: r1 }} = g; let s1 = into_slot<{ty}>(r1); match try_allocate_one<{ty}>() {{ None => {{ deallocate(a1, erase_slot<{ty}>(s1)); u8(0) }}, Some(h) => {{ let OneBacking {{ allocation: a2, raw: r2 }} = h; let s2 = into_slot<{ty}>(r2); let d = lifetime_domain(); let f = lifetime_domain(); let y1 = loan_read(d) {{ |s| initialize(s1, {i}, s) }}; let y2 = loan_read({life}) {{ |s| initialize(s2, {i.replace("None","Some(y1)") if ty=="L" else i}, s) }}; {b} }}, }} }}, }} }}\nfn main() -> unit {{ unit }}\n'
LX=lambda b,d='d':f'loan_exclusive_read({d}) {{ |z| {b} }}; '; RD=lambda y,d='d',n='v':f'let {n} = loan_read({d}) {{ |s| let q = ref_from_ptr(read, {y}, s); read(q@v) }}; '
FD='finalize_domain(d); finalize_domain(f); '; ALL='fin(y1, a1, z); fin(y2, a2, z)'
LN='L { v: u8(1), next: Option<ptr<L>>::None }'; FL=FIN.replace('<N>','<L>')
IDX=lambda x:f'let t = Array<u8,4> {{ u8(1), u8(2), u8(3), u8(4) }}; let j = loan_read(t) {{ |w| read(element(array_span(w), usize({x}))) }}; '
TK=f'fn tk(y: ptr<N>, a: Allocation, z: {EX}) -> u8 {{ let (n, e) = take(y, z); deallocate(a, erase_slot<N>(e)); let N {{ v, k }} = n; v }}\n'
C=[
('良','基本',FIN+two(LX(ALL)+FD+'u8(1)')),
('悪','終えた後、ほかの根のリンクから読む',FL+two(LX('fin(y1, a1, z)')+'let o = loan_read(d) { |s| let q = ref_from_ptr(read, y2, s); match read(q@next) { None => { u8(0) }, Some(x) => { let w = ref_from_ptr(read, x, s); read(w@v) }, } }; '+LX('fin(y2, a2, z)')+FD+'o','L',LN)),
('良','終えた後、残った根だけを読む',FL+two(LX('fin(y1, a1, z)')+RD('y2')+LX('fin(y2, a2, z)')+FD+'v','L',LN)),
('悪','片方の腕だけ、関数で終える',FIN+f'fn may(y: ptr<N>, c: bool, z: {EX}) -> unit {{ if (c) {{ unit }} else {{ unit }} }}\n'+two(LX('if (c) { fin(y1, a1, z) } else { unit }; fin(y2, a2, z)')+FD+'u8(1)')),
('悪','片方の腕で終え、後で読む',FIN+two(LX('if (c) { fin(y1, a1, z) } else { fin(y1, a1, z) }')+RD('y1')+LX('fin(y2, a2, z)')+FD+'v')),
('悪','普通の貸出しの中で、排他の貸出し',FIN+two('let o = loan_read(d) { |s| let q = ref_from_ptr(read, y1, s); loan_exclusive_read(d) { |z| '+ALL+' }; read(q@v) }; '+FD+'o')),
('悪','権利と、同じ Domain の読む ref を一緒に渡す',FIN+f'fn gg(z: {EX}, s: ref<read,LifetimeDomain>) -> unit {{ unit }}\n'+two(LX('gg(z, z); '+ALL)+FD+'u8(1)')),
('良','2つの Domain の権利を入れ子で渡す',FIN+f'fn gg(y: ptr<N>, a: Allocation, z: {EX}, b: ptr<N>, m: Allocation, x: {EX}) -> unit {{ fin(y, a, z); fin(b, m, x) }}\n'+two('loan_exclusive_read(d) { |z| loan_exclusive_read(f) { |x| gg(y1, a1, z, y2, a2, x) } }; '+FD+'u8(1)',life='f')),
('悪','2つの Domain の権利を入れ違える',FIN+f'fn gg(y: ptr<N>, a: Allocation, z: {EX}, b: ptr<N>, m: Allocation, x: {EX}) -> unit {{ fin(y, a, z); fin(b, m, x) }}\n'+two('loan_exclusive_read(d) { |z| loan_exclusive_read(f) { |x| gg(y1, a1, x, y2, a2, z) } }; '+FD+'u8(1)',life='f')),
('悪','関数の中で入れ違える',FIN+f'fn gg(y: ptr<N>, a: Allocation, z: {EX}, b: ptr<N>, m: Allocation, x: {EX}) -> unit {{ fin(y, a, x); fin(b, m, z) }}\n'+two('loan_exclusive_read(d) { |z| loan_exclusive_read(f) { |x| gg(y1, a1, z, y2, a2, x) } }; '+FD+'u8(1)',life='f')),
('悪','くり返しの中で終える',FIN+two(LX('loop (i = u8(0)) { if (i < u8(2)) { fin(y1, a1, z); continue(i + u8(1)); } else { break unit; } }; fin(y2, a2, z)')+FD+'u8(1)')),
('悪','早い return で終え忘れる',FIN+f'fn gg(y: ptr<N>, a: Allocation, c: bool, z: {EX}) -> unit {{ if (c) {{ return unit; }} else {{ unit }}; fin(y, a, z) }}\n'+two(LX('gg(y1, a1, c, z); fin(y2, a2, z)')+FD+'u8(1)')),
('良','早い return でも終える',FIN+f'fn gg(y: ptr<N>, a: Allocation, c: bool, z: {EX}) -> unit {{ if (c) {{ fin(y, a, z); return unit; }} else {{ unit }}; fin(y, a, z) }}\n'+two(LX('gg(y1, a1, c, z); fin(y2, a2, z)')+FD+'u8(1)')),
('悪','再帰で2度終える',FIN+f'fn gg(k: u8, y: ptr<N>, a: Allocation, z: {EX}) -> unit {{ if (k < u8(1)) {{ fin(y, a, z) }} else {{ gg(k - u8(1), y, a, z); gg(k - u8(1), y, a, z) }} }}\n'+two(LX('gg(u8(1), y1, a1, z); fin(y2, a2, z)')+FD+'u8(1)')),
('良?','権利だけを運ぶ再帰',FIN+f'fn gg(k: u8, z: {EX}) -> unit {{ if (k < u8(1)) {{ unit }} else {{ gg(k - u8(1), z) }} }}\n'+two(LX('gg(u8(3), z); '+ALL)+FD+'u8(1)')),
('悪','権利を受けた関数が Domain を終える',FIN+f'fn gg(z: {EX}, d: LifetimeDomain) -> unit {{ finalize_domain(d) }}\n'+two(LX(ALL+'; gg(z, d)')+'finalize_domain(f); u8(1)')),
('悪','貸出しの外で使う',FIN+two('let w = loan_exclusive_read(d) { |z| z }; fin(y1, a1, w); fin(y2, a2, w); '+FD+'u8(1)')),
('悪','外へ出す入口',f'export(c) fn bad(z: {EX}) -> unit {{ unit }}\n'+FIN+two(LX(ALL)+FD+'u8(1)')),
# 権利から読む貸出しは作れない（mainの書き方に無い）ので、中身は take で取り出す
('良','関数の中で take し、中身を返す',FIN+TK+two('let o = '+LX('fin(y2, a2, z); tk(y1, a1, z)')+FD+'o')),
('悪','take した後に読む',FIN+TK+two('let o = '+LX('fin(y2, a2, z); tk(y1, a1, z)')+RD('y1')+FD+'v')),
('悪','take を2度',FIN+TK+two('let o = '+LX('let u = tk(y1, a1, z); fin(y2, a2, z); let w = tk(y1, a2, z); u')+FD+'o')),
('悪','take した中身の、範囲の外の番号',FIN+TK+two('let o = '+LX('fin(y2, a2, z); tk(y1, a1, z)')+IDX('o').replace('usize(o)','usize(o + u8(3))')+FD+'j')),
('良?','take した中身の番号（中身は1）',FIN+TK+two('let o = '+LX('fin(y2, a2, z); tk(y1, a1, z)')+IDX('o')+FD+'j')),
('良','枠を返し、作り直して、また終える',FIN+f'fn em(y: ptr<N>, z: {EX}) -> Slot<N> {{ destroy(y, z) }}\n'+two('let s3 = '+LX('fin(y2, a2, z); em(y1, z)')+'let y3 = loan_read(d) { |s| initialize(s3, N { v: u8(9), k: u8(9) }, s) }; '+RD('y3')+LX('fin(y3, a1, z)')+FD+'v')),
('悪','枠を返し、作り直した後、前の ptr で読む',FIN+f'fn em(y: ptr<N>, z: {EX}) -> Slot<N> {{ destroy(y, z) }}\n'+two('let s3 = '+LX('fin(y2, a2, z); em(y1, z)')+'let y3 = loan_read(d) { |s| initialize(s3, N { v: u8(9), k: u8(9) }, s) }; '+RD('y1')+LX('fin(y3, a1, z)')+FD+'v')),
('悪','作り直した後の中身を、前の数（1）で範囲と見る',FIN+f'fn em(y: ptr<N>, z: {EX}) -> Slot<N> {{ destroy(y, z) }}\n'+two('let s3 = '+LX('fin(y2, a2, z); em(y1, z)')+'let y3 = loan_read(d) { |s| initialize(s3, N { v: u8(9), k: u8(9) }, s) }; '+RD('y3')+IDX('v')+LX('fin(y3, a1, z)')+FD+'j')),
('悪','枠を返さずに捨てる',FIN+f'fn em(y: ptr<N>, z: {EX}) -> Slot<N> {{ destroy(y, z) }}\n'+two(LX('fin(y2, a2, z); let s3 = em(y1, z); unit')+FD+'u8(1)')),
('悪','別の持ち主のAllocationで返す',FIN+two(LX('fin(y1, a2, z); fin(y2, a1, z)')+FD+'u8(1)')),
('悪','読む ref を持ったまま、外の関数の中で終える',FIN+f'fn lk(q: ref<read,N>, y: ptr<N>, a: Allocation, z: {EX}) -> u8 {{ fin(y, a, z); read(q@v) }}\n'+two('let o = loan_read(d) { |s| let q = ref_from_ptr(read, y1, s); loan_exclusive_read(d) { |z| fin(y2, a2, z); lk(q, y1, a1, z) } }; '+FD+'o')),
('良?','ほかの Domain の中身を読みながら終える',FIN+f'fn lk(q: ref<read,N>, y: ptr<N>, a: Allocation, z: {EX}) -> u8 {{ fin(y, a, z); read(q@v) }}\n'+two('let o = loan_read(f) { |s| let q = ref_from_ptr(read, y2, s); loan_exclusive_read(d) { |z| lk(q, y1, a1, z) } }; '+LX('fin(y2, a2, z)','f')+FD+'o',life='f')),
]
bad=0
for ok,n,t in C:
    q,l,g,r=run.run(K,T+t); w='受理' if q==0 else '断る '+g; f=(ok=='悪' and q==0) or (ok=='良' and q!=0) or r not in('','動いた') or (q==0)!=(l==0); bad+=f; print('!!' if f else '  ',ok,n,'｜',w,r)
print('疑い',bad)
