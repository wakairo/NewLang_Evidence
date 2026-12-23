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
let b2_ = k1_ == u8(1);
let l1 = if (b2_) { Option<ptr<Node>>::Some(p0) } else { Option<ptr<Node>>::Some(p0) };
let t3_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@next, l1) };
let k4_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b5_ = k4_ == u8(99);
if (b5_) { let x2 = match l1 { None => { u8(0) }, Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } }, };
let t6_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@next, Option<ptr<Node>>::Some(p1)) };
let x3 = match l1 { None => { u8(0) }, Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } }, };
let e2 = loan_exclusive_read(d2) { |z| destroy(p2, z) }; let f2 = erase_slot<Node>(e2); deallocate(al2, f2);
unit } else { let e2 = loan_exclusive_read(d2) { |z| destroy(p2, z) }; let f2 = erase_slot<Node>(e2); deallocate(al2, f2);
unit };
match try_allocate_one<Node>() { None => { unit }, Some(g3) => {
let OneBacking { allocation, raw } = g3; let al3 = allocation; let v3 = into_slot<Node>(raw);
let p3 = loan_read(life) { |s| initialize(v3, Node { next: Option<ptr<Node>>::None, prev: Option<ptr<Node>>::None, payload: u8(4) }, s) };
let k7_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b8_ = k7_ == u8(99);
let l4 = if (b8_) { l1 } else { Option<ptr<Node>>::Some(p1) };
let x5 = match l4 { None => { u8(0) }, Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } }, };
let t9_ = loan_read(life) { |s| let w = ref_from_ptr(write, p3, s); replace(w@prev, l1) };
let t10_ = loan_read(life) { |s| let w = ref_from_ptr(write, p1, s); replace(w@next, Option<ptr<Node>>::Some(p3)) };
let t11_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@next, Option<ptr<Node>>::Some(p3)) };
let e3 = loan_exclusive_read(life) { |z| destroy(p3, z) }; let f3 = erase_slot<Node>(e3); deallocate(al3, f3);
unit }, };
let k12_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b13_ = k12_ == u8(99);
if (b13_) { match try_allocate_one<Node>() { None => { unit }, Some(g4) => {
let OneBacking { allocation, raw } = g4; let al4 = allocation; let v4 = into_slot<Node>(raw);
let p4 = loan_read(life) { |s| initialize(v4, Node { next: Option<ptr<Node>>::None, prev: Option<ptr<Node>>::None, payload: u8(5) }, s) };
let k14_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b15_ = k14_ == u8(1);
if (b15_) { let k16_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b17_ = k16_ == u8(1);
let l6 = if (b17_) { Option<ptr<Node>>::Some(p4) } else { Option<ptr<Node>>::Some(p4) };
let t18_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@prev, Option<ptr<Node>>::Some(p1)) };
unit } else { unit };
let t19_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@next, Option<ptr<Node>>::Some(p4)) };
let e4 = loan_exclusive_read(life) { |z| destroy(p4, z) }; let f4 = erase_slot<Node>(e4); deallocate(al4, f4);
unit }, };
let k20_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b21_ = k20_ == u8(99);
if (b21_) { let l7 = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@prev) };
let k22_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b23_ = k22_ == u8(1);
if (b23_) { let t24_ = loan_read(life) { |s| let w = ref_from_ptr(write, p1, s); replace(w@next, Option<ptr<Node>>::Some(p1)) };
let x8 = match l1 { None => { u8(0) }, Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } }, };
unit } else { let x9 = match l1 { None => { u8(0) }, Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } }, };
let t25_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@next, Option<ptr<Node>>::Some(p0)) };
unit };
let x10 = match l1 { None => { u8(0) }, Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } }, };
unit } else { unit };
unit } else { let k26_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b27_ = k26_ == u8(99);
if (b27_) { let l11 = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@prev) };
let l12 = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@prev) };
unit } else { let t28_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@next, Option<ptr<Node>>::Some(p1)) };
unit };
let l13 = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@next) };
let x14 = match l13 { None => { u8(0) }, Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } }, };
unit };
let t29_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@next, l1) };
let x15 = match l1 { None => { u8(0) }, Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } }, };
let t30_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@next, Option<ptr<Node>>::None) };
let t31_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@next, Option<ptr<Node>>::Some(p1)) };
let k32_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b33_ = k32_ == u8(1);
let l16 = if (b33_) { Option<ptr<Node>>::Some(p1) } else { Option<ptr<Node>>::Some(p1) };
let k34_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b35_ = k34_ == u8(99);
if (b35_) { let t36_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@prev, Option<ptr<Node>>::Some(p1)) };
match try_allocate_one<Node>() { None => { unit }, Some(g5) => {
let OneBacking { allocation, raw } = g5; let al5 = allocation; let v5 = into_slot<Node>(raw);
let p5 = loan_read(life) { |s| initialize(v5, Node { next: Option<ptr<Node>>::None, prev: Option<ptr<Node>>::None, payload: u8(6) }, s) };
let l24 = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@next) };
let x25 = match l24 { None => { u8(0) }, Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } }, };
let x17 = match l1 { None => { u8(0) }, Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } }, };
let l18 = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@prev) };
let l19 = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@prev) };
match try_allocate_one<Node>() { None => { unit }, Some(g6) => {
let OneBacking { allocation, raw } = g6; let al6 = allocation; let v6 = into_slot<Node>(raw);
let p6 = loan_read(life) { |s| initialize(v6, Node { next: Option<ptr<Node>>::None, prev: Option<ptr<Node>>::None, payload: u8(7) }, s) };
let l22 = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@next) };
let x23 = match l22 { None => { u8(0) }, Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } }, };
let x20 = match l18 { None => { u8(0) }, Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } }, };
let l21 = loan_read(life) { |s| let r = ref_from_ptr(read, p6, s); read(r@next) };
let t37_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@next, Option<ptr<Node>>::Some(p6)) };
let e6 = loan_exclusive_read(life) { |z| destroy(p6, z) }; let f6 = erase_slot<Node>(e6); deallocate(al6, f6);
unit }, };
let e5 = loan_exclusive_read(life) { |z| destroy(p5, z) }; let f5 = erase_slot<Node>(e5); deallocate(al5, f5);
unit }, };
unit } else { match try_allocate_one<Node>() { None => { unit }, Some(g7) => {
let OneBacking { allocation, raw } = g7; let al7 = allocation; let v7 = into_slot<Node>(raw);
let p7 = loan_read(life) { |s| initialize(v7, Node { next: Option<ptr<Node>>::None, prev: Option<ptr<Node>>::None, payload: u8(8) }, s) };
let l28 = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@next) };
let x29 = match l28 { None => { u8(0) }, Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } }, };
let k38_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b39_ = k38_ == u8(1);
let l26 = if (b39_) { Option<ptr<Node>>::Some(p0) } else { Option<ptr<Node>>::Some(p7) };
let x27 = match l1 { None => { u8(0) }, Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } }, };
let t40_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@next, Option<ptr<Node>>::Some(p7)) };
let e7 = loan_exclusive_read(life) { |z| destroy(p7, z) }; let f7 = erase_slot<Node>(e7); deallocate(al7, f7);
unit }, };
let k41_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b42_ = k41_ == u8(99);
if (b42_) { match try_allocate_one<Node>() { None => { unit }, Some(g8) => {
let OneBacking { allocation, raw } = g8; let al8 = allocation; let v8 = into_slot<Node>(raw);
let p8 = loan_read(life) { |s| initialize(v8, Node { next: Option<ptr<Node>>::None, prev: Option<ptr<Node>>::None, payload: u8(9) }, s) };
let l32 = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@next) };
let x33 = match l32 { None => { u8(0) }, Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } }, };
let l30 = loan_read(life) { |s| let r = ref_from_ptr(read, p8, s); read(r@next) };
let x31 = match l16 { None => { u8(0) }, Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } }, };
let t43_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@next, Option<ptr<Node>>::Some(p8)) };
let e8 = loan_exclusive_read(life) { |z| destroy(p8, z) }; let f8 = erase_slot<Node>(e8); deallocate(al8, f8);
unit }, };
unit } else { unit };
unit };
finalize_domain(d2);
let e1 = loan_exclusive_read(life) { |z| destroy(p1, z) }; let f1 = erase_slot<Node>(e1); deallocate(al1, f1);
let e0 = loan_exclusive_read(life) { |z| destroy(p0, z) }; let f0 = erase_slot<Node>(e0); deallocate(al0, f0);
finalize_domain(life);
unit }, }}, }}, }
}
