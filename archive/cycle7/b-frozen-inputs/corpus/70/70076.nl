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
let t2_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@prev, Option<ptr<Node>>::Some(p1)) };
let t3_ = loan_read(life) { |s| let w = ref_from_ptr(write, p1, s); replace(w@next, Option<ptr<Node>>::Some(p0)) };
let t4_ = loan_read(life) { |s| let w = ref_from_ptr(write, p1, s); replace(w@prev, Option<ptr<Node>>::Some(p1)) };
let t5_ = loan_read(life) { |s| let w = ref_from_ptr(write, p2, s); replace(w@next, Option<ptr<Node>>::Some(p0)) };
let t6_ = loan_read(life) { |s| let w = ref_from_ptr(write, p2, s); replace(w@prev, Option<ptr<Node>>::Some(p2)) };
let l1 = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@prev) };
let l2 = loan_read(life) { |s| let r = ref_from_ptr(read, p2, s); read(r@next) };
let k7_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b8_ = k7_ == u8(1);
let l3 = if (b8_) { Option<ptr<Node>>::Some(p0) } else { Option<ptr<Node>>::Some(p0) };
let k9_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b10_ = k9_ == u8(99);
if (b10_) { let k11_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b12_ = k11_ == u8(1);
if (b12_) { let t13_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@next, Option<ptr<Node>>::Some(p0)) };
let k14_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b15_ = k14_ == u8(1);
if (b15_) { let t16_ = loan_read(life) { |s| let w = ref_from_ptr(write, p2, s); replace(w@next, Option<ptr<Node>>::Some(p0)) };
unit } else { let t17_ = loan_read(life) { |s| let w = ref_from_ptr(write, p1, s); replace(w@prev, Option<ptr<Node>>::Some(p2)) };
unit };
unit } else { unit };
let k18_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b19_ = k18_ == u8(99);
let q4 = if (b19_) { p1 } else { p0 };
let t20_ = loan_read(life) { |s| let w = ref_from_ptr(write, p1, s); replace(w@prev, l3) };
unit } else { let k21_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b22_ = k21_ == u8(99);
let q5 = if (b22_) { p2 } else { p0 };
let t23_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@next, l1) };
let t24_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@prev, Option<ptr<Node>>::Some(p2)) };
unit };
let t25_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@next, Option<ptr<Node>>::Some(p0)) };
match try_allocate_one<Node>() { None => { unit }, Some(g3) => {
let OneBacking { allocation, raw } = g3; let al3 = allocation; let v3 = into_slot<Node>(raw);
let p3 = loan_read(life) { |s| initialize(v3, Node { next: Option<ptr<Node>>::None, prev: Option<ptr<Node>>::None, payload: u8(4) }, s) };
let x6 = match l1 { None => { u8(0) }, Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } }, };
let e3 = loan_exclusive_read(life) { |z| destroy(p3, z) }; let f3 = erase_slot<Node>(e3); deallocate(al3, f3);
unit }, };
let t26_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@next, Option<ptr<Node>>::Some(p0)) };
match try_allocate_one<Node>() { None => { unit }, Some(g4) => {
let OneBacking { allocation, raw } = g4; let al4 = allocation; let v4 = into_slot<Node>(raw);
let p4 = loan_read(life) { |s| initialize(v4, Node { next: Option<ptr<Node>>::None, prev: Option<ptr<Node>>::None, payload: u8(5) }, s) };
let t27_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@prev, Option<ptr<Node>>::Some(p4)) };
let k28_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b29_ = k28_ == u8(1);
if (b29_) { let l7 = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@next) };
let t30_ = loan_read(life) { |s| let w = ref_from_ptr(write, p2, s); replace(w@prev, Option<ptr<Node>>::Some(p0)) };
match try_allocate_one<Node>() { None => { unit }, Some(g5) => {
let OneBacking { allocation, raw } = g5; let al5 = allocation; let v5 = into_slot<Node>(raw);
let p5 = loan_read(life) { |s| initialize(v5, Node { next: Option<ptr<Node>>::None, prev: Option<ptr<Node>>::None, payload: u8(6) }, s) };
let x8 = match l1 { None => { u8(0) }, Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } }, };
let e5 = loan_exclusive_read(life) { |z| destroy(p5, z) }; let f5 = erase_slot<Node>(e5); deallocate(al5, f5);
unit }, };
unit } else { let t31_ = loan_read(life) { |s| let w = ref_from_ptr(write, p2, s); replace(w@next, Option<ptr<Node>>::Some(p4)) };
let t32_ = loan_read(life) { |s| let w = ref_from_ptr(write, p4, s); replace(w@next, Option<ptr<Node>>::Some(p1)) };
let k33_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b34_ = k33_ == u8(99);
if (b34_) { let k35_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b36_ = k35_ == u8(1);
let q9 = if (b36_) { p2 } else { p4 };
unit } else { let t37_ = loan_read(life) { |s| let w = ref_from_ptr(write, p2, s); replace(w@prev, Option<ptr<Node>>::Some(p0)) };
unit };
unit };
let e4 = loan_exclusive_read(life) { |z| destroy(p4, z) }; let f4 = erase_slot<Node>(e4); deallocate(al4, f4);
unit }, };
let l10 = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@prev) };
let k38_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b39_ = k38_ == u8(99);
let l11 = if (b39_) { Option<ptr<Node>>::Some(p2) } else { l2 };
let k40_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b41_ = k40_ == u8(1);
if (b41_) { let x12 = match l10 { None => { u8(0) }, Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } }, };
unit } else { let l13 = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@next) };
let x14 = match l13 { None => { u8(0) }, Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } }, };
unit };
let e2 = loan_exclusive_read(life) { |z| destroy(p2, z) }; let f2 = erase_slot<Node>(e2); deallocate(al2, f2);
let e1 = loan_exclusive_read(life) { |z| destroy(p1, z) }; let f1 = erase_slot<Node>(e1); deallocate(al1, f1);
let e0 = loan_exclusive_read(life) { |z| destroy(p0, z) }; let f0 = erase_slot<Node>(e0); deallocate(al0, f0);
finalize_domain(life);
unit }, }}, }}, }
}
