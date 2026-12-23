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
let l1 = loan_read(life) { |s| let r = ref_from_ptr(read, p1, s); read(r@next) };
let k1_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b2_ = k1_ == u8(99);
if (b2_) { let l2 = loan_read(life) { |s| let r = ref_from_ptr(read, p1, s); read(r@next) };
match try_allocate_one<Node>() { None => { unit }, Some(g3) => {
let OneBacking { allocation, raw } = g3; let al3 = allocation; let v3 = into_slot<Node>(raw);
let p3 = loan_read(life) { |s| initialize(v3, Node { next: Option<ptr<Node>>::None, prev: Option<ptr<Node>>::None, payload: u8(4) }, s) };
let l6 = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@next) };
let x7 = match l6 { None => { u8(0) }, Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } }, };
match try_allocate_one<Node>() { None => { unit }, Some(g4) => {
let OneBacking { allocation, raw } = g4; let al4 = allocation; let v4 = into_slot<Node>(raw);
let p4 = loan_read(life) { |s| initialize(v4, Node { next: Option<ptr<Node>>::None, prev: Option<ptr<Node>>::None, payload: u8(5) }, s) };
let l3 = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@next) };
let x4 = match l3 { None => { u8(0) }, Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } }, };
let t3_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@next, Option<ptr<Node>>::Some(p3)) };
let e4 = loan_exclusive_read(life) { |z| destroy(p4, z) }; let f4 = erase_slot<Node>(e4); deallocate(al4, f4);
unit }, };
let k4_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b5_ = k4_ == u8(99);
if (b5_) { unit } else { let l5 = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@next) };
unit };
let e3 = loan_exclusive_read(life) { |z| destroy(p3, z) }; let f3 = erase_slot<Node>(e3); deallocate(al3, f3);
unit }, };
let e1 = loan_exclusive_read(life) { |z| destroy(p1, z) }; let f1 = erase_slot<Node>(e1); deallocate(al1, f1);
unit } else { let k6_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b7_ = k6_ == u8(99);
let l8 = if (b7_) { Option<ptr<Node>>::Some(p1) } else { Option<ptr<Node>>::Some(p0) };
let e1 = loan_exclusive_read(life) { |z| destroy(p1, z) }; let f1 = erase_slot<Node>(e1); deallocate(al1, f1);
unit };
let k8_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b9_ = k8_ == u8(1);
let l9 = if (b9_) { Option<ptr<Node>>::Some(p2) } else { Option<ptr<Node>>::Some(p0) };
match try_allocate_one<Node>() { None => { unit }, Some(g5) => {
let OneBacking { allocation, raw } = g5; let al5 = allocation; let v5 = into_slot<Node>(raw);
let p5 = loan_read(life) { |s| initialize(v5, Node { next: Option<ptr<Node>>::None, prev: Option<ptr<Node>>::None, payload: u8(6) }, s) };
let l17 = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@next) };
let x18 = match l17 { None => { u8(0) }, Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } }, };
let x10 = match l9 { None => { u8(0) }, Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } }, };
let k10_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b11_ = k10_ == u8(1);
if (b11_) { match try_allocate_one<Node>() { None => { unit }, Some(g6) => {
let OneBacking { allocation, raw } = g6; let al6 = allocation; let v6 = into_slot<Node>(raw);
let p6 = loan_read(life) { |s| initialize(v6, Node { next: Option<ptr<Node>>::None, prev: Option<ptr<Node>>::None, payload: u8(7) }, s) };
let l12 = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@next) };
let x13 = match l12 { None => { u8(0) }, Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } }, };
let x11 = match l9 { None => { u8(0) }, Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } }, };
let t12_ = loan_read(life) { |s| let w = ref_from_ptr(write, p5, s); replace(w@prev, Option<ptr<Node>>::Some(p0)) };
let e6 = loan_exclusive_read(life) { |z| destroy(p6, z) }; let f6 = erase_slot<Node>(e6); deallocate(al6, f6);
unit }, };
unit } else { let l14 = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@prev) };
unit };
let l15 = loan_read(life) { |s| let r = ref_from_ptr(read, p5, s); read(r@next) };
let k13_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b14_ = k13_ == u8(1);
let q16 = if (b14_) { p5 } else { p2 };
let e5 = loan_exclusive_read(life) { |z| destroy(p5, z) }; let f5 = erase_slot<Node>(e5); deallocate(al5, f5);
unit }, };
let l19 = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@next) };
let k15_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b16_ = k15_ == u8(1);
if (b16_) { let k17_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b18_ = k17_ == u8(1);
let l20 = if (b18_) { Option<ptr<Node>>::Some(p2) } else { Option<ptr<Node>>::Some(p2) };
let k19_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b20_ = k19_ == u8(1);
if (b20_) { match try_allocate_one<Node>() { None => { unit }, Some(g7) => {
let OneBacking { allocation, raw } = g7; let al7 = allocation; let v7 = into_slot<Node>(raw);
let p7 = loan_read(life) { |s| initialize(v7, Node { next: Option<ptr<Node>>::None, prev: Option<ptr<Node>>::None, payload: u8(8) }, s) };
let l21 = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@next) };
let x22 = match l21 { None => { u8(0) }, Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } }, };
let t21_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@next, Option<ptr<Node>>::Some(p7)) };
let e7 = loan_exclusive_read(life) { |z| destroy(p7, z) }; let f7 = erase_slot<Node>(e7); deallocate(al7, f7);
unit }, };
let l23 = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@next) };
unit } else { let t22_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@prev, l1) };
let t23_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@next, l20) };
unit };
let e2 = loan_exclusive_read(d2) { |z| destroy(p2, z) }; let f2 = erase_slot<Node>(e2); deallocate(al2, f2);
unit } else { let x24 = match l9 { None => { u8(0) }, Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } }, };
match try_allocate_one<Node>() { None => { unit }, Some(g8) => {
let OneBacking { allocation, raw } = g8; let al8 = allocation; let v8 = into_slot<Node>(raw);
let p8 = loan_read(life) { |s| initialize(v8, Node { next: Option<ptr<Node>>::None, prev: Option<ptr<Node>>::None, payload: u8(9) }, s) };
let l28 = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@next) };
let x29 = match l28 { None => { u8(0) }, Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } }, };
let k24_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b25_ = k24_ == u8(1);
let l25 = if (b25_) { l9 } else { Option<ptr<Node>>::Some(p2) };
match try_allocate_one<Node>() { None => { unit }, Some(g9) => {
let OneBacking { allocation, raw } = g9; let al9 = allocation; let v9 = into_slot<Node>(raw);
let p9 = loan_read(life) { |s| initialize(v9, Node { next: Option<ptr<Node>>::None, prev: Option<ptr<Node>>::None, payload: u8(10) }, s) };
let l26 = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@next) };
let x27 = match l26 { None => { u8(0) }, Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } }, };
let t26_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@next, Option<ptr<Node>>::Some(p9)) };
let e9 = loan_exclusive_read(life) { |z| destroy(p9, z) }; let f9 = erase_slot<Node>(e9); deallocate(al9, f9);
unit }, };
let t27_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@next, Option<ptr<Node>>::Some(p8)) };
let e8 = loan_exclusive_read(life) { |z| destroy(p8, z) }; let f8 = erase_slot<Node>(e8); deallocate(al8, f8);
unit }, };
match try_allocate_one<Node>() { None => { unit }, Some(g10) => {
let OneBacking { allocation, raw } = g10; let al10 = allocation; let v10 = into_slot<Node>(raw);
let p10 = loan_read(life) { |s| initialize(v10, Node { next: Option<ptr<Node>>::None, prev: Option<ptr<Node>>::None, payload: u8(11) }, s) };
match try_allocate_one<Node>() { None => { unit }, Some(g11) => {
let OneBacking { allocation, raw } = g11; let al11 = allocation; let v11 = into_slot<Node>(raw);
let p11 = loan_read(life) { |s| initialize(v11, Node { next: Option<ptr<Node>>::None, prev: Option<ptr<Node>>::None, payload: u8(12) }, s) };
let l30 = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@next) };
let x31 = match l30 { None => { u8(0) }, Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } }, };
let t28_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@next, Option<ptr<Node>>::Some(p11)) };
let e11 = loan_exclusive_read(life) { |z| destroy(p11, z) }; let f11 = erase_slot<Node>(e11); deallocate(al11, f11);
unit }, };
match try_allocate_one<Node>() { None => { unit }, Some(g12) => {
let OneBacking { allocation, raw } = g12; let al12 = allocation; let v12 = into_slot<Node>(raw);
let p12 = loan_read(life) { |s| initialize(v12, Node { next: Option<ptr<Node>>::None, prev: Option<ptr<Node>>::None, payload: u8(13) }, s) };
let l36 = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@next) };
let x37 = match l36 { None => { u8(0) }, Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } }, };
let k29_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b30_ = k29_ == u8(99);
let q32 = if (b30_) { p12 } else { p0 };
let x33 = match l9 { None => { u8(0) }, Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } }, };
let k31_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b32_ = k31_ == u8(99);
let q34 = if (b32_) { p0 } else { p10 };
let l35 = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@prev) };
let t33_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@next, Option<ptr<Node>>::Some(p12)) };
let e12 = loan_exclusive_read(life) { |z| destroy(p12, z) }; let f12 = erase_slot<Node>(e12); deallocate(al12, f12);
unit }, };
let t34_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@next, Option<ptr<Node>>::Some(p10)) };
let e10 = loan_exclusive_read(life) { |z| destroy(p10, z) }; let f10 = erase_slot<Node>(e10); deallocate(al10, f10);
unit }, };
let e2 = loan_exclusive_read(d2) { |z| destroy(p2, z) }; let f2 = erase_slot<Node>(e2); deallocate(al2, f2);
unit };
let t35_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@next, l9) };
let l38 = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@prev) };
let k36_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b37_ = k36_ == u8(1);
let q39 = if (b37_) { p0 } else { p0 };
let t38_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@next, Option<ptr<Node>>::Some(p0)) };
let l40 = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@next) };
finalize_domain(d2);
let e0 = loan_exclusive_read(life) { |z| destroy(p0, z) }; let f0 = erase_slot<Node>(e0); deallocate(al0, f0);
finalize_domain(life);
unit }, }}, }}, }
}
