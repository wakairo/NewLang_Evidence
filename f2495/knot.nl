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
fn choose(on: bool, p: ptr<Node>, c: ptr<Node>, q: ptr<Node>, s: ref<read,LifetimeDomain>) -> unit { let w = if (on) { p } else { c }; link(w, Option<ptr<Node>>::Some(q), s); link(w, Option<ptr<Node>>::None, s); unit }
fn exr(on: bool, p: ptr<Node>, q: ptr<Node>, j: usize, k: usize, s: ref<read,LifetimeDomain>) -> usize { if (on) { link(p, Option<ptr<Node>>::Some(q), s); return j; } else { unit }; k }
fn exn(on: bool, p: ptr<Node>, q: ptr<Node>, j: usize, k: usize, s: ref<read,LifetimeDomain>) -> usize { let r = exr(on, p, q, j, k, s); link(p, Option<ptr<Node>>::None, s); r }
fn main() -> unit {
let pick = chance();
let a_g = match try_allocate_one<Node>() { None => { return unit; }, Some(g) => { g }, };
let b_g = match try_allocate_one<Node>() { None => { { let OneBacking { allocation, raw } = a_g; deallocate(allocation, raw); }; return unit; }, Some(g) => { g }, };
let c_g = match try_allocate_one<Node>() { None => { { let OneBacking { allocation, raw } = b_g; deallocate(allocation, raw); }; { let OneBacking { allocation, raw } = a_g; deallocate(allocation, raw); }; return unit; }, Some(g) => { g }, };
let Oa { a_o, a_r } = owna(a_g); let a_s = into_slot<Node>(a_r);
let Ob { b_o, b_r } = ownb(b_g); let b_s = into_slot<Node>(b_r);
let Oc { c_o, c_r } = ownc(c_g); let c_s = into_slot<Node>(c_r);
let life = lifetime_domain();
let a = loan_read(life) { |s| initialize(a_s, Node { next: Option<ptr<Node>>::None, key: u32(1) }, s) };
let b = loan_read(life) { |s| initialize(b_s, Node { next: Option<ptr<Node>>::None, key: u32(2) }, s) };
let c = loan_read(life) { |s| initialize(c_s, Node { next: Option<ptr<Node>>::None, key: u32(3) }, s) };
let c1 = chance(); let c2 = chance(); let j = if (c1) { usize(3) } else { usize(99) }; let k = if (c2) { usize(3) } else { usize(99) }; let c3 = chance(); let mx = if (c3) { usize(3) } else { usize(99) };
let z = if (pick) { j } else { k };
assert(j <= mx);
let n = loan_read(life) { |s| exn(pick, a, b, k, j, s) };
let dx = mx - n;
assert(dx <= mx);
loan_read(life) { |s| choose(pick, a, c, b, s) };
loan_read(life) { |s| choose(pick, a, c, b, s) };
loan_read(life) { |s| choose(pick, a, c, b, s) };
loan_read(life) { |s| choose(pick, a, c, b, s) };
loan_read(life) { |s| choose(pick, a, c, b, s) };
loan_read(life) { |s| choose(pick, a, c, b, s) };
{ let m = loan_read(life) { |s| next(a, s) };
let v = match m { None => { u32(0) }, Some(t) => { loan_read(life) { |s| key(t, s) } }, };
assert(v == u32(0));
unit };
{ let m = loan_read(life) { |s| next(c, s) };
let v = match m { None => { u32(0) }, Some(t) => { loan_read(life) { |s| key(t, s) } }, };
assert(v == u32(0));
unit };
let b_e = loan_exclusive_read(life) { |e| destroy(b, e) }; deallocate(b_o, erase_slot<Node>(b_e));
{ let m = loan_read(life) { |s| next(a, s) };
let v = match m { None => { u32(0) }, Some(t) => { loan_read(life) { |s| key(t, s) } }, };
assert(v == u32(0));
unit };
{ let m = loan_read(life) { |s| next(c, s) };
let v = match m { None => { u32(0) }, Some(t) => { loan_read(life) { |s| key(t, s) } }, };
assert(v == u32(0));
unit };
let a_e = loan_exclusive_read(life) { |e| destroy(a, e) }; deallocate(a_o, erase_slot<Node>(a_e));
let c_e = loan_exclusive_read(life) { |e| destroy(c, e) }; deallocate(c_o, erase_slot<Node>(c_e));
finalize_domain(life)
}
