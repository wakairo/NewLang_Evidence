struct Node { next: Option<ptr<Node>>, prev: Option<ptr<Node>>, payload: u8 }
fn main() -> unit {
match try_allocate_one<Node>() { None => { unit }, Some(g0) => {
let life = lifetime_domain(); let OneBacking { allocation, raw } = g0; let al0 = allocation; let v0 = into_slot<Node>(raw);
let p0 = loan_read(life) { |s| initialize(v0, Node { next: Option<ptr<Node>>::None, prev: Option<ptr<Node>>::None, payload: u8(1) }, s) };
match try_allocate_one<Node>() { None => { let e0 = loan_exclusive_read(life) { |z| destroy(p0, z) }; let f0 = erase_slot<Node>(e0); deallocate(al0, f0);
finalize_domain(life);
unit }, Some(g1) => {
let OneBacking { allocation, raw } = g1; let al1 = allocation; let v1 = into_slot<Node>(raw);
let p1 = loan_read(life) { |s| initialize(v1, Node { next: Option<ptr<Node>>::None, prev: Option<ptr<Node>>::None, payload: u8(2) }, s) };
match try_allocate_one<Node>() { None => { let e1 = loan_exclusive_read(life) { |z| destroy(p1, z) }; let f1 = erase_slot<Node>(e1); deallocate(al1, f1);
let e0 = loan_exclusive_read(life) { |z| destroy(p0, z) }; let f0 = erase_slot<Node>(e0); deallocate(al0, f0);
finalize_domain(life);
unit }, Some(g2) => {
let OneBacking { allocation, raw } = g2; let al2 = allocation; let v2 = into_slot<Node>(raw);
let p2 = loan_read(life) { |s| initialize(v2, Node { next: Option<ptr<Node>>::None, prev: Option<ptr<Node>>::None, payload: u8(3) }, s) };
let k1_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b2_ = k1_ == u8(99);
if (b2_) { let t3_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@prev, Option<ptr<Node>>::Some(p1)) };
unit } else { let l1 = loan_read(life) { |s| let r = ref_from_ptr(read, p1, s); read(r@next) };
let l2 = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@next) };
let l3 = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@next) };
unit };
let l4 = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@next) };
let k4_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b5_ = k4_ == u8(99);
if (b5_) { let t6_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@next, Option<ptr<Node>>::Some(p2)) };
let k7_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b8_ = k7_ == u8(99);
if (b8_) { let t9_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@next, l4) };
let l5 = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@prev) };
let t10_ = loan_read(life) { |s| let w = ref_from_ptr(write, p1, s); replace(w@next, Option<ptr<Node>>::Some(p0)) };
unit } else { let k11_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b12_ = k11_ == u8(99);
if (b12_) { let t13_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@prev, Option<ptr<Node>>::Some(p2)) };
unit } else { unit };
let x6 = match l4 { None => { u8(0) }, Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } }, };
unit };
let x7 = match l4 { None => { u8(0) }, Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } }, };
unit } else { let t14_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@prev, Option<ptr<Node>>::Some(p1)) };
unit };
let x8 = match l4 { None => { u8(0) }, Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } }, };
assert(x8 == u8(0));
let k15_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b16_ = k15_ == u8(1);
if (b16_) { let x9 = match l4 { None => { u8(0) }, Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } }, };
assert(x9 == u8(0));
let k17_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b18_ = k17_ == u8(99);
let q10 = if (b18_) { p1 } else { p0 };
unit } else { let x11 = match l4 { None => { u8(0) }, Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } }, };
let l12 = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@next) };
let x13 = match l4 { None => { u8(0) }, Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } }, };
unit };
let k19_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b20_ = k19_ == u8(1);
if (b20_) { let t21_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@next, l4) };
unit } else { let k22_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b23_ = k22_ == u8(1);
let q14 = if (b23_) { p0 } else { p1 };
unit };
let e2 = loan_exclusive_read(life) { |z| destroy(p2, z) }; let f2 = erase_slot<Node>(e2); deallocate(al2, f2);
let e1 = loan_exclusive_read(life) { |z| destroy(p1, z) }; let f1 = erase_slot<Node>(e1); deallocate(al1, f1);
let e0 = loan_exclusive_read(life) { |z| destroy(p0, z) }; let f0 = erase_slot<Node>(e0); deallocate(al0, f0);
finalize_domain(life);
unit }, }}, }}, }
}
