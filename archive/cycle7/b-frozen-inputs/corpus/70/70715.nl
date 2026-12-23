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
let t1_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@prev, Option<ptr<Node>>::None) };
let t2_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@prev, Option<ptr<Node>>::Some(p2)) };
match try_allocate_one<Node>() { None => { unit }, Some(g3) => {
let OneBacking { allocation, raw } = g3; let al3 = allocation; let v3 = into_slot<Node>(raw);
let p3 = loan_read(life) { |s| initialize(v3, Node { next: Option<ptr<Node>>::None, prev: Option<ptr<Node>>::None, payload: u8(4) }, s) };
match try_allocate_one<Node>() { None => { unit }, Some(g4) => {
let OneBacking { allocation, raw } = g4; let al4 = allocation; let v4 = into_slot<Node>(raw);
let p4 = loan_read(life) { |s| initialize(v4, Node { next: Option<ptr<Node>>::None, prev: Option<ptr<Node>>::None, payload: u8(5) }, s) };
let t3_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@next, Option<ptr<Node>>::Some(p1)) };
let k4_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b5_ = k4_ == u8(99);
if (b5_) { let k6_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b7_ = k6_ == u8(1);
let q1 = if (b7_) { p2 } else { p3 };
unit } else { let k8_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b9_ = k8_ == u8(1);
let l2 = if (b9_) { Option<ptr<Node>>::Some(p2) } else { Option<ptr<Node>>::Some(p3) };
unit };
let t10_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@prev, Option<ptr<Node>>::Some(p1)) };
match try_allocate_one<Node>() { None => { unit }, Some(g5) => {
let OneBacking { allocation, raw } = g5; let al5 = allocation; let v5 = into_slot<Node>(raw);
let p5 = loan_read(life) { |s| initialize(v5, Node { next: Option<ptr<Node>>::None, prev: Option<ptr<Node>>::None, payload: u8(6) }, s) };
let l4 = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@next) };
let x5 = match l4 { None => { u8(0) }, Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } }, };
assert(x5 == u8(2));
let l3 = loan_read(d2) { |s| let r = ref_from_ptr(read, p2, s); read(r@next) };
let t11_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@next, Option<ptr<Node>>::Some(p4)) };
let t12_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@next, Option<ptr<Node>>::Some(p5)) };
let e5 = loan_exclusive_read(life) { |z| destroy(p5, z) }; let f5 = erase_slot<Node>(e5); deallocate(al5, f5);
unit }, };
let t13_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@next, Option<ptr<Node>>::Some(p4)) };
let e4 = loan_exclusive_read(life) { |z| destroy(p4, z) }; let f4 = erase_slot<Node>(e4); deallocate(al4, f4);
unit }, };
let t14_ = loan_read(life) { |s| let w = ref_from_ptr(write, p1, s); replace(w@next, Option<ptr<Node>>::None) };
let t15_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@next, Option<ptr<Node>>::Some(p3)) };
let e3 = loan_exclusive_read(life) { |z| destroy(p3, z) }; let f3 = erase_slot<Node>(e3); deallocate(al3, f3);
unit }, };
let k16_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b17_ = k16_ == u8(1);
let q6 = if (b17_) { p2 } else { p1 };
match try_allocate_one<Node>() { None => { unit }, Some(g6) => {
let OneBacking { allocation, raw } = g6; let al6 = allocation; let v6 = into_slot<Node>(raw);
let p6 = loan_read(life) { |s| initialize(v6, Node { next: Option<ptr<Node>>::None, prev: Option<ptr<Node>>::None, payload: u8(7) }, s) };
let k18_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b19_ = k18_ == u8(99);
if (b19_) { let k20_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b21_ = k20_ == u8(99);
let q7 = if (b21_) { p6 } else { p6 };
let l8 = loan_read(d2) { |s| let r = ref_from_ptr(read, p2, s); read(r@prev) };
let t22_ = loan_read(life) { |s| let w = ref_from_ptr(write, p1, s); replace(w@prev, Option<ptr<Node>>::Some(p0)) };
unit } else { let k23_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b24_ = k23_ == u8(1);
let l9 = if (b24_) { Option<ptr<Node>>::Some(p2) } else { Option<ptr<Node>>::Some(p0) };
let t25_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@next, Option<ptr<Node>>::Some(p0)) };
let t26_ = loan_read(d2) { |s| let w = ref_from_ptr(write, p2, s); replace(w@next, Option<ptr<Node>>::Some(p2)) };
unit };
let e6 = loan_exclusive_read(life) { |z| destroy(p6, z) }; let f6 = erase_slot<Node>(e6); deallocate(al6, f6);
unit }, };
let t27_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@next, Option<ptr<Node>>::Some(p2)) };
let k28_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b29_ = k28_ == u8(99);
let l10 = if (b29_) { Option<ptr<Node>>::Some(p1) } else { Option<ptr<Node>>::Some(p0) };
let k30_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b31_ = k30_ == u8(99);
let l11 = if (b31_) { l10 } else { Option<ptr<Node>>::Some(p0) };
let e2 = loan_exclusive_read(d2) { |z| destroy(p2, z) }; let f2 = erase_slot<Node>(e2); deallocate(al2, f2);
finalize_domain(d2);
let e1 = loan_exclusive_read(life) { |z| destroy(p1, z) }; let f1 = erase_slot<Node>(e1); deallocate(al1, f1);
let e0 = loan_exclusive_read(life) { |z| destroy(p0, z) }; let f0 = erase_slot<Node>(e0); deallocate(al0, f0);
finalize_domain(life);
unit }, }}, }}, }
}
