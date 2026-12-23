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
if (b2_) { let t3_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@next, Option<ptr<Node>>::Some(p1)) };
let t4_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@next, Option<ptr<Node>>::Some(p2)) };
let k5_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b6_ = k5_ == u8(99);
let l1 = if (b6_) { Option<ptr<Node>>::Some(p1) } else { Option<ptr<Node>>::Some(p0) };
unit } else { let k7_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b8_ = k7_ == u8(1);
let q2 = if (b8_) { p1 } else { p1 };
let k9_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b10_ = k9_ == u8(99);
if (b10_) { let l3 = loan_read(d2) { |s| let r = ref_from_ptr(read, p2, s); read(r@next) };
match try_allocate_one<Node>() { None => { unit }, Some(g3) => {
let OneBacking { allocation, raw } = g3; let al3 = allocation; let v3 = into_slot<Node>(raw);
let p3 = loan_read(life) { |s| initialize(v3, Node { next: Option<ptr<Node>>::None, prev: Option<ptr<Node>>::None, payload: u8(4) }, s) };
let t11_ = loan_read(life) { |s| let w = ref_from_ptr(write, p3, s); replace(w@next, Option<ptr<Node>>::Some(p1)) };
let e3 = loan_exclusive_read(life) { |z| destroy(p3, z) }; let f3 = erase_slot<Node>(e3); deallocate(al3, f3);
unit }, };
let x4 = match l3 { None => { u8(0) }, Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } }, };
unit } else { unit };
unit };
let t12_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@next, Option<ptr<Node>>::Some(p0)) };
let k13_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b14_ = k13_ == u8(1);
let q5 = if (b14_) { p2 } else { p0 };
let t15_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@prev, Option<ptr<Node>>::Some(p2)) };
let x6 = loan_read(life) { |s| let r = ref_from_ptr(read, q5, s); read(r@payload) };
match try_allocate_one<Node>() { None => { unit }, Some(g4) => {
let OneBacking { allocation, raw } = g4; let al4 = allocation; let v4 = into_slot<Node>(raw);
let p4 = loan_read(life) { |s| initialize(v4, Node { next: Option<ptr<Node>>::None, prev: Option<ptr<Node>>::None, payload: u8(5) }, s) };
let l18 = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@next) };
let x19 = match l18 { None => { u8(0) }, Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } }, };
let k16_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b17_ = k16_ == u8(99);
if (b17_) { let k18_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b19_ = k18_ == u8(99);
let q7 = if (b19_) { p2 } else { p0 };
let k20_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b21_ = k20_ == u8(99);
if (b21_) { unit } else { unit };
let l8 = loan_read(life) { |s| let r = ref_from_ptr(read, p4, s); read(r@prev) };
unit } else { let k22_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b23_ = k22_ == u8(99);
let l9 = if (b23_) { Option<ptr<Node>>::Some(p4) } else { Option<ptr<Node>>::Some(p1) };
match try_allocate_one<Node>() { None => { unit }, Some(g5) => {
let OneBacking { allocation, raw } = g5; let al5 = allocation; let v5 = into_slot<Node>(raw);
let p5 = loan_read(life) { |s| initialize(v5, Node { next: Option<ptr<Node>>::None, prev: Option<ptr<Node>>::None, payload: u8(6) }, s) };
let l12 = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@next) };
let x13 = match l12 { None => { u8(0) }, Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } }, };
let x10 = match l9 { None => { u8(0) }, Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } }, };
let t24_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@next, Option<ptr<Node>>::Some(p1)) };
let l11 = loan_read(d2) { |s| let r = ref_from_ptr(read, p2, s); read(r@next) };
let e5 = loan_exclusive_read(life) { |z| destroy(p5, z) }; let f5 = erase_slot<Node>(e5); deallocate(al5, f5);
unit }, };
let l14 = loan_read(d2) { |s| let r = ref_from_ptr(read, p2, s); read(r@next) };
unit };
let k25_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b26_ = k25_ == u8(99);
let l15 = if (b26_) { Option<ptr<Node>>::Some(p4) } else { Option<ptr<Node>>::Some(p0) };
let x16 = loan_read(life) { |s| let r = ref_from_ptr(read, q5, s); read(r@payload) };
let l17 = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@next) };
let t27_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@next, Option<ptr<Node>>::Some(p4)) };
let e4 = loan_exclusive_read(life) { |z| destroy(p4, z) }; let f4 = erase_slot<Node>(e4); deallocate(al4, f4);
unit }, };
match try_allocate_one<Node>() { None => { unit }, Some(g6) => {
let OneBacking { allocation, raw } = g6; let al6 = allocation; let v6 = into_slot<Node>(raw);
let p6 = loan_read(life) { |s| initialize(v6, Node { next: Option<ptr<Node>>::None, prev: Option<ptr<Node>>::None, payload: u8(7) }, s) };
let l23 = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@next) };
let x24 = match l23 { None => { u8(0) }, Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } }, };
let x20 = loan_read(life) { |s| let r = ref_from_ptr(read, q5, s); read(r@payload) };
let t28_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@next, Option<ptr<Node>>::Some(p2)) };
let k29_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b30_ = k29_ == u8(99);
let q21 = if (b30_) { p1 } else { p6 };
let l22 = loan_read(life) { |s| let r = ref_from_ptr(read, q21, s); read(r@next) };
let t31_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@next, Option<ptr<Node>>::Some(p6)) };
let e6 = loan_exclusive_read(life) { |z| destroy(p6, z) }; let f6 = erase_slot<Node>(e6); deallocate(al6, f6);
unit }, };
let l25 = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@next) };
let e2 = loan_exclusive_read(d2) { |z| destroy(p2, z) }; let f2 = erase_slot<Node>(e2); deallocate(al2, f2);
finalize_domain(d2);
let e1 = loan_exclusive_read(life) { |z| destroy(p1, z) }; let f1 = erase_slot<Node>(e1); deallocate(al1, f1);
let e0 = loan_exclusive_read(life) { |z| destroy(p0, z) }; let f0 = erase_slot<Node>(e0); deallocate(al0, f0);
finalize_domain(life);
unit }, }}, }}, }
}
