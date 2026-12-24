struct Node { next: Option<ptr<Node>>, key: u32 }
struct Lease { p: ptr<Node>, o: Allocation }
struct Full { life: LifetimeDomain, p: ptr<Node>, o: Allocation }
struct Oa { a_o: Allocation, a_r: Storage }
fn owna(g: OneBacking) -> Oa { let OneBacking { allocation, raw } = g; Oa { a_o: allocation, a_r: raw } }
struct Ob { b_o: Allocation, b_r: Storage }
fn ownb(g: OneBacking) -> Ob { let OneBacking { allocation, raw } = g; Ob { b_o: allocation, b_r: raw } }
struct Oc { c_o: Allocation, c_r: Storage }
fn ownc(g: OneBacking) -> Oc { let OneBacking { allocation, raw } = g; Oc { c_o: allocation, c_r: raw } }
struct Od { d_o: Allocation, d_r: Storage }
fn ownd(g: OneBacking) -> Od { let OneBacking { allocation, raw } = g; Od { d_o: allocation, d_r: raw } }
fn chance() -> bool {
  match try_allocate_one<u8>() { None => { false }, Some(b) => { let OneBacking { allocation, raw } = b; deallocate(allocation, raw); true }, }
}
fn key(p: ptr<Node>, s: ref<read,LifetimeDomain>) -> u32 { let r = ref_from_ptr(read, p, s); read(r@key) }
fn link(p: ptr<Node>, q: Option<ptr<Node>>, s: ref<read,LifetimeDomain>) -> unit { let r = ref_from_ptr(write, p, s); let o = replace(r@next, q); unit }
fn next(p: ptr<Node>, s: ref<read,LifetimeDomain>) -> Option<ptr<Node>> { let r = ref_from_ptr(read, p, s); read(r@next) }
fn relay(l: Lease) -> Lease { l }
fn relayf(l: Full) -> Full { let Full { life, p, o } = l; Full { life: life, p: p, o: o } }
fn pass(l: LifetimeDomain) -> LifetimeDomain { l }
fn scratch(l: LifetimeDomain) -> LifetimeDomain { let g = match try_allocate_one<u16>() { None => { return l; }, Some(g) => { g }, }; let OneBacking { allocation, raw } = g; deallocate(allocation, raw); l }
fn drop(l: LifetimeDomain, p: ptr<Node>, o: Allocation) -> LifetimeDomain { let em = loan_exclusive_read(l) { |e| destroy(p, e) }; deallocate(o, erase_slot<Node>(em)); l }
fn opt(on: bool) -> Option<u8> { if (on) { Option<u8>::Some(u8(1)) } else { Option<u8>::None } }
fn nop() -> unit { return unit; }
fn ten() -> unit { nop(); nop(); nop(); nop(); nop(); nop(); nop(); nop(); nop(); nop() }
fn odd(o: Option<u8>) -> unit { match o { None => { return unit; }, Some(q) => { nop() }, }; nop() }
fn f3(pick0: bool, pick1: bool, pick2: bool, a: ptr<Node>, b: ptr<Node>, p1: ptr<Node>, s: ref<read,LifetimeDomain>) -> unit { match opt(pick1) { None => {  unit }, Some(zz) => { link(p1, Option<ptr<Node>>::Some(b), s); return unit; }, }; link(p1, Option<ptr<Node>>::Some(a), s); link(a, Option<ptr<Node>>::Some(b), s); unit }
fn f7(cc: bool, pick0: bool, pick1: bool, pick2: bool, a: ptr<Node>, b: ptr<Node>, p1: ptr<Node>, s: ref<read,LifetimeDomain>) -> unit { if (cc) { match opt(pick0) { None => { link(p1, Option<ptr<Node>>::None, s); unit }, Some(o6) => { f3(pick0, pick1, pick2, a, b, p1, s); match opt(pick2) { None => {  unit }, Some(o5) => { match next(a, s) { None => { unit }, Some(t4) => { link(a, next(t4, s), s) }, }; link(a, Option<ptr<Node>>::Some(b), s); unit }, }; unit }, }; return unit; } else {  return unit; } }
fn main() -> unit {
let pick0 = chance();
let pick1 = chance();
let pick2 = chance();
let a_g = match try_allocate_one<Node>() { None => { return unit; }, Some(g) => { g }, };
let b_g = match try_allocate_one<Node>() { None => { { let OneBacking { allocation, raw } = a_g; deallocate(allocation, raw); }; return unit; }, Some(g) => { g }, };
let Oa { a_o, a_r } = owna(a_g); let a_s = into_slot<Node>(a_r);
let Ob { b_o, b_r } = ownb(b_g); let b_s = into_slot<Node>(b_r);
let life = lifetime_domain();
let a = loan_read(life) { |s| initialize(a_s, Node { next: Option<ptr<Node>>::None, key: u32(1) }, s) };
let b = loan_read(life) { |s| initialize(b_s, Node { next: Option<ptr<Node>>::None, key: u32(2) }, s) };
let p1 = if (pick2) { b } else { b };
let o2 = if (pick0) { Option<u8>::Some(u8(1)) } else { Option<u8>::None }; match o2 { None => { loan_read(life) { |s|  unit } }, Some(zo2) => { loan_read(life) { |s| link(b, Option<ptr<Node>>::Some(b), s); link(b, Option<ptr<Node>>::Some(b), s); unit } }, };
loan_read(life) { |s| f7(pick2, pick0, pick1, pick2, a, b, p1, s) };
let z9 = Option<u8>::None; match z9 { None => { loan_read(life) { |s| link(b, next(a, s), s); unit } }, Some(yz9) => { loan_read(life) { |s| match next(b, s) { None => { unit }, Some(t8) => { link(b, next(t8, s), s) }, }; unit } }, };
let p10 = if (pick2) { a } else { b };
let e11 = loan_exclusive_read(life) { |e| destroy(a, e) }; deallocate(a_o, erase_slot<Node>(e11));
let life12 = drop(life, b, b_o);
finalize_domain(life12)
}
