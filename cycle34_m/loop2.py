"""くり返しの仮引数の規則（§34.9）を、文の1句ずつに当てる例。使い方: loop2.py NEWLANGC"""
import os,re
exec(open(os.path.dirname(os.path.abspath(__file__))+'/forms.py').read().split("bad=0\nfor t,S")[0])
F=PRE+'''sum H { E, F(O) }
struct Two { a1: ptr<Node>, a2: Allocation, a3: LifetimeDomain, b1: ptr<Node>, b2: Allocation, b3: LifetimeDomain }
fn two(a: O, b: O) -> Two { let O { at: a1, mem: a2, life: a3 } = a; let O { at: b1, mem: b2, life: b3 } = b; Two { a1: a1, a2: a2, a3: a3, b1: b1, b2: b2, b3: b3 } }
fn renew(a: O, v: u8) -> O { let O { at, mem, life } = a; let e = loan_exclusive_read(life) { |z| destroy(at, z) }; let n = loan_read(life) { |s| initialize(e, Node { next: Option<ptr<Node>>::None, v: v }, s) }; O { at: n, mem: mem, life: life } }
fn setv(a: O, v: u8) -> O { let O { at, mem, life } = a; loan_read(life) { |s| let w = ref_from_ptr(write, at, s); store(w@v, v) }; O { at: at, mem: mem, life: life } }
fn finh(h: H) -> u8 { match h { E => { u8(0) }, F(o) => { fin(o) }, } }
'''
W='export(c) fn go(p: bool) -> u8 { match try_allocate_one<Node>() { None => { u8(0) }, Some(g1) => { let a = mk(g1, u8(1)); match try_allocate_one<Node>() { None => { fin(a) }, Some(g2) => { let b = mk(g2, u8(2)); match try_allocate_one<Node>() { None => { let e = fin(a); fin(b) }, Some(g3) => { let c = mk(g3, u8(3)); BODY }, } }, } }, } }\n'
def t(k,n,b):
    r=ask(N,F+W.replace('BODY',b),True); print('-',k,n,'：',' / '.join(map(str,r)))
ZC='let ec = fin(c); '
def L(b,out='let e = fin(y); break x;',par='x = a, y = b',cnt='3',post='fin(k)',zc=ZC): return zc+'let k = loop ('+par+', i = u8(0)) { if (i < u8('+cnt+')) { '+b+' } else { '+out+' } }; '+post
I=', i + u8(1));'
OX='let O { at, mem, life } = x; '; BK='O { at: at, mem: mem, life: life }'
t('良','3つを回す',L('continue(y, z, x'+I,'let e = fin(y); let f = fin(z); break x;','x = a, y = b, z = c',zc=''))
t('良','matchの腕から',L('match if (p) { T::X } else { T::Y } { X => { continue(y, x'+I+' }, Y => { continue(x, y'+I+' }, }'))
t('良','matchの腕から2',L('let t = if (p) { T::X } else { T::Y }; match t { X => { continue(y, x'+I+' }, Y => { continue(x, y'+I+' }, }'))
t('良','breakで選ぶ',L('continue(y, x'+I,'if (p) { let e = fin(x); break y; } else { let e = fin(y); break x; }'))
t('良','周の中でreturn',L('if (p) { let e = fin(x); return fin(y); } else { continue(y, x'+I+' }'))
t('良','外側に別の持ち主',L('continue(y, x'+I,zc='',post='let ec = fin(c); fin(k)'))
t('良','周の中で変える',L('let n = setv(x, u8(5)); continue(y, n'+I))
t('良','関数で作り直す',L('let n = renew(x, u8(5)); continue(y, n'+I))
t('良','新しく確保して替える',L('match try_allocate_one<Node>() { None => { continue(y, x'+I+' }, Some(g) => { let e = fin(x); let n = mk(g, u8(6)); continue(y, n'+I+' }, }'))
t('良','周の中で腕の合流をして渡す',L('let n = if (p) { setv(x, u8(5)) } else { renew(x, u8(6)) }; continue(y, n'+I))
t('良','周の中で2人から選び、新しい人を足す',L('match try_allocate_one<Node>() { None => { continue(y, x'+I+' }, Some(g) => { let n = if (p) { let e = fin(x); y } else { let e = fin(y); x }; let m = mk(g, u8(6)); continue(m, n'+I+' }, }'))
t('測','2人入りの包みを、中で入れ替える',L('let Two { a1: q1, a2: q2, a3: q3, b1: r1, b2: r2, b3: r3 } = x; continue(Two { a1: r1, a2: r2, a3: r3, b1: q1, b2: q2, b3: q3 }'+I,'break x;','x = two(a, b)',post='let Two { a1: q1, a2: q2, a3: q3, b1: r1, b2: r2, b3: r3 } = k; let e = fin(O { at: q1, mem: q2, life: q3 }); fin(O { at: r1, mem: r2, life: r3 })'))
t('良','直和に入れて替える',L('let e = finh(y); continue(H::E, x'+I,'let e = finh(y); break x;','x = H::F(a), y = H::F(b)',post='finh(k)'))
t('測','全部の周で成り立つ範囲',L('let n = setv(x, u8(5)); continue(y, n'+I,post=CO+f'let v = {RD}; let u = v + u8(250); '+END+'u'))
t('悪','継続で忘れる',L('match try_allocate_one<Node>() { None => { continue(y, x'+I+' }, Some(g) => { let n = mk(g, u8(6)); continue(y, n'+I+' }, }'))
t('悪','breakで忘れる',L('continue(y, x'+I,'break x;'))
t('悪','外側の人を周の中で終える',L('let e = fin(c); continue(y, x'+I,zc=''))
t('悪','部品を混ぜて渡す',L(OX+'let O { at: a2, mem: m2, life: l2 } = y; continue(O { at: at, mem: m2, life: life }, O { at: a2, mem: mem, life: l2 }'+I))
t('悪','Domainを混ぜて渡す',L(OX+'let O { at: a2, mem: m2, life: l2 } = y; continue(O { at: at, mem: mem, life: l2 }, O { at: a2, mem: m2, life: life }'+I))
t('悪','作り直して前のptrで組む',L(OX+'let e = loan_exclusive_read(life) { |z| destroy(at, z) }; let n = loan_read(life) { |s| initialize(e, Node { next: Option<ptr<Node>>::None, v: u8(7) }, s) }; continue(y, '+BK+I))
SP='let O { at: oa, mem: om, life: ol } = a; let old = oa; let a9 = O { at: oa, mem: om, life: ol }; '
t('悪','前の周のptrを運んで読む',SP+L(OX+'let v = loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@v) }; continue(y, '+BK+', q'+I,par='x = a9, y = b, q = old'))
t('良','周の中で取り直したptrを使う',SP+L(OX+'let h = at; let v = loan_read(life) { |s| let r = ref_from_ptr(read, h, s); read(r@v) }; continue(y, '+BK+I,par='x = a9, y = b'))
t('悪','くり返しの前のptrを後で読む',SP+L('continue(y, x'+I,par='x = a9, y = b',post=CO+'let v = loan_read(life) { |s| let r = ref_from_ptr(read, old, s); read(r@v) }; '+END+'v'))
LK=SP+'let O { at: ba, mem: bm, life: bl } = b; loan_read(bl) { |s| let w = ref_from_ptr(write, ba, s); store(w@next, Option<ptr<Node>>::Some(old)) }; let b9 = O { at: ba, mem: bm, life: bl }; '
t('悪','相手へのlinkを、相手を終えた後でたどる',LK+L('continue(y, x'+I,par='x = a9, y = b9',post=CO+'let v = loan_read(life) { |s| let r = ref_from_ptr(read, at, s); match read(r@next) { None => { u8(0) }, Some(q) => { let z = ref_from_ptr(read, q, s); read(z@v) }, } }; '+END+'v'))
t('良','相手へのlinkを持つが、たどらない',LK+L('continue(y, x'+I,par='x = a9, y = b9'))
t('悪','入口だけの中身',L('let O { at, mem, life } = x; let v = '+RD+'; let u = v + u8(254); continue(y, '+BK+I))
t('悪','1つの継続だけで変える',L('if (p) { let n = setv(x, u8(200)); continue(y, n'+I+' } else { continue(y, x'+I+' }',post=CO+f'let v = {RD}; let u = v + u8(250); '+END+'u'))
t('悪','returnで忘れる',L('if (p) { return fin(y); } else { continue(y, x'+I+' }'))
t('悪','選んだ後、選ばない方を渡す',L('let n = if (p) { let e = fin(x); y } else { let e = fin(y); x }; continue(n, y'+I))
# 2つの根を1つのDomainが治める包み
P=open(os.path.dirname(os.path.abspath(__file__))+'/two-roots.nl').read()
S='let k = if (p) { let x = fin(b); a } else { let x = fin(a); b };'; assert S in P
for k,n,b in(('良','2つの根 そのまま運ぶ','let z = fin(b); let k = loop (x = a, i = u8(0)) { if (i < u8(3)) { continue(x, i + u8(1)); } else { break x; } };'),('測','2つの根 入れ替える','let k = loop (x = a, y = b, i = u8(0)) { if (i < u8(3)) { continue(y, x, i + u8(1)); } else { let e = fin(y); break x; } };')):
    print('-',k,n,'：',' / '.join(map(str,ask(N,P.replace(S,b),True))))
# 根が外側のDomainに属する包み
S=EXT[EXT.index('  let k = if (p)'):EXT.index('  let E { at, mem } = k;')]
fe=lambda v,d:'{ let E { at, mem } = '+v+'; let e = loan_exclusive_read('+d+') { |z| destroy(at, z) }; deallocate(mem, erase_slot<Node>(e)); u8(0) }'
def ext(d2,end): return EXT.replace(S,'  let k = loop (x = a, y = b, i = u8(0)) { if (i < u8(3)) { continue(y, x, i + u8(1)); } else { let q = '+fe('y',end)+'; break x; } };\n')%(d2,fx)
print('- 良 同じ外のDomain ：',' / '.join(map(str,ask(N,ext('d1','d1'),True))))
print('- 悪 外のDomainが違う ：',' / '.join(map(str,ask(N,ext('d2','d2'),True))))
# 関係の無い値を借りている間のくり返し
IN='loop (x = a, y = b, i = u8(0)) { if (i < u8(3)) { continue(y, x, i + u8(1)); } else { let e = fin(y); break x; } }'
t('良','無関係の借りの中、外の持ち主',ZC+'let z = u8(4); loan_read(z) { |r| let k = '+IN+'; fin(k) }')
t('良','無関係の借りの中、中で作った持ち主',ZC+'let ea = fin(a); let eb = fin(b); let z = u8(4); loan_read(z) { |r| match try_allocate_one<Node>() { None => { u8(0) }, Some(h1) => { let a = mk(h1, u8(1)); match try_allocate_one<Node>() { None => { fin(a) }, Some(h2) => { let b = mk(h2, u8(2)); let k = '+IN+'; fin(k) }, } }, } }')
t('良','無関係の借りの中、替えずに運ぶ',ZC+'let eb = fin(b); let z = u8(4); loan_read(z) { |r| let k = loop (x = a, i = u8(0)) { if (i < u8(3)) { continue(x, i + u8(1)); } else { break x; } }; fin(k) }')
