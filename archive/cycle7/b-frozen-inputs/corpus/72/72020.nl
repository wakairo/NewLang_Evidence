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
let t3_ = loan_read(life) { |s| let w = ref_from_ptr(write, p1, s); replace(w@next, Option<ptr<Node>>::Some(p2)) };
let t4_ = loan_read(life) { |s| let w = ref_from_ptr(write, p1, s); replace(w@prev, Option<ptr<Node>>::Some(p0)) };
let t5_ = loan_read(life) { |s| let w = ref_from_ptr(write, p2, s); replace(w@next, Option<ptr<Node>>::Some(p1)) };
let t6_ = loan_read(life) { |s| let w = ref_from_ptr(write, p2, s); replace(w@prev, Option<ptr<Node>>::Some(p1)) };
let l1 = loan_read(life) { |s| let r = ref_from_ptr(read, p2, s); read(r@next) };
let k7_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b8_ = k7_ == u8(99);
if (b8_) { let t9_ = loan_read(life) { |s| let w = ref_from_ptr(write, p2, s); replace(w@next, Option<ptr<Node>>::Some(p0)) };
let x2 = match l1 { None => { u8(0) }, Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } }, };
let l3 = loan_read(life) { |s| let r = ref_from_ptr(read, p1, s); read(r@next) };
unit } else { unit };
let k10_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b11_ = k10_ == u8(99);
if (b11_) { let l4 = loan_read(life) { |s| let r = ref_from_ptr(read, p2, s); read(r@next) };
let k12_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b13_ = k12_ == u8(1);
if (b13_) { let k14_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b15_ = k14_ == u8(1);
let l5 = if (b15_) { l4 } else { Option<ptr<Node>>::Some(p0) };
let x6 = match l4 { None => { u8(0) }, Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } }, };
unit } else { let t16_ = loan_read(life) { |s| let w = ref_from_ptr(write, p2, s); replace(w@next, Option<ptr<Node>>::Some(p0)) };
let k17_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b18_ = k17_ == u8(99);
let l7 = if (b18_) { Option<ptr<Node>>::Some(p1) } else { Option<ptr<Node>>::Some(p0) };
let k19_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b20_ = k19_ == u8(1);
if (b20_) { let x8 = match l1 { None => { u8(0) }, Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } }, };
unit } else { let x9 = match l7 { None => { u8(0) }, Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } }, };
let t21_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@next, Option<ptr<Node>>::Some(p0)) };
unit };
unit };
let k22_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b23_ = k22_ == u8(99);
if (b23_) { let t24_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@next, l1) };
let x10 = match l4 { None => { u8(0) }, Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } }, };
unit } else { let k25_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b26_ = k25_ == u8(1);
if (b26_) { unit } else { unit };
let k27_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b28_ = k27_ == u8(99);
if (b28_) { let k29_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b30_ = k29_ == u8(99);
let l11 = if (b30_) { Option<ptr<Node>>::Some(p0) } else { Option<ptr<Node>>::Some(p2) };
unit } else { unit };
unit };
let e1 = loan_exclusive_read(life) { |z| destroy(p1, z) }; let f1 = erase_slot<Node>(e1); deallocate(al1, f1);
unit } else { let e1 = loan_exclusive_read(life) { |z| destroy(p1, z) }; let f1 = erase_slot<Node>(e1); deallocate(al1, f1);
unit };
let l12 = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@next) };
match try_allocate_one<Node>() { None => { unit }, Some(g3) => {
let OneBacking { allocation, raw } = g3; let al3 = allocation; let v3 = into_slot<Node>(raw);
let p3 = loan_read(life) { |s| initialize(v3, Node { next: Option<ptr<Node>>::None, prev: Option<ptr<Node>>::None, payload: u8(4) }, s) };
let t31_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@prev, Option<ptr<Node>>::Some(p2)) };
let e3 = loan_exclusive_read(life) { |z| destroy(p3, z) }; let f3 = erase_slot<Node>(e3); deallocate(al3, f3);
unit }, };
let e2 = loan_exclusive_read(life) { |z| destroy(p2, z) }; let f2 = erase_slot<Node>(e2); deallocate(al2, f2);
let e0 = loan_exclusive_read(life) { |z| destroy(p0, z) }; let f0 = erase_slot<Node>(e0); deallocate(al0, f0);
finalize_domain(life);
unit }, }}, }}, }
}
