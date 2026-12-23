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
let t1_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@next, Option<ptr<Node>>::Some(p1)) };
let t2_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@prev, Option<ptr<Node>>::Some(p1)) };
let t3_ = loan_read(life) { |s| let w = ref_from_ptr(write, p1, s); replace(w@next, Option<ptr<Node>>::Some(p0)) };
let t4_ = loan_read(life) { |s| let w = ref_from_ptr(write, p1, s); replace(w@prev, Option<ptr<Node>>::Some(p0)) };
let t5_ = loan_read(life) { |s| let w = ref_from_ptr(write, p2, s); replace(w@next, Option<ptr<Node>>::Some(p1)) };
let t6_ = loan_read(life) { |s| let w = ref_from_ptr(write, p2, s); replace(w@prev, Option<ptr<Node>>::Some(p0)) };
match try_allocate_one<Node>() { None => { unit }, Some(g3) => {
let OneBacking { allocation, raw } = g3; let al3 = allocation; let v3 = into_slot<Node>(raw);
let p3 = loan_read(life) { |s| initialize(v3, Node { next: Option<ptr<Node>>::None, prev: Option<ptr<Node>>::None, payload: u8(4) }, s) };
let t7_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@next, Option<ptr<Node>>::Some(p0)) };
let t8_ = loan_read(life) { |s| let w = ref_from_ptr(write, p2, s); replace(w@prev, Option<ptr<Node>>::Some(p0)) };
let k9_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b10_ = k9_ == u8(99);
if (b10_) { unit } else { let t11_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@next, Option<ptr<Node>>::Some(p0)) };
let k12_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b13_ = k12_ == u8(1);
if (b13_) { let k14_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b15_ = k14_ == u8(1);
let q1 = if (b15_) { p2 } else { p2 };
let k16_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b17_ = k16_ == u8(99);
let q2 = if (b17_) { p2 } else { p0 };
let x3 = loan_read(life) { |s| let r = ref_from_ptr(read, q2, s); read(r@payload) };
assert(x3 == u8(1));
unit } else { let l4 = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@prev) };
unit };
let t18_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@prev, Option<ptr<Node>>::Some(p2)) };
unit };
let e3 = loan_exclusive_read(life) { |z| destroy(p3, z) }; let f3 = erase_slot<Node>(e3); deallocate(al3, f3);
unit }, };
let k19_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b20_ = k19_ == u8(99);
if (b20_) { let e2 = loan_exclusive_read(life) { |z| destroy(p2, z) }; let f2 = erase_slot<Node>(e2); deallocate(al2, f2);
unit } else { let k21_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b22_ = k21_ == u8(1);
let q5 = if (b22_) { p1 } else { p1 };
let k23_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b24_ = k23_ == u8(99);
if (b24_) { unit } else { let l6 = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@next) };
match try_allocate_one<Node>() { None => { unit }, Some(g4) => {
let OneBacking { allocation, raw } = g4; let al4 = allocation; let v4 = into_slot<Node>(raw);
let p4 = loan_read(life) { |s| initialize(v4, Node { next: Option<ptr<Node>>::None, prev: Option<ptr<Node>>::None, payload: u8(5) }, s) };
let t25_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@prev, Option<ptr<Node>>::Some(p2)) };
let e4 = loan_exclusive_read(life) { |z| destroy(p4, z) }; let f4 = erase_slot<Node>(e4); deallocate(al4, f4);
unit }, };
let l7 = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@next) };
unit };
let l8 = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@prev) };
let e2 = loan_exclusive_read(life) { |z| destroy(p2, z) }; let f2 = erase_slot<Node>(e2); deallocate(al2, f2);
unit };
let l9 = loan_read(life) { |s| let r = ref_from_ptr(read, p1, s); read(r@prev) };
let t26_ = loan_read(life) { |s| let w = ref_from_ptr(write, p1, s); replace(w@prev, Option<ptr<Node>>::Some(p0)) };
let k27_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b28_ = k27_ == u8(99);
if (b28_) { let k29_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b30_ = k29_ == u8(1);
if (b30_) { let k31_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b32_ = k31_ == u8(99);
if (b32_) { unit } else { let l10 = loan_read(life) { |s| let r = ref_from_ptr(read, p1, s); read(r@next) };
unit };
let k33_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b34_ = k33_ == u8(99);
if (b34_) { let t35_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@next, Option<ptr<Node>>::Some(p1)) };
unit } else { unit };
unit } else { let t36_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@next, Option<ptr<Node>>::Some(p0)) };
let t37_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@prev, Option<ptr<Node>>::Some(p1)) };
let k38_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b39_ = k38_ == u8(99);
if (b39_) { let t40_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@prev, Option<ptr<Node>>::Some(p1)) };
unit } else { unit };
unit };
let k41_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b42_ = k41_ == u8(1);
if (b42_) { let k43_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b44_ = k43_ == u8(1);
let l11 = if (b44_) { Option<ptr<Node>>::Some(p1) } else { Option<ptr<Node>>::Some(p0) };
unit } else { let l12 = loan_read(life) { |s| let r = ref_from_ptr(read, p1, s); read(r@next) };
let x13 = match l12 { None => { u8(0) }, Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } }, };
unit };
match try_allocate_one<Node>() { None => { unit }, Some(g5) => {
let OneBacking { allocation, raw } = g5; let al5 = allocation; let v5 = into_slot<Node>(raw);
let p5 = loan_read(life) { |s| initialize(v5, Node { next: Option<ptr<Node>>::None, prev: Option<ptr<Node>>::None, payload: u8(6) }, s) };
let x14 = match l9 { None => { u8(0) }, Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } }, };
let e5 = loan_exclusive_read(life) { |z| destroy(p5, z) }; let f5 = erase_slot<Node>(e5); deallocate(al5, f5);
unit }, };
unit } else { match try_allocate_one<Node>() { None => { unit }, Some(g6) => {
let OneBacking { allocation, raw } = g6; let al6 = allocation; let v6 = into_slot<Node>(raw);
let p6 = loan_read(life) { |s| initialize(v6, Node { next: Option<ptr<Node>>::None, prev: Option<ptr<Node>>::None, payload: u8(7) }, s) };
let x15 = match l9 { None => { u8(0) }, Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } }, };
assert(x15 == u8(1));
let e6 = loan_exclusive_read(life) { |z| destroy(p6, z) }; let f6 = erase_slot<Node>(e6); deallocate(al6, f6);
unit }, };
match try_allocate_one<Node>() { None => { unit }, Some(g7) => {
let OneBacking { allocation, raw } = g7; let al7 = allocation; let v7 = into_slot<Node>(raw);
let p7 = loan_read(life) { |s| initialize(v7, Node { next: Option<ptr<Node>>::None, prev: Option<ptr<Node>>::None, payload: u8(8) }, s) };
let t45_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@next, Option<ptr<Node>>::Some(p1)) };
let l16 = loan_read(life) { |s| let r = ref_from_ptr(read, p1, s); read(r@next) };
let t46_ = loan_read(life) { |s| let w = ref_from_ptr(write, p7, s); replace(w@next, l9) };
let e7 = loan_exclusive_read(life) { |z| destroy(p7, z) }; let f7 = erase_slot<Node>(e7); deallocate(al7, f7);
unit }, };
unit };
let e1 = loan_exclusive_read(life) { |z| destroy(p1, z) }; let f1 = erase_slot<Node>(e1); deallocate(al1, f1);
let e0 = loan_exclusive_read(life) { |z| destroy(p0, z) }; let f0 = erase_slot<Node>(e0); deallocate(al0, f0);
finalize_domain(life);
unit }, }}, }}, }
}
