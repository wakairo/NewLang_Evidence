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
let t1_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@prev, Option<ptr<Node>>::Some(p2)) };
match try_allocate_one<Node>() { None => { unit }, Some(g3) => {
let OneBacking { allocation, raw } = g3; let al3 = allocation; let v3 = into_slot<Node>(raw);
let p3 = loan_read(life) { |s| initialize(v3, Node { next: Option<ptr<Node>>::None, prev: Option<ptr<Node>>::None, payload: u8(4) }, s) };
let k2_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b3_ = k2_ == u8(99);
let q1 = if (b3_) { p2 } else { p2 };
match try_allocate_one<Node>() { None => { unit }, Some(g4) => {
let OneBacking { allocation, raw } = g4; let al4 = allocation; let v4 = into_slot<Node>(raw);
let p4 = loan_read(life) { |s| initialize(v4, Node { next: Option<ptr<Node>>::None, prev: Option<ptr<Node>>::None, payload: u8(5) }, s) };
let l2 = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@next) };
let x3 = match l2 { None => { u8(0) }, Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } }, };
match try_allocate_one<Node>() { None => { unit }, Some(g5) => {
let OneBacking { allocation, raw } = g5; let al5 = allocation; let v5 = into_slot<Node>(raw);
let p5 = loan_read(life) { |s| initialize(v5, Node { next: Option<ptr<Node>>::None, prev: Option<ptr<Node>>::None, payload: u8(6) }, s) };
let t4_ = loan_read(life) { |s| let w = ref_from_ptr(write, p1, s); replace(w@prev, Option<ptr<Node>>::Some(p0)) };
let t5_ = loan_read(life) { |s| let w = ref_from_ptr(write, p2, s); replace(w@next, Option<ptr<Node>>::Some(p1)) };
let t6_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@next, Option<ptr<Node>>::Some(p5)) };
let e5 = loan_exclusive_read(life) { |z| destroy(p5, z) }; let f5 = erase_slot<Node>(e5); deallocate(al5, f5);
unit }, };
let t7_ = loan_read(life) { |s| let w = ref_from_ptr(write, p2, s); replace(w@next, Option<ptr<Node>>::None) };
let e4 = loan_exclusive_read(life) { |z| destroy(p4, z) }; let f4 = erase_slot<Node>(e4); deallocate(al4, f4);
unit }, };
match try_allocate_one<Node>() { None => { unit }, Some(g6) => {
let OneBacking { allocation, raw } = g6; let al6 = allocation; let v6 = into_slot<Node>(raw);
let p6 = loan_read(life) { |s| initialize(v6, Node { next: Option<ptr<Node>>::None, prev: Option<ptr<Node>>::None, payload: u8(7) }, s) };
let l6 = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@next) };
let x7 = match l6 { None => { u8(0) }, Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } }, };
let x4 = loan_read(life) { |s| let r = ref_from_ptr(read, q1, s); read(r@payload) };
let k8_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b9_ = k8_ == u8(1);
let q5 = if (b9_) { p0 } else { p3 };
let t10_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@next, Option<ptr<Node>>::Some(p6)) };
let e6 = loan_exclusive_read(life) { |z| destroy(p6, z) }; let f6 = erase_slot<Node>(e6); deallocate(al6, f6);
unit }, };
match try_allocate_one<Node>() { None => { unit }, Some(g7) => {
let OneBacking { allocation, raw } = g7; let al7 = allocation; let v7 = into_slot<Node>(raw);
let p7 = loan_read(life) { |s| initialize(v7, Node { next: Option<ptr<Node>>::None, prev: Option<ptr<Node>>::None, payload: u8(8) }, s) };
let l13 = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@next) };
let x14 = match l13 { None => { u8(0) }, Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } }, };
match try_allocate_one<Node>() { None => { unit }, Some(g8) => {
let OneBacking { allocation, raw } = g8; let al8 = allocation; let v8 = into_slot<Node>(raw);
let p8 = loan_read(life) { |s| initialize(v8, Node { next: Option<ptr<Node>>::None, prev: Option<ptr<Node>>::None, payload: u8(9) }, s) };
let l8 = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@next) };
let x9 = match l8 { None => { u8(0) }, Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } }, };
let e8 = loan_exclusive_read(life) { |z| destroy(p8, z) }; let f8 = erase_slot<Node>(e8); deallocate(al8, f8);
unit }, };
let k11_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b12_ = k11_ == u8(99);
let q10 = if (b12_) { p2 } else { p0 };
let k13_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b14_ = k13_ == u8(99);
let q11 = if (b14_) { p0 } else { p7 };
let k15_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b16_ = k15_ == u8(1);
let q12 = if (b16_) { p3 } else { p0 };
let t17_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@next, Option<ptr<Node>>::Some(p7)) };
let e7 = loan_exclusive_read(life) { |z| destroy(p7, z) }; let f7 = erase_slot<Node>(e7); deallocate(al7, f7);
unit }, };
let e3 = loan_exclusive_read(life) { |z| destroy(p3, z) }; let f3 = erase_slot<Node>(e3); deallocate(al3, f3);
unit }, };
let k18_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b19_ = k18_ == u8(1);
if (b19_) { let k20_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b21_ = k20_ == u8(1);
let q15 = if (b21_) { p2 } else { p0 };
let t22_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@next, Option<ptr<Node>>::Some(p0)) };
unit } else { let k23_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b24_ = k23_ == u8(99);
let q16 = if (b24_) { p0 } else { p1 };
unit };
let k25_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b26_ = k25_ == u8(1);
if (b26_) { let t27_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@next, Option<ptr<Node>>::Some(p2)) };
let t28_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@next, Option<ptr<Node>>::Some(p0)) };
unit } else { let t29_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@next, Option<ptr<Node>>::Some(p2)) };
let l17 = loan_read(life) { |s| let r = ref_from_ptr(read, p2, s); read(r@prev) };
unit };
let t30_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@next, Option<ptr<Node>>::None) };
let t31_ = loan_read(life) { |s| let w = ref_from_ptr(write, p2, s); replace(w@next, Option<ptr<Node>>::Some(p1)) };
let k32_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b33_ = k32_ == u8(1);
let q18 = if (b33_) { p2 } else { p2 };
let k34_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b35_ = k34_ == u8(99);
let q19 = if (b35_) { p1 } else { p2 };
match try_allocate_one<Node>() { None => { unit }, Some(g9) => {
let OneBacking { allocation, raw } = g9; let al9 = allocation; let v9 = into_slot<Node>(raw);
let p9 = loan_read(life) { |s| initialize(v9, Node { next: Option<ptr<Node>>::None, prev: Option<ptr<Node>>::None, payload: u8(10) }, s) };
let k36_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b37_ = k36_ == u8(1);
let q20 = if (b37_) { p1 } else { p1 };
let l21 = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@next) };
let e9 = loan_exclusive_read(life) { |z| destroy(p9, z) }; let f9 = erase_slot<Node>(e9); deallocate(al9, f9);
unit }, };
match try_allocate_one<Node>() { None => { unit }, Some(g10) => {
let OneBacking { allocation, raw } = g10; let al10 = allocation; let v10 = into_slot<Node>(raw);
let p10 = loan_read(life) { |s| initialize(v10, Node { next: Option<ptr<Node>>::None, prev: Option<ptr<Node>>::None, payload: u8(11) }, s) };
let l24 = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@next) };
let x25 = match l24 { None => { u8(0) }, Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } }, };
let t38_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@next, Option<ptr<Node>>::Some(p1)) };
let k39_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b40_ = k39_ == u8(99);
let q22 = if (b40_) { p10 } else { p10 };
let x23 = loan_read(life) { |s| let r = ref_from_ptr(read, q18, s); read(r@payload) };
let t41_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@next, Option<ptr<Node>>::Some(p10)) };
let e10 = loan_exclusive_read(life) { |z| destroy(p10, z) }; let f10 = erase_slot<Node>(e10); deallocate(al10, f10);
unit }, };
match try_allocate_one<Node>() { None => { unit }, Some(g11) => {
let OneBacking { allocation, raw } = g11; let al11 = allocation; let v11 = into_slot<Node>(raw);
let p11 = loan_read(life) { |s| initialize(v11, Node { next: Option<ptr<Node>>::None, prev: Option<ptr<Node>>::None, payload: u8(12) }, s) };
match try_allocate_one<Node>() { None => { unit }, Some(g12) => {
let OneBacking { allocation, raw } = g12; let al12 = allocation; let v12 = into_slot<Node>(raw);
let p12 = loan_read(life) { |s| initialize(v12, Node { next: Option<ptr<Node>>::None, prev: Option<ptr<Node>>::None, payload: u8(13) }, s) };
match try_allocate_one<Node>() { None => { unit }, Some(g13) => {
let OneBacking { allocation, raw } = g13; let al13 = allocation; let v13 = into_slot<Node>(raw);
let p13 = loan_read(life) { |s| initialize(v13, Node { next: Option<ptr<Node>>::None, prev: Option<ptr<Node>>::None, payload: u8(14) }, s) };
let l26 = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@prev) };
let l27 = loan_read(life) { |s| let r = ref_from_ptr(read, p2, s); read(r@next) };
let e13 = loan_exclusive_read(life) { |z| destroy(p13, z) }; let f13 = erase_slot<Node>(e13); deallocate(al13, f13);
unit }, };
let k42_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b43_ = k42_ == u8(99);
let l28 = if (b43_) { Option<ptr<Node>>::Some(p11) } else { Option<ptr<Node>>::Some(p1) };
let k44_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b45_ = k44_ == u8(99);
if (b45_) { let x29 = match l28 { None => { u8(0) }, Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } }, };
unit } else { let x30 = match l28 { None => { u8(0) }, Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } }, };
let x31 = loan_read(life) { |s| let r = ref_from_ptr(read, q19, s); read(r@payload) };
unit };
let x32 = match l28 { None => { u8(0) }, Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } }, };
let e12 = loan_exclusive_read(life) { |z| destroy(p12, z) }; let f12 = erase_slot<Node>(e12); deallocate(al12, f12);
unit }, };
match try_allocate_one<Node>() { None => { unit }, Some(g14) => {
let OneBacking { allocation, raw } = g14; let al14 = allocation; let v14 = into_slot<Node>(raw);
let p14 = loan_read(life) { |s| initialize(v14, Node { next: Option<ptr<Node>>::None, prev: Option<ptr<Node>>::None, payload: u8(15) }, s) };
let l37 = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@next) };
let x38 = match l37 { None => { u8(0) }, Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } }, };
match try_allocate_one<Node>() { None => { unit }, Some(g15) => {
let OneBacking { allocation, raw } = g15; let al15 = allocation; let v15 = into_slot<Node>(raw);
let p15 = loan_read(life) { |s| initialize(v15, Node { next: Option<ptr<Node>>::None, prev: Option<ptr<Node>>::None, payload: u8(16) }, s) };
let k46_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b47_ = k46_ == u8(99);
let q33 = if (b47_) { p1 } else { p11 };
let t48_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@next, Option<ptr<Node>>::Some(p15)) };
let e15 = loan_exclusive_read(life) { |z| destroy(p15, z) }; let f15 = erase_slot<Node>(e15); deallocate(al15, f15);
unit }, };
let k49_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b50_ = k49_ == u8(1);
if (b50_) { unit } else { unit };
match try_allocate_one<Node>() { None => { unit }, Some(g16) => {
let OneBacking { allocation, raw } = g16; let al16 = allocation; let v16 = into_slot<Node>(raw);
let p16 = loan_read(life) { |s| initialize(v16, Node { next: Option<ptr<Node>>::None, prev: Option<ptr<Node>>::None, payload: u8(17) }, s) };
let l34 = loan_read(life) { |s| let r = ref_from_ptr(read, p16, s); read(r@prev) };
let l35 = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@prev) };
let e16 = loan_exclusive_read(life) { |z| destroy(p16, z) }; let f16 = erase_slot<Node>(e16); deallocate(al16, f16);
unit }, };
let k51_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b52_ = k51_ == u8(1);
let q36 = if (b52_) { p1 } else { p1 };
let e14 = loan_exclusive_read(life) { |z| destroy(p14, z) }; let f14 = erase_slot<Node>(e14); deallocate(al14, f14);
unit }, };
let t53_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@next, Option<ptr<Node>>::Some(p11)) };
let e11 = loan_exclusive_read(life) { |z| destroy(p11, z) }; let f11 = erase_slot<Node>(e11); deallocate(al11, f11);
unit }, };
let e2 = loan_exclusive_read(life) { |z| destroy(p2, z) }; let f2 = erase_slot<Node>(e2); deallocate(al2, f2);
let e1 = loan_exclusive_read(life) { |z| destroy(p1, z) }; let f1 = erase_slot<Node>(e1); deallocate(al1, f1);
let e0 = loan_exclusive_read(life) { |z| destroy(p0, z) }; let f0 = erase_slot<Node>(e0); deallocate(al0, f0);
finalize_domain(life);
unit }, }}, }}, }
}
