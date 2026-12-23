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
let l1 = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@next) };
let t1_ = loan_read(life) { |s| let w = ref_from_ptr(write, p2, s); replace(w@next, l1) };
let l2 = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@prev) };
match try_allocate_one<Node>() { None => { unit }, Some(g3) => {
let OneBacking { allocation, raw } = g3; let al3 = allocation; let v3 = into_slot<Node>(raw);
let p3 = loan_read(life) { |s| initialize(v3, Node { next: Option<ptr<Node>>::None, prev: Option<ptr<Node>>::None, payload: u8(4) }, s) };
let k2_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b3_ = k2_ == u8(99);
let l3 = if (b3_) { Option<ptr<Node>>::Some(p0) } else { l2 };
let t4_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@next, Option<ptr<Node>>::Some(p0)) };
let e3 = loan_exclusive_read(life) { |z| destroy(p3, z) }; let f3 = erase_slot<Node>(e3); deallocate(al3, f3);
unit }, };
let k5_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b6_ = k5_ == u8(1);
if (b6_) { match try_allocate_one<Node>() { None => { unit }, Some(g4) => {
let OneBacking { allocation, raw } = g4; let al4 = allocation; let v4 = into_slot<Node>(raw);
let p4 = loan_read(life) { |s| initialize(v4, Node { next: Option<ptr<Node>>::None, prev: Option<ptr<Node>>::None, payload: u8(5) }, s) };
let l4 = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@next) };
let x5 = match l4 { None => { u8(0) }, Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } }, };
assert(x5 == u8(1));
let t7_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@next, Option<ptr<Node>>::Some(p4)) };
let e4 = loan_exclusive_read(life) { |z| destroy(p4, z) }; let f4 = erase_slot<Node>(e4); deallocate(al4, f4);
unit }, };
let t8_ = loan_read(life) { |s| let w = ref_from_ptr(write, p1, s); replace(w@next, l2) };
let t9_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@next, Option<ptr<Node>>::Some(p0)) };
unit } else { match try_allocate_one<Node>() { None => { unit }, Some(g5) => {
let OneBacking { allocation, raw } = g5; let al5 = allocation; let v5 = into_slot<Node>(raw);
let p5 = loan_read(life) { |s| initialize(v5, Node { next: Option<ptr<Node>>::None, prev: Option<ptr<Node>>::None, payload: u8(6) }, s) };
let k10_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b11_ = k10_ == u8(1);
if (b11_) { unit } else { let l6 = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@prev) };
let l7 = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@prev) };
unit };
let t12_ = loan_read(life) { |s| let w = ref_from_ptr(write, p1, s); replace(w@prev, Option<ptr<Node>>::Some(p2)) };
let t13_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@next, Option<ptr<Node>>::Some(p5)) };
let e5 = loan_exclusive_read(life) { |z| destroy(p5, z) }; let f5 = erase_slot<Node>(e5); deallocate(al5, f5);
unit }, };
let t14_ = loan_read(life) { |s| let w = ref_from_ptr(write, p2, s); replace(w@next, l2) };
let x8 = match l1 { None => { u8(0) }, Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } }, };
unit };
let k15_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b16_ = k15_ == u8(99);
if (b16_) { let x9 = match l2 { None => { u8(0) }, Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } }, };
let e1 = loan_exclusive_read(life) { |z| destroy(p1, z) }; let f1 = erase_slot<Node>(e1); deallocate(al1, f1);
unit } else { let k17_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b18_ = k17_ == u8(1);
if (b18_) { unit } else { let k19_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b20_ = k19_ == u8(1);
if (b20_) { unit } else { let x10 = match l1 { None => { u8(0) }, Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } }, };
unit };
unit };
let k21_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b22_ = k21_ == u8(99);
if (b22_) { let t23_ = loan_read(life) { |s| let w = ref_from_ptr(write, p1, s); replace(w@next, Option<ptr<Node>>::Some(p1)) };
let l11 = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@next) };
unit } else { unit };
let e1 = loan_exclusive_read(life) { |z| destroy(p1, z) }; let f1 = erase_slot<Node>(e1); deallocate(al1, f1);
unit };
let k24_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b25_ = k24_ == u8(1);
if (b25_) { unit } else { let k26_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b27_ = k26_ == u8(99);
let l12 = if (b27_) { Option<ptr<Node>>::Some(p0) } else { Option<ptr<Node>>::Some(p0) };
unit };
let k28_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b29_ = k28_ == u8(1);
if (b29_) { let t30_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@next, l2) };
let k31_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b32_ = k31_ == u8(99);
let l13 = if (b32_) { Option<ptr<Node>>::Some(p0) } else { Option<ptr<Node>>::Some(p2) };
let e2 = loan_exclusive_read(life) { |z| destroy(p2, z) }; let f2 = erase_slot<Node>(e2); deallocate(al2, f2);
unit } else { let t33_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@next, Option<ptr<Node>>::Some(p0)) };
let e2 = loan_exclusive_read(life) { |z| destroy(p2, z) }; let f2 = erase_slot<Node>(e2); deallocate(al2, f2);
unit };
let l14 = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@prev) };
match try_allocate_one<Node>() { None => { unit }, Some(g6) => {
let OneBacking { allocation, raw } = g6; let al6 = allocation; let v6 = into_slot<Node>(raw);
let p6 = loan_read(life) { |s| initialize(v6, Node { next: Option<ptr<Node>>::None, prev: Option<ptr<Node>>::None, payload: u8(7) }, s) };
let l16 = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@next) };
let x17 = match l16 { None => { u8(0) }, Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } }, };
assert(x17 == u8(0));
let l15 = loan_read(life) { |s| let r = ref_from_ptr(read, p6, s); read(r@next) };
let t34_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@next, Option<ptr<Node>>::Some(p6)) };
let e6 = loan_exclusive_read(life) { |z| destroy(p6, z) }; let f6 = erase_slot<Node>(e6); deallocate(al6, f6);
unit }, };
let t35_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@prev, l2) };
let e0 = loan_exclusive_read(life) { |z| destroy(p0, z) }; let f0 = erase_slot<Node>(e0); deallocate(al0, f0);
finalize_domain(life);
unit }, }}, }}, }
}
