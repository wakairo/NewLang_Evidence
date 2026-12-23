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
let k1_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b2_ = k1_ == u8(99);
if (b2_) { let l1 = loan_read(life) { |s| let r = ref_from_ptr(read, p1, s); read(r@prev) };
let e2 = loan_exclusive_read(life) { |z| destroy(p2, z) }; let f2 = erase_slot<Node>(e2); deallocate(al2, f2);
unit } else { match try_allocate_one<Node>() { None => { unit }, Some(g3) => {
let OneBacking { allocation, raw } = g3; let al3 = allocation; let v3 = into_slot<Node>(raw);
let p3 = loan_read(life) { |s| initialize(v3, Node { next: Option<ptr<Node>>::None, prev: Option<ptr<Node>>::None, payload: u8(4) }, s) };
let l6 = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@next) };
let x7 = match l6 { None => { u8(0) }, Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } }, };
let k3_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b4_ = k3_ == u8(99);
if (b4_) { let t5_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@prev, Option<ptr<Node>>::Some(p1)) };
unit } else { let t6_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@next, Option<ptr<Node>>::Some(p2)) };
let t7_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@next, Option<ptr<Node>>::Some(p3)) };
unit };
let k8_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b9_ = k8_ == u8(99);
let q2 = if (b9_) { p3 } else { p2 };
let k10_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b11_ = k10_ == u8(1);
if (b11_) { let l3 = loan_read(life) { |s| let r = ref_from_ptr(read, p1, s); read(r@prev) };
let x4 = match l3 { None => { u8(0) }, Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } }, };
unit } else { let t12_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@next, Option<ptr<Node>>::Some(p1)) };
let l5 = loan_read(life) { |s| let r = ref_from_ptr(read, q2, s); read(r@next) };
let t13_ = loan_read(life) { |s| let w = ref_from_ptr(write, p3, s); replace(w@next, Option<ptr<Node>>::Some(p3)) };
unit };
let e3 = loan_exclusive_read(life) { |z| destroy(p3, z) }; let f3 = erase_slot<Node>(e3); deallocate(al3, f3);
unit }, };
let t14_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@next, Option<ptr<Node>>::Some(p1)) };
let e2 = loan_exclusive_read(life) { |z| destroy(p2, z) }; let f2 = erase_slot<Node>(e2); deallocate(al2, f2);
unit };
let k15_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b16_ = k15_ == u8(99);
let l8 = if (b16_) { Option<ptr<Node>>::Some(p0) } else { Option<ptr<Node>>::Some(p0) };
match try_allocate_one<Node>() { None => { unit }, Some(g4) => {
let OneBacking { allocation, raw } = g4; let al4 = allocation; let v4 = into_slot<Node>(raw);
let p4 = loan_read(life) { |s| initialize(v4, Node { next: Option<ptr<Node>>::None, prev: Option<ptr<Node>>::None, payload: u8(5) }, s) };
let l9 = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@next) };
let x10 = match l9 { None => { u8(0) }, Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } }, };
let t17_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@next, Option<ptr<Node>>::Some(p4)) };
let e4 = loan_exclusive_read(life) { |z| destroy(p4, z) }; let f4 = erase_slot<Node>(e4); deallocate(al4, f4);
unit }, };
let x11 = match l8 { None => { u8(0) }, Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } }, };
let l12 = loan_read(life) { |s| let r = ref_from_ptr(read, p1, s); read(r@prev) };
let t18_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@next, l12) };
let x13 = match l12 { None => { u8(0) }, Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } }, };
let k19_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b20_ = k19_ == u8(1);
if (b20_) { let x14 = match l12 { None => { u8(0) }, Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } }, };
match try_allocate_one<Node>() { None => { unit }, Some(g5) => {
let OneBacking { allocation, raw } = g5; let al5 = allocation; let v5 = into_slot<Node>(raw);
let p5 = loan_read(life) { |s| initialize(v5, Node { next: Option<ptr<Node>>::None, prev: Option<ptr<Node>>::None, payload: u8(6) }, s) };
let l20 = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@next) };
let x21 = match l20 { None => { u8(0) }, Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } }, };
match try_allocate_one<Node>() { None => { unit }, Some(g6) => {
let OneBacking { allocation, raw } = g6; let al6 = allocation; let v6 = into_slot<Node>(raw);
let p6 = loan_read(life) { |s| initialize(v6, Node { next: Option<ptr<Node>>::None, prev: Option<ptr<Node>>::None, payload: u8(7) }, s) };
let l16 = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@next) };
let x17 = match l16 { None => { u8(0) }, Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } }, };
let k21_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b22_ = k21_ == u8(99);
let q15 = if (b22_) { p1 } else { p6 };
let e6 = loan_exclusive_read(life) { |z| destroy(p6, z) }; let f6 = erase_slot<Node>(e6); deallocate(al6, f6);
unit }, };
let k23_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b24_ = k23_ == u8(99);
let q18 = if (b24_) { p0 } else { p1 };
let l19 = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@next) };
let e5 = loan_exclusive_read(life) { |z| destroy(p5, z) }; let f5 = erase_slot<Node>(e5); deallocate(al5, f5);
unit }, };
unit } else { let k25_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b26_ = k25_ == u8(1);
if (b26_) { let t27_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@next, Option<ptr<Node>>::Some(p0)) };
let t28_ = loan_read(life) { |s| let w = ref_from_ptr(write, p1, s); replace(w@next, Option<ptr<Node>>::Some(p1)) };
unit } else { let t29_ = loan_read(life) { |s| let w = ref_from_ptr(write, p1, s); replace(w@next, l8) };
let l22 = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@next) };
unit };
match try_allocate_one<Node>() { None => { unit }, Some(g7) => {
let OneBacking { allocation, raw } = g7; let al7 = allocation; let v7 = into_slot<Node>(raw);
let p7 = loan_read(life) { |s| initialize(v7, Node { next: Option<ptr<Node>>::None, prev: Option<ptr<Node>>::None, payload: u8(8) }, s) };
match try_allocate_one<Node>() { None => { unit }, Some(g8) => {
let OneBacking { allocation, raw } = g8; let al8 = allocation; let v8 = into_slot<Node>(raw);
let p8 = loan_read(life) { |s| initialize(v8, Node { next: Option<ptr<Node>>::None, prev: Option<ptr<Node>>::None, payload: u8(9) }, s) };
let l23 = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@next) };
let x24 = match l23 { None => { u8(0) }, Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } }, };
let t30_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@prev, Option<ptr<Node>>::Some(p8)) };
let t31_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@next, Option<ptr<Node>>::Some(p8)) };
let e8 = loan_exclusive_read(life) { |z| destroy(p8, z) }; let f8 = erase_slot<Node>(e8); deallocate(al8, f8);
unit }, };
match try_allocate_one<Node>() { None => { unit }, Some(g9) => {
let OneBacking { allocation, raw } = g9; let al9 = allocation; let v9 = into_slot<Node>(raw);
let p9 = loan_read(life) { |s| initialize(v9, Node { next: Option<ptr<Node>>::None, prev: Option<ptr<Node>>::None, payload: u8(10) }, s) };
let l26 = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@next) };
let x27 = match l26 { None => { u8(0) }, Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } }, };
let t32_ = loan_read(life) { |s| let w = ref_from_ptr(write, p1, s); replace(w@next, Option<ptr<Node>>::Some(p1)) };
let k33_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b34_ = k33_ == u8(99);
let l25 = if (b34_) { Option<ptr<Node>>::None } else { Option<ptr<Node>>::Some(p7) };
let t35_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@next, l8) };
let t36_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@next, Option<ptr<Node>>::Some(p9)) };
let e9 = loan_exclusive_read(life) { |z| destroy(p9, z) }; let f9 = erase_slot<Node>(e9); deallocate(al9, f9);
unit }, };
let k37_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b38_ = k37_ == u8(99);
if (b38_) { unit } else { let t39_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@prev, l8) };
let l28 = loan_read(life) { |s| let r = ref_from_ptr(read, p1, s); read(r@prev) };
let l29 = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@prev) };
unit };
let t40_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@next, Option<ptr<Node>>::Some(p7)) };
let e7 = loan_exclusive_read(life) { |z| destroy(p7, z) }; let f7 = erase_slot<Node>(e7); deallocate(al7, f7);
unit }, };
unit };
let e1 = loan_exclusive_read(life) { |z| destroy(p1, z) }; let f1 = erase_slot<Node>(e1); deallocate(al1, f1);
let e0 = loan_exclusive_read(life) { |z| destroy(p0, z) }; let f0 = erase_slot<Node>(e0); deallocate(al0, f0);
finalize_domain(life);
unit }, }}, }}, }
}
