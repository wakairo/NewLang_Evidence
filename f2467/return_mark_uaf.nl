struct Node { next: Option<ptr<Node>>, key: u32 }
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
fn nop() -> unit { return unit; }
fn ten() -> unit { nop(); nop(); nop(); nop(); nop(); nop(); nop(); nop(); nop(); nop() }
fn odd(o: Option<u8>) -> unit { match o { None => { return unit; }, Some(q) => { nop() }, }; nop() }
fn ins(on: bool, p: ptr<Node>, q: ptr<Node>, s: ref<read,LifetimeDomain>) -> unit { if (on) { link(p, Option<ptr<Node>>::Some(q), s); return unit; } else { unit }; unit }
fn main() -> unit {
let pick = chance();
let a_g = match try_allocate_one<Node>() { None => { return unit; }, Some(g) => { g }, };
let b_g = match try_allocate_one<Node>() { None => { { let OneBacking { allocation, raw } = a_g; deallocate(allocation, raw); }; return unit; }, Some(g) => { g }, };
let Oa { a_o, a_r } = owna(a_g); let a_s = into_slot<Node>(a_r);
let Ob { b_o, b_r } = ownb(b_g); let b_s = into_slot<Node>(b_r);
let life = lifetime_domain();
let a = loan_read(life) { |s| initialize(a_s, Node { next: Option<ptr<Node>>::None, key: u32(1) }, s) };
let b = loan_read(life) { |s| initialize(b_s, Node { next: Option<ptr<Node>>::None, key: u32(2) }, s) };
ten();
ten();
ten();
ten();
ten();
nop();
nop();
nop();
nop();
nop();
nop();
nop();
nop();
odd(Option<u8>::None);
loan_read(life) { |s| ins(pick, a, b, s) };
let b_e = loan_exclusive_read(life) { |e| destroy(b, e) }; deallocate(b_o, erase_slot<Node>(b_e));
let m = loan_read(life) { |s| next(a, s) };
let v = match m { None => { u32(0) }, Some(t) => { loan_read(life) { |s| key(t, s) } }, };
assert(v == u32(0));
let a_e = loan_exclusive_read(life) { |e| destroy(a, e) }; deallocate(a_o, erase_slot<Node>(a_e));
finalize_domain(life)
}
