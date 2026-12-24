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
let t3_ = loan_read(life) { |s| let w = ref_from_ptr(write, p1, s); replace(w@next, Option<ptr<Node>>::Some(p1)) };
let t4_ = loan_read(life) { |s| let w = ref_from_ptr(write, p1, s); replace(w@prev, Option<ptr<Node>>::Some(p2)) };
let t5_ = loan_read(life) { |s| let w = ref_from_ptr(write, p2, s); replace(w@next, Option<ptr<Node>>::Some(p2)) };
let t6_ = loan_read(life) { |s| let w = ref_from_ptr(write, p2, s); replace(w@prev, Option<ptr<Node>>::Some(p1)) };
let k7_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b8_ = k7_ == u8(99);
if (b8_) { let e1 = loan_exclusive_read(life) { |z| destroy(p1, z) }; let f1 = erase_slot<Node>(e1); deallocate(al1, f1);
unit } else { match try_allocate_one<Node>() { None => { unit }, Some(g3) => {
let OneBacking { allocation, raw } = g3; let al3 = allocation; let v3 = into_slot<Node>(raw);
let p3 = loan_read(life) { |s| initialize(v3, Node { next: Option<ptr<Node>>::None, prev: Option<ptr<Node>>::None, payload: u8(4) }, s) };
let k9_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b10_ = k9_ == u8(1);
let q1 = if (b10_) { p0 } else { p2 };
let t11_ = loan_read(life) { |s| let w = ref_from_ptr(write, p3, s); replace(w@next, Option<ptr<Node>>::Some(p1)) };
match try_allocate_one<Node>() { None => { unit }, Some(g4) => {
let OneBacking { allocation, raw } = g4; let al4 = allocation; let v4 = into_slot<Node>(raw);
let p4 = loan_read(life) { |s| initialize(v4, Node { next: Option<ptr<Node>>::None, prev: Option<ptr<Node>>::None, payload: u8(5) }, s) };
let t12_ = loan_read(life) { |s| let w = ref_from_ptr(write, p4, s); replace(w@next, Option<ptr<Node>>::Some(p4)) };
let k13_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b14_ = k13_ == u8(99);
let q2 = if (b14_) { p0 } else { p1 };
let t15_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@next, Option<ptr<Node>>::Some(p3)) };
let k16_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b17_ = k16_ == u8(1);
let q3 = if (b17_) { p1 } else { p1 };
let e4 = loan_exclusive_read(life) { |z| destroy(p4, z) }; let f4 = erase_slot<Node>(e4); deallocate(al4, f4);
unit }, };
let e3 = loan_exclusive_read(life) { |z| destroy(p3, z) }; let f3 = erase_slot<Node>(e3); deallocate(al3, f3);
unit }, };
let t18_ = loan_read(life) { |s| let w = ref_from_ptr(write, p1, s); replace(w@prev, Option<ptr<Node>>::Some(p0)) };
match try_allocate_one<Node>() { None => { unit }, Some(g5) => {
let OneBacking { allocation, raw } = g5; let al5 = allocation; let v5 = into_slot<Node>(raw);
let p5 = loan_read(life) { |s| initialize(v5, Node { next: Option<ptr<Node>>::None, prev: Option<ptr<Node>>::None, payload: u8(6) }, s) };
let l4 = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@next) };
let t19_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@prev, Option<ptr<Node>>::Some(p5)) };
let l5 = loan_read(life) { |s| let r = ref_from_ptr(read, p2, s); read(r@next) };
let k20_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b21_ = k20_ == u8(99);
if (b21_) { let x6 = match l4 { None => { u8(0) }, Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } }, };
unit } else { let l7 = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@next) };
unit };
let e5 = loan_exclusive_read(life) { |z| destroy(p5, z) }; let f5 = erase_slot<Node>(e5); deallocate(al5, f5);
unit }, };
let e1 = loan_exclusive_read(life) { |z| destroy(p1, z) }; let f1 = erase_slot<Node>(e1); deallocate(al1, f1);
unit };
let t22_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@next, Option<ptr<Node>>::Some(p2)) };
match try_allocate_one<Node>() { None => { unit }, Some(g6) => {
let OneBacking { allocation, raw } = g6; let al6 = allocation; let v6 = into_slot<Node>(raw);
let p6 = loan_read(life) { |s| initialize(v6, Node { next: Option<ptr<Node>>::None, prev: Option<ptr<Node>>::None, payload: u8(7) }, s) };
let k23_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b24_ = k23_ == u8(1);
let q8 = if (b24_) { p2 } else { p0 };
match try_allocate_one<Node>() { None => { unit }, Some(g7) => {
let OneBacking { allocation, raw } = g7; let al7 = allocation; let v7 = into_slot<Node>(raw);
let p7 = loan_read(life) { |s| initialize(v7, Node { next: Option<ptr<Node>>::None, prev: Option<ptr<Node>>::None, payload: u8(8) }, s) };
let t25_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@prev, Option<ptr<Node>>::Some(p2)) };
let e7 = loan_exclusive_read(life) { |z| destroy(p7, z) }; let f7 = erase_slot<Node>(e7); deallocate(al7, f7);
unit }, };
let k26_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b27_ = k26_ == u8(1);
if (b27_) { let k28_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b29_ = k28_ == u8(1);
if (b29_) { let l9 = loan_read(life) { |s| let r = ref_from_ptr(read, p2, s); read(r@next) };
let t30_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@next, Option<ptr<Node>>::Some(p0)) };
let t31_ = loan_read(life) { |s| let w = ref_from_ptr(write, p6, s); replace(w@prev, Option<ptr<Node>>::Some(p2)) };
unit } else { unit };
let l10 = loan_read(life) { |s| let r = ref_from_ptr(read, p2, s); read(r@next) };
unit } else { let k32_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b33_ = k32_ == u8(99);
if (b33_) { let k34_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b35_ = k34_ == u8(99);
let q11 = if (b35_) { p2 } else { p0 };
unit } else { let l12 = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@next) };
let l13 = loan_read(life) { |s| let r = ref_from_ptr(read, q8, s); read(r@next) };
unit };
let t36_ = loan_read(life) { |s| let w = ref_from_ptr(write, p2, s); replace(w@next, Option<ptr<Node>>::None) };
unit };
let e6 = loan_exclusive_read(life) { |z| destroy(p6, z) }; let f6 = erase_slot<Node>(e6); deallocate(al6, f6);
unit }, };
let k37_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b38_ = k37_ == u8(1);
let l14 = if (b38_) { Option<ptr<Node>>::Some(p2) } else { Option<ptr<Node>>::Some(p2) };
let k39_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b40_ = k39_ == u8(99);
if (b40_) { unit } else { let l15 = loan_read(life) { |s| let r = ref_from_ptr(read, p2, s); read(r@next) };
let t41_ = loan_read(life) { |s| let w = ref_from_ptr(write, p2, s); replace(w@next, Option<ptr<Node>>::Some(p2)) };
unit };
let l16 = loan_read(life) { |s| let r = ref_from_ptr(read, p2, s); read(r@prev) };
let l17 = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@next) };
let k42_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b43_ = k42_ == u8(1);
let q18 = if (b43_) { p2 } else { p2 };
let x19 = match l16 { None => { u8(0) }, Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } }, };
let e2 = loan_exclusive_read(life) { |z| destroy(p2, z) }; let f2 = erase_slot<Node>(e2); deallocate(al2, f2);
let e0 = loan_exclusive_read(life) { |z| destroy(p0, z) }; let f0 = erase_slot<Node>(e0); deallocate(al0, f0);
finalize_domain(life);
unit }, }}, }}, }
}
