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
let d2 = lifetime_domain(); let OneBacking { allocation, raw } = g2; let al2 = allocation; let v2 = into_slot<Node>(raw);
let p2 = loan_read(d2) { |s| initialize(v2, Node { next: Option<ptr<Node>>::None, prev: Option<ptr<Node>>::None, payload: u8(3) }, s) };
let k1_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b2_ = k1_ == u8(99);
if (b2_) { let k3_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b4_ = k3_ == u8(1);
let q1 = if (b4_) { p0 } else { p1 };
let e2 = loan_exclusive_read(d2) { |z| destroy(p2, z) }; let f2 = erase_slot<Node>(e2); deallocate(al2, f2);
unit } else { let k5_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b6_ = k5_ == u8(1);
if (b6_) { let k7_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b8_ = k7_ == u8(1);
let q2 = if (b8_) { p0 } else { p0 };
unit } else { let t9_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@prev, Option<ptr<Node>>::Some(p0)) };
let k10_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b11_ = k10_ == u8(1);
let q3 = if (b11_) { p2 } else { p0 };
unit };
let k12_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b13_ = k12_ == u8(1);
let q4 = if (b13_) { p1 } else { p2 };
let e2 = loan_exclusive_read(d2) { |z| destroy(p2, z) }; let f2 = erase_slot<Node>(e2); deallocate(al2, f2);
unit };
let l5 = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@prev) };
let l6 = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@prev) };
match try_allocate_one<Node>() { None => { unit }, Some(g3) => {
let OneBacking { allocation, raw } = g3; let al3 = allocation; let v3 = into_slot<Node>(raw);
let p3 = loan_read(life) { |s| initialize(v3, Node { next: Option<ptr<Node>>::None, prev: Option<ptr<Node>>::None, payload: u8(4) }, s) };
let l15 = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@next) };
let x16 = match l15 { None => { u8(0) }, Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } }, };
assert(x16 == u8(0));
let k14_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b15_ = k14_ == u8(1);
if (b15_) { let k16_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b17_ = k16_ == u8(99);
let l7 = if (b17_) { Option<ptr<Node>>::Some(p0) } else { Option<ptr<Node>>::Some(p0) };
let t18_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@next, l5) };
unit } else { let x8 = match l6 { None => { u8(0) }, Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } }, };
unit };
let k19_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b20_ = k19_ == u8(1);
if (b20_) { let l9 = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@next) };
let k21_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b22_ = k21_ == u8(99);
let l10 = if (b22_) { l6 } else { l5 };
let x11 = match l10 { None => { u8(0) }, Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } }, };
assert(x11 == u8(0));
unit } else { unit };
let k23_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b24_ = k23_ == u8(99);
if (b24_) { let k25_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b26_ = k25_ == u8(99);
let l12 = if (b26_) { l5 } else { Option<ptr<Node>>::Some(p1) };
let k27_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b28_ = k27_ == u8(99);
if (b28_) { unit } else { let k29_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b30_ = k29_ == u8(1);
let l13 = if (b30_) { l12 } else { Option<ptr<Node>>::Some(p3) };
let k31_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b32_ = k31_ == u8(99);
let l14 = if (b32_) { Option<ptr<Node>>::Some(p3) } else { Option<ptr<Node>>::Some(p0) };
unit };
unit } else { unit };
let t33_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@next, Option<ptr<Node>>::Some(p3)) };
let e3 = loan_exclusive_read(life) { |z| destroy(p3, z) }; let f3 = erase_slot<Node>(e3); deallocate(al3, f3);
unit }, };
let x17 = match l6 { None => { u8(0) }, Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } }, };
assert(x17 == u8(0));
let t34_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@next, Option<ptr<Node>>::Some(p0)) };
finalize_domain(d2);
let e1 = loan_exclusive_read(life) { |z| destroy(p1, z) }; let f1 = erase_slot<Node>(e1); deallocate(al1, f1);
let e0 = loan_exclusive_read(life) { |z| destroy(p0, z) }; let f0 = erase_slot<Node>(e0); deallocate(al0, f0);
finalize_domain(life);
unit }, }}, }}, }
}
