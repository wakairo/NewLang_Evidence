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
let t1_ = loan_read(life) { |s| let w = ref_from_ptr(write, p2, s); replace(w@next, Option<ptr<Node>>::Some(p1)) };
match try_allocate_one<Node>() { None => { unit }, Some(g3) => {
let OneBacking { allocation, raw } = g3; let al3 = allocation; let v3 = into_slot<Node>(raw);
let p3 = loan_read(life) { |s| initialize(v3, Node { next: Option<ptr<Node>>::None, prev: Option<ptr<Node>>::None, payload: u8(4) }, s) };
let l14 = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@next) };
let x15 = match l14 { None => { u8(0) }, Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } }, };
let k2_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b3_ = k2_ == u8(1);
let q1 = if (b3_) { p0 } else { p3 };
let k4_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b5_ = k4_ == u8(1);
let l2 = if (b5_) { Option<ptr<Node>>::Some(p0) } else { Option<ptr<Node>>::Some(p0) };
match try_allocate_one<Node>() { None => { unit }, Some(g4) => {
let OneBacking { allocation, raw } = g4; let al4 = allocation; let v4 = into_slot<Node>(raw);
let p4 = loan_read(life) { |s| initialize(v4, Node { next: Option<ptr<Node>>::None, prev: Option<ptr<Node>>::None, payload: u8(5) }, s) };
let l5 = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@next) };
let x6 = match l5 { None => { u8(0) }, Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } }, };
let t6_ = loan_read(life) { |s| let w = ref_from_ptr(write, p3, s); replace(w@next, Option<ptr<Node>>::Some(p2)) };
let l3 = loan_read(life) { |s| let r = ref_from_ptr(read, q1, s); read(r@next) };
let k7_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b8_ = k7_ == u8(1);
let l4 = if (b8_) { l2 } else { Option<ptr<Node>>::Some(p2) };
let e4 = loan_exclusive_read(life) { |z| destroy(p4, z) }; let f4 = erase_slot<Node>(e4); deallocate(al4, f4);
unit }, };
match try_allocate_one<Node>() { None => { unit }, Some(g5) => {
let OneBacking { allocation, raw } = g5; let al5 = allocation; let v5 = into_slot<Node>(raw);
let p5 = loan_read(life) { |s| initialize(v5, Node { next: Option<ptr<Node>>::None, prev: Option<ptr<Node>>::None, payload: u8(6) }, s) };
let l12 = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@next) };
let x13 = match l12 { None => { u8(0) }, Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } }, };
let t9_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@next, Option<ptr<Node>>::Some(p1)) };
let x7 = match l2 { None => { u8(0) }, Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } }, };
let l8 = loan_read(life) { |s| let r = ref_from_ptr(read, p5, s); read(r@next) };
match try_allocate_one<Node>() { None => { unit }, Some(g6) => {
let OneBacking { allocation, raw } = g6; let al6 = allocation; let v6 = into_slot<Node>(raw);
let p6 = loan_read(life) { |s| initialize(v6, Node { next: Option<ptr<Node>>::None, prev: Option<ptr<Node>>::None, payload: u8(7) }, s) };
let l10 = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@next) };
let x11 = match l10 { None => { u8(0) }, Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } }, };
let t10_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@prev, Option<ptr<Node>>::Some(p2)) };
let x9 = match l8 { None => { u8(0) }, Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } }, };
let t11_ = loan_read(life) { |s| let w = ref_from_ptr(write, p6, s); replace(w@next, Option<ptr<Node>>::Some(p2)) };
let t12_ = loan_read(life) { |s| let w = ref_from_ptr(write, p6, s); replace(w@next, Option<ptr<Node>>::Some(p0)) };
let t13_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@next, Option<ptr<Node>>::Some(p6)) };
let e6 = loan_exclusive_read(life) { |z| destroy(p6, z) }; let f6 = erase_slot<Node>(e6); deallocate(al6, f6);
unit }, };
let e5 = loan_exclusive_read(life) { |z| destroy(p5, z) }; let f5 = erase_slot<Node>(e5); deallocate(al5, f5);
unit }, };
let t14_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@next, Option<ptr<Node>>::Some(p3)) };
let e3 = loan_exclusive_read(life) { |z| destroy(p3, z) }; let f3 = erase_slot<Node>(e3); deallocate(al3, f3);
unit }, };
match try_allocate_one<Node>() { None => { unit }, Some(g7) => {
let OneBacking { allocation, raw } = g7; let al7 = allocation; let v7 = into_slot<Node>(raw);
let p7 = loan_read(life) { |s| initialize(v7, Node { next: Option<ptr<Node>>::None, prev: Option<ptr<Node>>::None, payload: u8(8) }, s) };
let l17 = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@next) };
let x18 = match l17 { None => { u8(0) }, Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } }, };
let k15_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b16_ = k15_ == u8(99);
let q16 = if (b16_) { p0 } else { p2 };
let t17_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@next, Option<ptr<Node>>::Some(p7)) };
let e7 = loan_exclusive_read(life) { |z| destroy(p7, z) }; let f7 = erase_slot<Node>(e7); deallocate(al7, f7);
unit }, };
let t18_ = loan_read(life) { |s| let w = ref_from_ptr(write, p2, s); replace(w@next, Option<ptr<Node>>::Some(p1)) };
match try_allocate_one<Node>() { None => { unit }, Some(g8) => {
let OneBacking { allocation, raw } = g8; let al8 = allocation; let v8 = into_slot<Node>(raw);
let p8 = loan_read(life) { |s| initialize(v8, Node { next: Option<ptr<Node>>::None, prev: Option<ptr<Node>>::None, payload: u8(9) }, s) };
match try_allocate_one<Node>() { None => { unit }, Some(g9) => {
let OneBacking { allocation, raw } = g9; let al9 = allocation; let v9 = into_slot<Node>(raw);
let p9 = loan_read(life) { |s| initialize(v9, Node { next: Option<ptr<Node>>::None, prev: Option<ptr<Node>>::None, payload: u8(10) }, s) };
let l21 = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@next) };
let x22 = match l21 { None => { u8(0) }, Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } }, };
let t19_ = loan_read(life) { |s| let w = ref_from_ptr(write, p2, s); replace(w@next, Option<ptr<Node>>::Some(p2)) };
let k20_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b21_ = k20_ == u8(1);
if (b21_) { unit } else { let k22_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b23_ = k22_ == u8(1);
let l19 = if (b23_) { Option<ptr<Node>>::Some(p9) } else { Option<ptr<Node>>::Some(p9) };
let l20 = loan_read(life) { |s| let r = ref_from_ptr(read, p9, s); read(r@next) };
unit };
let k24_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b25_ = k24_ == u8(99);
if (b25_) { unit } else { unit };
let e9 = loan_exclusive_read(life) { |z| destroy(p9, z) }; let f9 = erase_slot<Node>(e9); deallocate(al9, f9);
unit }, };
let k26_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b27_ = k26_ == u8(1);
let q23 = if (b27_) { p0 } else { p0 };
let t28_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@next, Option<ptr<Node>>::Some(p8)) };
let e8 = loan_exclusive_read(life) { |z| destroy(p8, z) }; let f8 = erase_slot<Node>(e8); deallocate(al8, f8);
unit }, };
let l24 = loan_read(life) { |s| let r = ref_from_ptr(read, p2, s); read(r@next) };
let t29_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@next, Option<ptr<Node>>::Some(p1)) };
let x25 = match l24 { None => { u8(0) }, Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } }, };
let t30_ = loan_read(life) { |s| let w = ref_from_ptr(write, p1, s); replace(w@next, Option<ptr<Node>>::Some(p0)) };
let x26 = match l24 { None => { u8(0) }, Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } }, };
let e2 = loan_exclusive_read(life) { |z| destroy(p2, z) }; let f2 = erase_slot<Node>(e2); deallocate(al2, f2);
let e1 = loan_exclusive_read(life) { |z| destroy(p1, z) }; let f1 = erase_slot<Node>(e1); deallocate(al1, f1);
let e0 = loan_exclusive_read(life) { |z| destroy(p0, z) }; let f0 = erase_slot<Node>(e0); deallocate(al0, f0);
finalize_domain(life);
unit }, }}, }}, }
}
