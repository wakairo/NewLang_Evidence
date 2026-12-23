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
match try_allocate_one<Node>() { None => { unit }, Some(g3) => {
let OneBacking { allocation, raw } = g3; let al3 = allocation; let v3 = into_slot<Node>(raw);
let p3 = loan_read(life) { |s| initialize(v3, Node { next: Option<ptr<Node>>::None, prev: Option<ptr<Node>>::None, payload: u8(4) }, s) };
let l1 = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@next) };
let k1_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b2_ = k1_ == u8(99);
if (b2_) { match try_allocate_one<Node>() { None => { unit }, Some(g4) => {
let OneBacking { allocation, raw } = g4; let al4 = allocation; let v4 = into_slot<Node>(raw);
let p4 = loan_read(life) { |s| initialize(v4, Node { next: Option<ptr<Node>>::None, prev: Option<ptr<Node>>::None, payload: u8(5) }, s) };
let l4 = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@next) };
let x5 = match l4 { None => { u8(0) }, Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } }, };
let l2 = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@next) };
let t3_ = loan_read(d2) { |s| let w = ref_from_ptr(write, p2, s); replace(w@next, Option<ptr<Node>>::Some(p3)) };
let x3 = match l1 { None => { u8(0) }, Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } }, };
let t4_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@next, Option<ptr<Node>>::Some(p4)) };
let e4 = loan_exclusive_read(life) { |z| destroy(p4, z) }; let f4 = erase_slot<Node>(e4); deallocate(al4, f4);
unit }, };
let k5_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b6_ = k5_ == u8(99);
if (b6_) { unit } else { unit };
unit } else { let t7_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@prev, Option<ptr<Node>>::Some(p2)) };
let t8_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@next, Option<ptr<Node>>::Some(p3)) };
match try_allocate_one<Node>() { None => { unit }, Some(g5) => {
let OneBacking { allocation, raw } = g5; let al5 = allocation; let v5 = into_slot<Node>(raw);
let p5 = loan_read(life) { |s| initialize(v5, Node { next: Option<ptr<Node>>::None, prev: Option<ptr<Node>>::None, payload: u8(6) }, s) };
let l7 = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@next) };
let x8 = match l7 { None => { u8(0) }, Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } }, };
let l6 = loan_read(life) { |s| let r = ref_from_ptr(read, p1, s); read(r@next) };
let t9_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@next, Option<ptr<Node>>::Some(p5)) };
let e5 = loan_exclusive_read(life) { |z| destroy(p5, z) }; let f5 = erase_slot<Node>(e5); deallocate(al5, f5);
unit }, };
unit };
let l9 = loan_read(life) { |s| let r = ref_from_ptr(read, p3, s); read(r@next) };
let t10_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@next, Option<ptr<Node>>::Some(p3)) };
let e3 = loan_exclusive_read(life) { |z| destroy(p3, z) }; let f3 = erase_slot<Node>(e3); deallocate(al3, f3);
unit }, };
let t11_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@prev, Option<ptr<Node>>::Some(p2)) };
let k12_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b13_ = k12_ == u8(99);
if (b13_) { let t14_ = loan_read(d2) { |s| let w = ref_from_ptr(write, p2, s); replace(w@next, Option<ptr<Node>>::Some(p2)) };
let e2 = loan_exclusive_read(d2) { |z| destroy(p2, z) }; let f2 = erase_slot<Node>(e2); deallocate(al2, f2);
unit } else { let e2 = loan_exclusive_read(d2) { |z| destroy(p2, z) }; let f2 = erase_slot<Node>(e2); deallocate(al2, f2);
unit };
let l10 = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@next) };
let x11 = match l10 { None => { u8(0) }, Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } }, };
match try_allocate_one<Node>() { None => { unit }, Some(g6) => {
let OneBacking { allocation, raw } = g6; let al6 = allocation; let v6 = into_slot<Node>(raw);
let p6 = loan_read(life) { |s| initialize(v6, Node { next: Option<ptr<Node>>::None, prev: Option<ptr<Node>>::None, payload: u8(7) }, s) };
let l19 = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@next) };
let x20 = match l19 { None => { u8(0) }, Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } }, };
let k15_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b16_ = k15_ == u8(99);
if (b16_) { unit } else { let t17_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@next, Option<ptr<Node>>::Some(p0)) };
let t18_ = loan_read(life) { |s| let w = ref_from_ptr(write, p1, s); replace(w@next, Option<ptr<Node>>::Some(p1)) };
unit };
match try_allocate_one<Node>() { None => { unit }, Some(g7) => {
let OneBacking { allocation, raw } = g7; let al7 = allocation; let v7 = into_slot<Node>(raw);
let p7 = loan_read(life) { |s| initialize(v7, Node { next: Option<ptr<Node>>::None, prev: Option<ptr<Node>>::None, payload: u8(8) }, s) };
let l16 = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@next) };
let x17 = match l16 { None => { u8(0) }, Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } }, };
let k19_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b20_ = k19_ == u8(99);
if (b20_) { let k21_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b22_ = k21_ == u8(99);
let q12 = if (b22_) { p6 } else { p6 };
unit } else { let t23_ = loan_read(life) { |s| let w = ref_from_ptr(write, p1, s); replace(w@prev, Option<ptr<Node>>::Some(p1)) };
unit };
let t24_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@next, Option<ptr<Node>>::None) };
match try_allocate_one<Node>() { None => { unit }, Some(g8) => {
let OneBacking { allocation, raw } = g8; let al8 = allocation; let v8 = into_slot<Node>(raw);
let p8 = loan_read(life) { |s| initialize(v8, Node { next: Option<ptr<Node>>::None, prev: Option<ptr<Node>>::None, payload: u8(9) }, s) };
let k25_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b26_ = k25_ == u8(99);
let l13 = if (b26_) { Option<ptr<Node>>::Some(p0) } else { Option<ptr<Node>>::Some(p0) };
let t27_ = loan_read(life) { |s| let w = ref_from_ptr(write, p1, s); replace(w@next, l10) };
let x14 = match l13 { None => { u8(0) }, Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } }, };
let e8 = loan_exclusive_read(life) { |z| destroy(p8, z) }; let f8 = erase_slot<Node>(e8); deallocate(al8, f8);
unit }, };
let l15 = loan_read(life) { |s| let r = ref_from_ptr(read, p7, s); read(r@next) };
let e7 = loan_exclusive_read(life) { |z| destroy(p7, z) }; let f7 = erase_slot<Node>(e7); deallocate(al7, f7);
unit }, };
let t28_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@next, Option<ptr<Node>>::Some(p0)) };
let l18 = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@next) };
let e6 = loan_exclusive_read(life) { |z| destroy(p6, z) }; let f6 = erase_slot<Node>(e6); deallocate(al6, f6);
unit }, };
match try_allocate_one<Node>() { None => { unit }, Some(g9) => {
let OneBacking { allocation, raw } = g9; let al9 = allocation; let v9 = into_slot<Node>(raw);
let p9 = loan_read(life) { |s| initialize(v9, Node { next: Option<ptr<Node>>::None, prev: Option<ptr<Node>>::None, payload: u8(10) }, s) };
let l26 = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@next) };
let x27 = match l26 { None => { u8(0) }, Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } }, };
let l21 = loan_read(life) { |s| let r = ref_from_ptr(read, p1, s); read(r@prev) };
match try_allocate_one<Node>() { None => { unit }, Some(g10) => {
let OneBacking { allocation, raw } = g10; let al10 = allocation; let v10 = into_slot<Node>(raw);
let p10 = loan_read(life) { |s| initialize(v10, Node { next: Option<ptr<Node>>::None, prev: Option<ptr<Node>>::None, payload: u8(11) }, s) };
let l24 = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@next) };
let x25 = match l24 { None => { u8(0) }, Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } }, };
let x22 = match l21 { None => { u8(0) }, Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } }, };
let k29_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b30_ = k29_ == u8(99);
let l23 = if (b30_) { Option<ptr<Node>>::Some(p10) } else { Option<ptr<Node>>::Some(p0) };
let k31_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b32_ = k31_ == u8(1);
if (b32_) { unit } else { let t33_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@next, Option<ptr<Node>>::Some(p10)) };
unit };
let t34_ = loan_read(life) { |s| let w = ref_from_ptr(write, p1, s); replace(w@prev, Option<ptr<Node>>::Some(p10)) };
let t35_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@next, Option<ptr<Node>>::Some(p10)) };
let e10 = loan_exclusive_read(life) { |z| destroy(p10, z) }; let f10 = erase_slot<Node>(e10); deallocate(al10, f10);
unit }, };
let e9 = loan_exclusive_read(life) { |z| destroy(p9, z) }; let f9 = erase_slot<Node>(e9); deallocate(al9, f9);
unit }, };
match try_allocate_one<Node>() { None => { unit }, Some(g11) => {
let OneBacking { allocation, raw } = g11; let al11 = allocation; let v11 = into_slot<Node>(raw);
let p11 = loan_read(life) { |s| initialize(v11, Node { next: Option<ptr<Node>>::None, prev: Option<ptr<Node>>::None, payload: u8(12) }, s) };
let l28 = loan_read(life) { |s| let r = ref_from_ptr(read, p11, s); read(r@prev) };
let t36_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@next, Option<ptr<Node>>::Some(p11)) };
let e11 = loan_exclusive_read(life) { |z| destroy(p11, z) }; let f11 = erase_slot<Node>(e11); deallocate(al11, f11);
unit }, };
match try_allocate_one<Node>() { None => { unit }, Some(g12) => {
let OneBacking { allocation, raw } = g12; let al12 = allocation; let v12 = into_slot<Node>(raw);
let p12 = loan_read(life) { |s| initialize(v12, Node { next: Option<ptr<Node>>::None, prev: Option<ptr<Node>>::None, payload: u8(13) }, s) };
let l34 = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@next) };
let x35 = match l34 { None => { u8(0) }, Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } }, };
match try_allocate_one<Node>() { None => { unit }, Some(g13) => {
let OneBacking { allocation, raw } = g13; let al13 = allocation; let v13 = into_slot<Node>(raw);
let p13 = loan_read(life) { |s| initialize(v13, Node { next: Option<ptr<Node>>::None, prev: Option<ptr<Node>>::None, payload: u8(14) }, s) };
let l31 = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@next) };
let x32 = match l31 { None => { u8(0) }, Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } }, };
let k37_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b38_ = k37_ == u8(99);
if (b38_) { unit } else { unit };
let x29 = match l10 { None => { u8(0) }, Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } }, };
let x30 = match l10 { None => { u8(0) }, Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } }, };
let t39_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@next, Option<ptr<Node>>::Some(p13)) };
let e13 = loan_exclusive_read(life) { |z| destroy(p13, z) }; let f13 = erase_slot<Node>(e13); deallocate(al13, f13);
unit }, };
let l33 = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@prev) };
match try_allocate_one<Node>() { None => { unit }, Some(g14) => {
let OneBacking { allocation, raw } = g14; let al14 = allocation; let v14 = into_slot<Node>(raw);
let p14 = loan_read(life) { |s| initialize(v14, Node { next: Option<ptr<Node>>::None, prev: Option<ptr<Node>>::None, payload: u8(15) }, s) };
let t40_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@next, Option<ptr<Node>>::Some(p14)) };
let e14 = loan_exclusive_read(life) { |z| destroy(p14, z) }; let f14 = erase_slot<Node>(e14); deallocate(al14, f14);
unit }, };
let e12 = loan_exclusive_read(life) { |z| destroy(p12, z) }; let f12 = erase_slot<Node>(e12); deallocate(al12, f12);
unit }, };
let x36 = match l10 { None => { u8(0) }, Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } }, };
let t41_ = loan_read(life) { |s| let w = ref_from_ptr(write, p1, s); replace(w@prev, Option<ptr<Node>>::Some(p0)) };
finalize_domain(d2);
let e1 = loan_exclusive_read(life) { |z| destroy(p1, z) }; let f1 = erase_slot<Node>(e1); deallocate(al1, f1);
let e0 = loan_exclusive_read(life) { |z| destroy(p0, z) }; let f0 = erase_slot<Node>(e0); deallocate(al0, f0);
finalize_domain(life);
unit }, }}, }}, }
}
