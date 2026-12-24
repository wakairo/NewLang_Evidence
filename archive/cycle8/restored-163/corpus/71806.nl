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
let t1_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@next, Option<ptr<Node>>::Some(p2)) };
let t2_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@prev, Option<ptr<Node>>::Some(p2)) };
let t3_ = loan_read(life) { |s| let w = ref_from_ptr(write, p1, s); replace(w@next, Option<ptr<Node>>::Some(p2)) };
let t4_ = loan_read(life) { |s| let w = ref_from_ptr(write, p1, s); replace(w@prev, Option<ptr<Node>>::Some(p2)) };
let t5_ = loan_read(life) { |s| let w = ref_from_ptr(write, p2, s); replace(w@next, Option<ptr<Node>>::Some(p0)) };
let t6_ = loan_read(life) { |s| let w = ref_from_ptr(write, p2, s); replace(w@prev, Option<ptr<Node>>::Some(p1)) };
match try_allocate_one<Node>() { None => { unit }, Some(g3) => {
let OneBacking { allocation, raw } = g3; let al3 = allocation; let v3 = into_slot<Node>(raw);
let p3 = loan_read(life) { |s| initialize(v3, Node { next: Option<ptr<Node>>::None, prev: Option<ptr<Node>>::None, payload: u8(4) }, s) };
let k7_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b8_ = k7_ == u8(1);
let q1 = if (b8_) { p2 } else { p3 };
let l2 = loan_read(life) { |s| let r = ref_from_ptr(read, p3, s); read(r@next) };
let e3 = loan_exclusive_read(life) { |z| destroy(p3, z) }; let f3 = erase_slot<Node>(e3); deallocate(al3, f3);
unit }, };
match try_allocate_one<Node>() { None => { unit }, Some(g4) => {
let OneBacking { allocation, raw } = g4; let al4 = allocation; let v4 = into_slot<Node>(raw);
let p4 = loan_read(life) { |s| initialize(v4, Node { next: Option<ptr<Node>>::None, prev: Option<ptr<Node>>::None, payload: u8(5) }, s) };
let l3 = loan_read(life) { |s| let r = ref_from_ptr(read, p2, s); read(r@prev) };
let t9_ = loan_read(life) { |s| let w = ref_from_ptr(write, p4, s); replace(w@next, Option<ptr<Node>>::Some(p4)) };
let t10_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@next, Option<ptr<Node>>::Some(p0)) };
let k11_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b12_ = k11_ == u8(1);
let q4 = if (b12_) { p0 } else { p1 };
let e4 = loan_exclusive_read(life) { |z| destroy(p4, z) }; let f4 = erase_slot<Node>(e4); deallocate(al4, f4);
unit }, };
let k13_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b14_ = k13_ == u8(99);
if (b14_) { let e2 = loan_exclusive_read(life) { |z| destroy(p2, z) }; let f2 = erase_slot<Node>(e2); deallocate(al2, f2);
unit } else { let l5 = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@prev) };
let k15_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b16_ = k15_ == u8(1);
if (b16_) { let k17_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b18_ = k17_ == u8(99);
if (b18_) { let l6 = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@prev) };
unit } else { unit };
unit } else { let x7 = match l5 { None => { u8(0) }, Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } }, };
unit };
let k19_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b20_ = k19_ == u8(1);
if (b20_) { let k21_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b22_ = k21_ == u8(1);
if (b22_) { let k23_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b24_ = k23_ == u8(99);
let q8 = if (b24_) { p0 } else { p1 };
let t25_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@next, Option<ptr<Node>>::Some(p2)) };
let x9 = match l5 { None => { u8(0) }, Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } }, };
unit } else { unit };
unit } else { let x10 = match l5 { None => { u8(0) }, Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } }, };
let k26_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b27_ = k26_ == u8(1);
if (b27_) { unit } else { unit };
unit };
let e2 = loan_exclusive_read(life) { |z| destroy(p2, z) }; let f2 = erase_slot<Node>(e2); deallocate(al2, f2);
unit };
let k28_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b29_ = k28_ == u8(99);
let l11 = if (b29_) { Option<ptr<Node>>::Some(p1) } else { Option<ptr<Node>>::Some(p1) };
let x12 = match l11 { None => { u8(0) }, Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } }, };
let k30_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b31_ = k30_ == u8(99);
if (b31_) { let x13 = match l11 { None => { u8(0) }, Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } }, };
let t32_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@next, Option<ptr<Node>>::Some(p0)) };
match try_allocate_one<Node>() { None => { unit }, Some(g5) => {
let OneBacking { allocation, raw } = g5; let al5 = allocation; let v5 = into_slot<Node>(raw);
let p5 = loan_read(life) { |s| initialize(v5, Node { next: Option<ptr<Node>>::None, prev: Option<ptr<Node>>::None, payload: u8(6) }, s) };
match try_allocate_one<Node>() { None => { unit }, Some(g6) => {
let OneBacking { allocation, raw } = g6; let al6 = allocation; let v6 = into_slot<Node>(raw);
let p6 = loan_read(life) { |s| initialize(v6, Node { next: Option<ptr<Node>>::None, prev: Option<ptr<Node>>::None, payload: u8(7) }, s) };
let k33_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b34_ = k33_ == u8(99);
let q14 = if (b34_) { p5 } else { p1 };
let t35_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@prev, Option<ptr<Node>>::Some(p5)) };
let e6 = loan_exclusive_read(life) { |z| destroy(p6, z) }; let f6 = erase_slot<Node>(e6); deallocate(al6, f6);
unit }, };
let t36_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@next, l11) };
let k37_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b38_ = k37_ == u8(1);
if (b38_) { unit } else { let x15 = match l11 { None => { u8(0) }, Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } }, };
let t39_ = loan_read(life) { |s| let w = ref_from_ptr(write, p1, s); replace(w@next, l11) };
unit };
let e5 = loan_exclusive_read(life) { |z| destroy(p5, z) }; let f5 = erase_slot<Node>(e5); deallocate(al5, f5);
unit }, };
unit } else { unit };
let k40_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b41_ = k40_ == u8(1);
if (b41_) { let e1 = loan_exclusive_read(life) { |z| destroy(p1, z) }; let f1 = erase_slot<Node>(e1); deallocate(al1, f1);
unit } else { let t42_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@next, Option<ptr<Node>>::Some(p0)) };
let e1 = loan_exclusive_read(life) { |z| destroy(p1, z) }; let f1 = erase_slot<Node>(e1); deallocate(al1, f1);
unit };
let l16 = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@prev) };
match try_allocate_one<Node>() { None => { unit }, Some(g7) => {
let OneBacking { allocation, raw } = g7; let al7 = allocation; let v7 = into_slot<Node>(raw);
let p7 = loan_read(life) { |s| initialize(v7, Node { next: Option<ptr<Node>>::None, prev: Option<ptr<Node>>::None, payload: u8(8) }, s) };
let t43_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@next, Option<ptr<Node>>::Some(p0)) };
let e7 = loan_exclusive_read(life) { |z| destroy(p7, z) }; let f7 = erase_slot<Node>(e7); deallocate(al7, f7);
unit }, };
let x17 = match l11 { None => { u8(0) }, Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } }, };
let e0 = loan_exclusive_read(life) { |z| destroy(p0, z) }; let f0 = erase_slot<Node>(e0); deallocate(al0, f0);
finalize_domain(life);
unit }, }}, }}, }
}
