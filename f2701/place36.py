"""`if` などから出る値の種類を、P の tests/p2701/every_place.py の表に足す（#2701）。答え合わせと動かし方は元の表のまま。
usage: place36.py every_place.pyのある木 newlangc [間隔] [--pairs] [--old OLD] [--tell]　（Cは gcc-14、ASan・UBSanつき）
足した種類：書く `ref`（選んだ `ptr` から）、その欄と範囲と要素、置いたlink、確保の部品（Allocation・Storage・Slot・OneBacking）、持ち主の Option・積・`ref`、入れ子の配列と直和、符号つきと64ビットの数"""
import sys
T=sys.argv[1]; sys.path.insert(0,T+'/tests/p2701'); import every_place as E
K,TWO,READ,WRITE,put,chosen,grant,owner,heap=E.Kind,E.TWO,E.READ,E.WRITE,E.put,E.chosen,E.grant,E.owner,E.heap
E.BASE+='''struct L { k: u8, next: Option<ptr<L>> }
struct R { p: P, q: P }
'''
E.HELPERS.update({
 'inc_p':'fn inc_p(r: ref<write,P>) -> u8 { let v = read(r@a); store(r@a, u8(4)); v }',
 'inc_n':'fn inc_n(r: ref<write,N>) -> u8 { let v = read(r@k); store(r@k, u8(4)); v }',
 'set_s':'fn set_s(r: ref<write,S>) -> u8 { let v = take_s(read(r)); store(r, S::Z); v }',
 'i32f':'fn i32f(x: i32) -> u8 { if (x == i32(-5)) { u8(5) } else { u8(6) } }',
 'u64f':'fn u64f(x: u64) -> u8 { if (x == u64(18446744073709551615)) { u8(5) } else { u8(6) } }',
 'take_r':'fn take_r(r: R) -> u8 { let R { p, q } = r; p@a }',
 'look_r':'fn look_r(r: ref<read,R>) -> u8 { { let y = r@q; read(y@b) } }',
 'look_o':'fn look_o(o: ref<read,Option<u8>>) -> u8 { match o { None => { u8(6) }, Some(v) => { read(v) }, } }',
 'look_l':'fn look_l(l: ref<read,Option<ptr<L>>>) -> u8 { match read(l) { None => { u8(6) }, Some(v) => { u8(5) }, } }',
 'kl':'fn kl(p: ptr<L>, t: ref<read,LifetimeDomain>) -> u8 { let w = ref_from_ptr(read, p, t); read(w@k) }',
 'end_b':'fn end_b(b: OneBacking) -> u8 { let OneBacking { allocation, raw } = b; deallocate(allocation, raw); u8(5) }',
})
N={}
# 書く ref：選んだ ptr から
MW='match X { X(v) => { let z = read(v); store(v, u8(4)); z }, Y(p) => { read(p@a) }, Z => { u8(6) }, }'
for name,type,five,six,uses in (
 ('number','u8','u8(5)','u8(6)',WRITE),
 ('product','P','P { a: u8(5), b: u8(1) }','P { a: u8(6), b: u8(1) }',{'field':'{ let y = X; let v = read(y@a); store(y@a, u8(4)); v }','pass':'inc_p(X)','replace':'{ let P { a, b } = replace(X, P { a: u8(4), b: u8(4) }); a }','store':'{ let y = X; let v = read(y@a); store(y, P { a: u8(4), b: u8(4) }); v }','pass a field':'{ let y = X; change(y@a) }'}),
 ('sum','S','S::X(u8(5))','S::Z',{'match':MW,'pass':'set_s(X)','store':'{ let y = X; let v = take_s(read(y)); store(y, S::X(u8(4))); v }'}),
 ('array','Array<u8,3>','Array<u8,3>{u8(5), u8(1), u8(1)}','Array<u8,3>{u8(6), u8(1), u8(1)}',{'element':'{ let y = array_span(X); let z = element(y, usize(0)); let v = read(z); store(z, u8(4)); v }','pass element':'change(element(array_span(X), usize(0)))','store':'{ let y = X; let v = take_a(read(y)); store(y, Array<u8,3>{u8(4), u8(4), u8(4)}); v }'})):
    two=f'x5: ptr<{type}>, x6: ptr<{type}>, t: ref<read,LifetimeDomain>'
    N[f'W ptr {name}']=K(f'ptr<{type}>',two,chosen(type,five,six),'x5','x6',{u:f"{{ let at = X; {put(x,'ref_from_ptr(write, at, t)')} }}" for u,x in uses.items()})
    N[f'W ref {name}']=K(f'ref<write,{type}>',two,chosen(type,five,six),'ref_from_ptr(write, s, t)','ref_from_ptr(write, s, t)',uses,inside='let s = if (c) { x5 } else { x6 }; BODY',by_run=True)
two='x5: ptr<P>, x6: ptr<P>, t: ref<read,LifetimeDomain>'; PP=chosen('P','P { a: u8(5), b: u8(1) }','P { a: u8(6), b: u8(1) }')
for m,u in(('read',READ),('write',WRITE)): N[f'chosen field {m}']=K(f'ref<{m},u8>',two,PP,'s@a','s@a',u,inside=f'let s = if (c) {{ ref_from_ptr({m}, x5, t) }} else {{ ref_from_ptr({m}, x6, t) }}; BODY',by_run=True)
two='x5: ptr<Array<u8,3>>, x6: ptr<Array<u8,3>>, t: ref<read,LifetimeDomain>'; AA=chosen('Array<u8,3>','Array<u8,3>{u8(5), u8(1), u8(1)}','Array<u8,3>{u8(6), u8(1), u8(1)}')
N['chosen span']=K('span<read,u8>',two,AA,'array_span(s)','array_span(s)',{'pass':'first(X)','element':'read(element(X, usize(0)))','part':'first(subspan(X, usize(0), usize(1)))'},inside='let q = if (c) { x5 } else { x6 }; let s = ref_from_ptr(read, q, t); BODY',by_run=True)
N['chosen element']=K('ref<read,u8>',two,AA,'element(s, usize(0))','element(s, usize(0))',READ,inside='let q = if (c) { x5 } else { x6 }; let s = array_span(ref_from_ptr(read, q, t)); BODY',by_run=True)
N['chosen element write']=K('ref<write,u8>',two,AA,'element(s, usize(0))','element(s, usize(0))',WRITE,inside='let q = if (c) { x5 } else { x6 }; let s = array_span(ref_from_ptr(write, q, t)); BODY',by_run=True)
# 置いたlink
LL=chosen('L','L { k: u8(5), next: Option<ptr<L>>::None }','L { k: u8(6), next: Option<ptr<L>>::None }').replace('let v = loan_read(d) { |t| f(','loan_read(d) { |t| let w = ref_from_ptr(write, p, t); store(w@next, Option<ptr<L>>::Some(q)); let z = ref_from_ptr(write, q, t); store(z@next, Option<ptr<L>>::Some(p)) }; let v = loan_read(d) { |t| f(')
two='x5: ptr<L>, x6: ptr<L>, t: ref<read,LifetimeDomain>'
N['link value']=K('Option<ptr<L>>',two,LL,'read(y@next)','read(z@next)',{'match':'match X { None => { u8(0) }, Some(p) => { kl(p, t) }, }','match ref':'match X { None => { u8(0) }, Some(p) => { let w = ref_from_ptr(read, p, t); read(w@k) }, }'},inside='let z = ref_from_ptr(read, x5, t); let y = ref_from_ptr(read, x6, t); BODY')
N['link target']=K('ptr<L>',two,LL,'v','x6',{'pass':'kl(X, t)','read':'{ let w = ref_from_ptr(read, X, t); read(w@k) }','write':'{ let w = ref_from_ptr(write, X, t); let o = read(w@k); store(w@k, u8(4)); o }'},inside='let y = { let j = ref_from_ptr(read, x6, t); read(j@next) }; match y { None => { u8(0) }, Some(v) => { BODY }, }')
N['link ref']=K('ref<read,Option<ptr<L>>>',two,LL,'y@next','y@next',{'pass':'look_l(X)','read':'match read(X) { None => { u8(6) }, Some(v) => { u8(5) }, }','match':'match X { None => { u8(6) }, Some(v) => { kl(read(v), t) }, }'},inside='let y = ref_from_ptr(read, x6, t); BODY',told=(5,5))
N['chosen twice']=K('ptr<L>',two,LL,'s','u',{'pass':'kl(X, t)','write':'{ let w = ref_from_ptr(write, X, t); let o = read(w@k); store(w@k, u8(4)); o }'},inside='let s = if (c) { x5 } else { x6 }; let u = if (c) { x6 } else { x5 }; BODY',told=(5,5)) # 下で答えを直す
# 確保の部品
G='match try_allocate_one<N>() { None => { u8(0) }, Some(o) => { let OneBacking { allocation: a, raw: w } = o; BODY }, }'
N['allocation']=K('Allocation','x: u8','f(u8(5), C)','a','a',{'free':'{ deallocate(X, w); u8(5) }'},inside=G,told=(5,5),drop='deallocate(a, w); ')
N['storage']=K('Storage','x: u8','f(u8(5), C)','w','w',{'free':'{ let m = X; deallocate(a, m); u8(5) }','free now':'{ deallocate(a, X); u8(5) }'},inside=G,told=(5,5),drop='deallocate(a, w); ')
S0='let d = lifetime_domain(); let r = loan_read(d) { |t| initialize('; S1=', N { k: u8(5) }, t) }; end_o(O { r: r, a: a, d: d })'
N['storage to slot']=K('Storage','x: u8','f(u8(5), C)','w','w',{'slot':'{ let s = into_slot<N>(X); '+S0+'s'+S1+' }'},inside=G,told=(5,5),drop='deallocate(a, w); ')
N['slot']=K('Slot<N>','x: u8','f(u8(5), C)','s','s',{'start':'{ let z = X; '+S0+'z'+S1+' }','free':'{ deallocate(a, erase_slot<N>(X)); u8(5) }'},inside=G.replace('BODY','let s = into_slot<N>(w); BODY'),told=(5,5),drop='deallocate(a, erase_slot<N>(s)); ')
N['bundle']=K('OneBacking','x: u8','f(u8(5), C)','o','o',{'open':'{ let OneBacking { allocation: a, raw: w } = X; deallocate(a, w); u8(5) }','pass':'end_b(X)'},inside='match try_allocate_one<N>() { None => { u8(0) }, Some(o) => { BODY }, }',told=(5,5),drop='end_b(o); ')
N['trial']=K('Option<OneBacking>','x: u8','f(u8(5), C)','o','o',{'match':'match X { None => { u8(0) }, Some(b) => { end_b(b) }, }'},inside='let o = try_allocate_one<N>(); BODY',told=(5,5),drop='match o { None => { unit }, Some(b) => { let z = end_b(b); unit }, }; ')
N['ended slot']=K('Slot<N>','x5: O','%s'%owner('o',5,'f(o, C)'),'e','e',{'free':'{ deallocate(a, erase_slot<N>(X)); finalize_domain(d); u8(5) }'},inside='let O { r, a, d } = x5; let e = loan_exclusive_read(d) { |w| destroy(r, w) }; BODY',told=(5,5),drop='deallocate(a, erase_slot<N>(e)); finalize_domain(d); ')
# 持ち主を含む物
N['option of heap']=K('Option<HeapArray<u8>>','x5: HeapArray<u8>',heap('h',5,'f(h, C)'),'Option<HeapArray<u8>>::Some(x5)','{ release_heap(x5); Option<HeapArray<u8>>::None }',{'match':'match X { None => { u8(6) }, Some(h) => { end_h(h) }, }'},drop='release_heap(x5); ')
N['heap ref write']=K('ref<write,HeapArray<u8>>','x: u8','f(u8(5), C)','h','h',{'span':'put(array_span(X))'},inside=heap('h',5,'let v = loan_write(h) { |h| BODY }; release_heap(h); v'),told=(4,4))
# 入れ子の値
RR='let p5 = R { p: P { a: u8(5), b: u8(1) }, q: P { a: u8(1), b: u8(5) } }; let p6 = R { p: P { a: u8(6), b: u8(1) }, q: P { a: u8(1), b: u8(6) } }; '
N['nested product']=K('R','x5: R, x6: R',RR+'f(p5, p6, C)','x5','x6',{'pass':'take_r(X)','field':'{ let y = X; let z = y@q; z@b }'})
RF='x5: ref<read,R>, x6: ref<read,R>'; RM=RR+'loan_read(p5) { |p| loan_read(p6) { |q| f(p, q, C) } }'
N['nested ref']=K('ref<read,R>',RF,RM,'x5','x6',{'pass':'look_r(X)','part':'{ let y = X; look_p(y@p) }'})
N['nested part']=K('ref<read,P>',RF,RM,'x5@p','x6@p',{'pass':'look_p(X)','read':'{ let y = X; read(y@a) }'})
N['nested deep field']=K('ref<read,u8>',RF,RM,'y@a','z@a',READ,inside='let y = x5@p; let z = x6@p; BODY')
N['array of products']=K('Array<P,2>','x: u8','f(u8(5), C)','Array<P,2>{P { a: x, b: u8(1) }, P { a: u8(1), b: u8(1) }}','Array<P,2>{P { a: u8(6), b: u8(1) }, P { a: u8(1), b: u8(1) }}',{'lend':'{ let z = X; loan_read(z) { |y| let e = element(array_span(y), usize(0)); read(e@a) } }','lend pass':'{ let z = X; loan_read(z) { |y| look_p(element(array_span(y), usize(0))) } }'})
N['array of options']=K('Array<Option<u8>,2>','x: u8','f(u8(5), C)','Array<Option<u8>,2>{Option<u8>::Some(x), Option<u8>::None}','Array<Option<u8>,2>{Option<u8>::None, Option<u8>::None}',{'lend':'{ let z = X; loan_read(z) { |y| take_opt(read(element(array_span(y), usize(0)))) } }','lend pass':'{ let z = X; loan_read(z) { |y| look_o(element(array_span(y), usize(0))) } }'})
N['option of product']=K('Option<P>','x: u8','f(u8(5), C)','Option<P>::Some(P { a: x, b: u8(1) })','Option<P>::None',{'match':'match X { None => { u8(6) }, Some(p) => { take_p(p) }, }'})
N['option of option']=K('Option<Option<u8>>','x: u8','f(u8(5), C)','Option<Option<u8>>::Some(Option<u8>::Some(x))','Option<Option<u8>>::None',{'match':'match X { None => { u8(6) }, Some(p) => { take_opt(p) }, }'})
# 数
N['i32']=K('i32','x5: i32, x6: i32','f(i32(-5), i32(-6), C)','x5','x6',{'pass':'i32f(X)','add':'i32f(X + i32(0))'})
N['u64']=K('u64','x5: u64, x6: u64','f(u64(18446744073709551615), u64(6), C)','x5','x6',{'pass':'u64f(X)'})
# 選ばれた2つを入れ替えて並べた物は c で決まる
def told(case,was=E.answers):
    if case[0]!='chosen twice': return was(case)
    w=E.given(case[1],'','')[1]; g=lambda c,x:5 if (x=='A')==bool(c) else 6
    return [99 if x=='L' else g(1-i,x) for i,x in enumerate(w)]
E.answers=told; E.KINDS.clear(); E.KINDS.update(N)
if __name__=='__main__':
    sys.argv=[sys.argv[0],sys.argv[2],'gcc-14','address,undefined']+sys.argv[3:]
    E.main()
