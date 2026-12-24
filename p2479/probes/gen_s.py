W={}
N='struct Node { next: Option<ptr<Node>>, key: u32 }\n'
C='struct C { at: ptr<Node>, own: Allocation, life: LifetimeDomain }\n'
MK='match try_allocate_one<Node>() { None => { %s }, Some(g) => { let OneBacking { allocation, raw } = g; let life = lifetime_domain(); let sl = into_slot<Node>(raw); let p = loan_read(life) { |s| initialize(sl, Node { next: Option<ptr<Node>>::None, key: u32(%d) }, s) }; C { at: p, own: allocation, life: life } }, }'
FREE='fn free(c: C) -> u32 { let C { at, own, life } = c; let k = loan_read(life) { |s| let r = ref_from_ptr(read, at, s); read(r@key) }; let e = loan_exclusive_read(life) { |x| destroy(at, x) }; deallocate(own, erase_slot<Node>(e)); finalize_domain(life); k }\n'
M=lambda b:'fn main() -> unit { '+b+' }\n'
A=N+C+FREE
# stale pointers surviving in carriers / links across carrier frees
W['s1_stale_copy_neg']=A+'struct K { at2: ptr<Node>, d: LifetimeDomain }\nfn keep(c: C, d: LifetimeDomain) -> K { let C { at, own, life } = c; let z = free(C { at: at, own: own, life: life }); K { at2: at, d: d } }\n'+M('let c = '+MK%('return unit;',5)+'; let K { at2, d } = keep(c, lifetime_domain()); let k = loan_read(d) { |s| let r = ref_from_ptr(read, at2, s); read(r@key) }; finalize_domain(d)')
# keep fn with leftover ptr legal if not read
W['s2_stale_unused_ok']=W['s1_stale_copy_neg'].replace(' let k = loan_read(d) { |s| let r = ref_from_ptr(read, at2, s); read(r@key) };','')
# write through ptr of a carrier in function, visible to caller
W['s3_write_ok']=A+'fn bump(c: C, v: u32) -> C { let C { at, own, life } = c; loan_read(life) { |s| let r = ref_from_ptr(write, at, s); store(r@key, v) }; C { at: at, own: own, life: life } }\n'+M('let c = '+MK%('return unit;',5)+'; let k = free(bump(c, u32(77))); assert(k == u32(77))')
W['s4_write_wrong_assert']=W['s3_write_ok'].replace('assert(k == u32(77))','assert(k == u32(5))')
# link into other carrier's node then free it then follow
LINK='fn join(a: C, b: C) -> C { let C { at, own, life } = a; let q = at; { let bb = b; loan_read(life) { |s| unit }; let z = free(bb); C { at: at, own: own, life: life } } }\n'
W['s5_fn_two_ok']=A+LINK+M('let a = '+MK%('return unit;',5)+'; let b = '+MK%('let z = free(a); return unit;',6)+'; let k = free(join(a, b)); assert(k == u32(5))')
# function swaps parts of two carriers
W['s6_cross_neg']=A+'struct P2 { x1: Allocation, x2: Allocation }\nfn mix(a: C, b: C) -> u32 { let C { at, own, life } = a; let o1 = own; let l1 = life; let p1 = at; { let C { at, own, life } = b; let z = free(C { at: p1, own: own, life: l1 }); let y = free(C { at: at, own: o1, life: life }); z } }\n'+M('let a = '+MK%('return unit;',5)+'; let b = '+MK%('let z = free(a); return unit;',6)+'; let k = mix(a, b); unit')
W['s7_cross_ok']=W['s6_cross_neg'].replace('own: own, life: l1','own: o1, life: l1').replace('at: at, own: o1, life: life','at: at, own: own, life: life')
W['s8_crossdom_neg']=W['s7_cross_ok'].replace('own: o1, life: l1','own: o1, life: life').replace('at: at, own: own, life: life })','at: at, own: own, life: l1 })')
# conditional destroy inside function (state differs by arm)
W['s9_cond_neg']=A+'fn maybe(c: C, f: bool) -> u32 { let C { at, own, life } = c; if (f) { let e = loan_exclusive_read(life) { |x| destroy(at, x) }; deallocate(own, erase_slot<Node>(e)) } else { unit }; finalize_domain(life); u32(1) }\n'+M('let a = '+MK%('return unit;',5)+'; let k = maybe(a, true); unit')
W['s10_cond_all_ok']=A+'fn maybe(c: C, f: bool) -> u32 { if (f) { free(c) } else { let z = free(c); u32(1) } }\n'+M('let a = '+MK%('return unit;',5)+'; let k = maybe(a, true); assert(k == u32(5))')
# two exits from function w/ freed / returned
W['s11_exit_neg']=A+'fn f(c: C, b: bool) -> C { if (b) { let z = free(c); return c; } else { unit }; c }\n'+M('unit')
# none arm uses value of grant arms: outer pointer selection
W['s12_ptrsel_ok']=A+M('let a = '+MK%('return unit;',5)+'; let C { at, own, life } = a; let p = match try_allocate_one<u8>() { None => { let z = free(C { at: at, own: own, life: life }); return unit; }, Some(g) => { let OneBacking { allocation, raw } = g; deallocate(allocation, raw); at }, }; let k = loan_read(life) { |s| let r = ref_from_ptr(read, p, s); read(r@key) }; assert(k == u32(5)); let z = free(C { at: p, own: own, life: life }); assert(z == u32(5))')
# Some arm frees outer owner, None returns: pointer then stale
W['s13_armfree_neg']=A+M('let a = '+MK%('return unit;',5)+'; let C { at, own, life } = a; let d = match try_allocate_one<u8>() { None => { let z = free(C { at: at, own: own, life: life }); return unit; }, Some(g) => { let OneBacking { allocation, raw } = g; deallocate(allocation, raw); let e = loan_exclusive_read(life) { |x| destroy(at, x) }; deallocate(own, erase_slot<Node>(e)); life }, }; let k = loan_read(d) { |s| let r = ref_from_ptr(read, at, s); read(r@key) }; finalize_domain(d)')
W['s14_armfree_ok']=W['s13_armfree_neg'].replace(' let k = loan_read(d) { |s| let r = ref_from_ptr(read, at, s); read(r@key) };','')
# nested grants in Some arm, both returned in one product
W['s15_nested_ok']='struct Two { a: Allocation, s: Storage, b: Allocation, t: Storage }\n'+M('let two = match try_allocate_one<u8>() { None => { return unit; }, Some(g) => { let OneBacking { allocation, raw } = g; let x = allocation; let y = raw; match try_allocate_one<u32>() { None => { deallocate(x, y); return unit; }, Some(h) => { let OneBacking { allocation, raw } = h; Two { a: x, s: y, b: allocation, t: raw } }, } }, }; let Two { a, s, b, t } = two; deallocate(b, t); deallocate(a, s)')
W['s16_nested_cross_neg']=W['s15_nested_ok'].replace('deallocate(b, t)','deallocate(b, s)').replace('deallocate(a, s)','deallocate(a, t)')
W['s17_slot_small_neg']='struct S { a: Allocation, s: Storage }\nfn use(x: S) -> S { let S { a, s } = x; let q = into_slot<u32>(s); S { a: a, s: erase_slot<u32>(q) } }\n'+M('let x = match try_allocate_one<u8>() { None => { return unit; }, Some(g) => { let OneBacking { allocation, raw } = g; S { a: allocation, s: raw } }, }; let S { a, s } = use(x); deallocate(a, s)')
W['s18_defmis_neg']='struct S { a: Allocation, s: Storage }\nfn use(x: S, y: S) -> unit { let S { a, s } = x; let a1 = a; let s1 = s; { let S { a, s } = y; deallocate(a1, s); deallocate(a, s1) } }\n'+M('let x = match try_allocate_one<u8>() { None => { return unit; }, Some(g) => { let OneBacking { allocation, raw } = g; S { a: allocation, s: raw } }, }; let y = match try_allocate_one<u8>() { None => { let S { a, s } = x; deallocate(a, s); return unit; }, Some(g) => { let OneBacking { allocation, raw } = g; S { a: allocation, s: raw } }, }; use(x, y)')
W['s19_sameparts_crossfn_ok']=W['s18_defmis_neg'].replace('S { a: allocation, s: raw } }, }; use(x, y)','S { a: allocation, s: raw } }, }; let S { a, s } = x; let a1 = a; let s1 = s; { let S { a, s } = y; use(S { a: a1, s: s }, S { a: a, s: s1 }) }')
W['s20_loopstate_neg']=A+M('let a = '+MK%('return unit;',5)+'; let C { at, own, life } = a; let r = loop (i = u8(0)) { if (i < u8(2)) { let e = loan_exclusive_read(life) { |x| destroy(at, x) }; continue(i + u8(1)); } else { break i; } }; unit')
W['s21_boundtrial_pend_neg']=A+M('let t = try_allocate_one<Node>(); let a = '+MK%('return unit;',5)+'; unit')
W['s22_opt_link_from_carrier_ok']=A+M('let a = '+MK%('return unit;',5)+'; let C { at, own, life } = a; let l = Option<ptr<Node>>::Some(at); let k = loan_read(life) { |s| match l { None => { u32(0) }, Some(q) => { let r = ref_from_ptr(read, q, s); read(r@key) }, } }; assert(k == u32(5)); let z = free(C { at: at, own: own, life: life }); unit')
for k,v in W.items(): open(k+'.nl','w').write(v)
