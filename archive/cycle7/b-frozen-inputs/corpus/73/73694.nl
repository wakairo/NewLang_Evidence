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
let t1_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@next, Option<ptr<Node>>::Some(p0)) };
let t2_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@prev, Option<ptr<Node>>::Some(p2)) };
let t3_ = loan_read(life) { |s| let w = ref_from_ptr(write, p1, s); replace(w@next, Option<ptr<Node>>::Some(p0)) };
let t4_ = loan_read(life) { |s| let w = ref_from_ptr(write, p1, s); replace(w@prev, Option<ptr<Node>>::Some(p0)) };
let t5_ = loan_read(life) { |s| let w = ref_from_ptr(write, p2, s); replace(w@next, Option<ptr<Node>>::Some(p2)) };
let t6_ = loan_read(life) { |s| let w = ref_from_ptr(write, p2, s); replace(w@prev, Option<ptr<Node>>::Some(p1)) };
let t7_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@prev, Option<ptr<Node>>::Some(p0)) };
match try_allocate_one<Node>() { None => { unit }, Some(g3) => {
let OneBacking { allocation, raw } = g3; let al3 = allocation; let v3 = into_slot<Node>(raw);
let p3 = loan_read(life) { |s| initialize(v3, Node { next: Option<ptr<Node>>::None, prev: Option<ptr<Node>>::None, payload: u8(4) }, s) };
let e3 = loan_exclusive_read(life) { |z| destroy(p3, z) }; let f3 = erase_slot<Node>(e3); deallocate(al3, f3);
unit }, };
let t8_ = loan_read(life) { |s| let w = ref_from_ptr(write, p1, s); replace(w@next, Option<ptr<Node>>::Some(p1)) };
let k9_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b10_ = k9_ == u8(99);
if (b10_) { let e2 = loan_exclusive_read(life) { |z| destroy(p2, z) }; let f2 = erase_slot<Node>(e2); deallocate(al2, f2);
unit } else { let k11_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b12_ = k11_ == u8(1);
let q1 = if (b12_) { p0 } else { p1 };
let l2 = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@prev) };
let k13_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b14_ = k13_ == u8(99);
if (b14_) { let t15_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@next, Option<ptr<Node>>::Some(p0)) };
unit } else { let k16_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b17_ = k16_ == u8(99);
if (b17_) { let k18_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b19_ = k18_ == u8(1);
let l3 = if (b19_) { Option<ptr<Node>>::Some(p0) } else { Option<ptr<Node>>::Some(p0) };
let l4 = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@next) };
unit } else { let l5 = loan_read(life) { |s| let r = ref_from_ptr(read, p1, s); read(r@next) };
unit };
unit };
let e2 = loan_exclusive_read(life) { |z| destroy(p2, z) }; let f2 = erase_slot<Node>(e2); deallocate(al2, f2);
unit };
let t20_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@next, Option<ptr<Node>>::None) };
match try_allocate_one<Node>() { None => { unit }, Some(g4) => {
let OneBacking { allocation, raw } = g4; let al4 = allocation; let v4 = into_slot<Node>(raw);
let p4 = loan_read(life) { |s| initialize(v4, Node { next: Option<ptr<Node>>::None, prev: Option<ptr<Node>>::None, payload: u8(5) }, s) };
let t21_ = loan_read(life) { |s| let w = ref_from_ptr(write, p4, s); replace(w@prev, Option<ptr<Node>>::Some(p4)) };
let k22_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b23_ = k22_ == u8(99);
if (b23_) { let l6 = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@prev) };
unit } else { let k24_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b25_ = k24_ == u8(1);
if (b25_) { unit } else { let k26_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b27_ = k26_ == u8(1);
let q7 = if (b27_) { p1 } else { p4 };
let k28_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b29_ = k28_ == u8(1);
let q8 = if (b29_) { p4 } else { p4 };
unit };
let k30_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b31_ = k30_ == u8(99);
let l9 = if (b31_) { Option<ptr<Node>>::Some(p4) } else { Option<ptr<Node>>::Some(p0) };
let l10 = loan_read(life) { |s| let r = ref_from_ptr(read, p4, s); read(r@next) };
unit };
let e4 = loan_exclusive_read(life) { |z| destroy(p4, z) }; let f4 = erase_slot<Node>(e4); deallocate(al4, f4);
unit }, };
let k32_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b33_ = k32_ == u8(1);
let q11 = if (b33_) { p1 } else { p0 };
let t34_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@prev, Option<ptr<Node>>::Some(p1)) };
let k35_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b36_ = k35_ == u8(1);
let q12 = if (b36_) { p1 } else { p0 };
let t37_ = loan_read(life) { |s| let w = ref_from_ptr(write, p1, s); replace(w@next, Option<ptr<Node>>::Some(p0)) };
let k38_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b39_ = k38_ == u8(1);
let q13 = if (b39_) { p1 } else { p1 };
let e1 = loan_exclusive_read(life) { |z| destroy(p1, z) }; let f1 = erase_slot<Node>(e1); deallocate(al1, f1);
let e0 = loan_exclusive_read(life) { |z| destroy(p0, z) }; let f0 = erase_slot<Node>(e0); deallocate(al0, f0);
finalize_domain(life);
unit }, }}, }}, }
}
