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
let l1 = loan_read(life) { |s| let r = ref_from_ptr(read, p2, s); read(r@prev) };
match try_allocate_one<Node>() { None => { unit }, Some(g3) => {
let OneBacking { allocation, raw } = g3; let al3 = allocation; let v3 = into_slot<Node>(raw);
let p3 = loan_read(life) { |s| initialize(v3, Node { next: Option<ptr<Node>>::None, prev: Option<ptr<Node>>::None, payload: u8(4) }, s) };
let l16 = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@next) };
let x17 = match l16 { None => { u8(0) }, Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } }, };
let t1_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@next, Option<ptr<Node>>::Some(p2)) };
let k2_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b3_ = k2_ == u8(99);
if (b3_) { let k4_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b5_ = k4_ == u8(99);
if (b5_) { unit } else { let k6_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b7_ = k6_ == u8(99);
let l2 = if (b7_) { Option<ptr<Node>>::Some(p2) } else { Option<ptr<Node>>::Some(p0) };
unit };
match try_allocate_one<Node>() { None => { unit }, Some(g4) => {
let OneBacking { allocation, raw } = g4; let al4 = allocation; let v4 = into_slot<Node>(raw);
let p4 = loan_read(life) { |s| initialize(v4, Node { next: Option<ptr<Node>>::None, prev: Option<ptr<Node>>::None, payload: u8(5) }, s) };
let l4 = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@next) };
let x5 = match l4 { None => { u8(0) }, Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } }, };
let k8_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b9_ = k8_ == u8(1);
let l3 = if (b9_) { Option<ptr<Node>>::Some(p1) } else { Option<ptr<Node>>::Some(p4) };
let t10_ = loan_read(life) { |s| let w = ref_from_ptr(write, p2, s); replace(w@next, Option<ptr<Node>>::Some(p3)) };
let t11_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@next, Option<ptr<Node>>::Some(p4)) };
let e4 = loan_exclusive_read(life) { |z| destroy(p4, z) }; let f4 = erase_slot<Node>(e4); deallocate(al4, f4);
unit }, };
match try_allocate_one<Node>() { None => { unit }, Some(g5) => {
let OneBacking { allocation, raw } = g5; let al5 = allocation; let v5 = into_slot<Node>(raw);
let p5 = loan_read(life) { |s| initialize(v5, Node { next: Option<ptr<Node>>::None, prev: Option<ptr<Node>>::None, payload: u8(6) }, s) };
let l6 = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@next) };
let x7 = match l6 { None => { u8(0) }, Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } }, };
let e5 = loan_exclusive_read(life) { |z| destroy(p5, z) }; let f5 = erase_slot<Node>(e5); deallocate(al5, f5);
unit }, };
unit } else { let k12_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b13_ = k12_ == u8(99);
if (b13_) { let k14_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b15_ = k14_ == u8(99);
let q8 = if (b15_) { p0 } else { p0 };
let l9 = loan_read(life) { |s| let r = ref_from_ptr(read, q8, s); read(r@next) };
unit } else { let t16_ = loan_read(life) { |s| let w = ref_from_ptr(write, p2, s); replace(w@next, Option<ptr<Node>>::Some(p2)) };
let t17_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@prev, Option<ptr<Node>>::Some(p0)) };
unit };
let x10 = match l1 { None => { u8(0) }, Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } }, };
unit };
match try_allocate_one<Node>() { None => { unit }, Some(g6) => {
let OneBacking { allocation, raw } = g6; let al6 = allocation; let v6 = into_slot<Node>(raw);
let p6 = loan_read(life) { |s| initialize(v6, Node { next: Option<ptr<Node>>::None, prev: Option<ptr<Node>>::None, payload: u8(7) }, s) };
let k18_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b19_ = k18_ == u8(1);
let q11 = if (b19_) { p6 } else { p0 };
let l12 = loan_read(life) { |s| let r = ref_from_ptr(read, q11, s); read(r@next) };
match try_allocate_one<Node>() { None => { unit }, Some(g7) => {
let OneBacking { allocation, raw } = g7; let al7 = allocation; let v7 = into_slot<Node>(raw);
let p7 = loan_read(life) { |s| initialize(v7, Node { next: Option<ptr<Node>>::None, prev: Option<ptr<Node>>::None, payload: u8(8) }, s) };
let x13 = match l1 { None => { u8(0) }, Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } }, };
let l14 = loan_read(life) { |s| let r = ref_from_ptr(read, p7, s); read(r@next) };
let t20_ = loan_read(life) { |s| let w = ref_from_ptr(write, p1, s); replace(w@next, l1) };
let l15 = loan_read(life) { |s| let r = ref_from_ptr(read, q11, s); read(r@next) };
let e7 = loan_exclusive_read(life) { |z| destroy(p7, z) }; let f7 = erase_slot<Node>(e7); deallocate(al7, f7);
unit }, };
let t21_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@next, Option<ptr<Node>>::Some(p6)) };
let e6 = loan_exclusive_read(life) { |z| destroy(p6, z) }; let f6 = erase_slot<Node>(e6); deallocate(al6, f6);
unit }, };
let e3 = loan_exclusive_read(life) { |z| destroy(p3, z) }; let f3 = erase_slot<Node>(e3); deallocate(al3, f3);
unit }, };
let x18 = match l1 { None => { u8(0) }, Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } }, };
match try_allocate_one<Node>() { None => { unit }, Some(g8) => {
let OneBacking { allocation, raw } = g8; let al8 = allocation; let v8 = into_slot<Node>(raw);
let p8 = loan_read(life) { |s| initialize(v8, Node { next: Option<ptr<Node>>::None, prev: Option<ptr<Node>>::None, payload: u8(9) }, s) };
let e8 = loan_exclusive_read(life) { |z| destroy(p8, z) }; let f8 = erase_slot<Node>(e8); deallocate(al8, f8);
unit }, };
let k22_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b23_ = k22_ == u8(99);
let l19 = if (b23_) { Option<ptr<Node>>::Some(p1) } else { Option<ptr<Node>>::Some(p0) };
let k24_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b25_ = k24_ == u8(99);
let l20 = if (b25_) { l1 } else { Option<ptr<Node>>::Some(p0) };
match try_allocate_one<Node>() { None => { unit }, Some(g9) => {
let OneBacking { allocation, raw } = g9; let al9 = allocation; let v9 = into_slot<Node>(raw);
let p9 = loan_read(life) { |s| initialize(v9, Node { next: Option<ptr<Node>>::None, prev: Option<ptr<Node>>::None, payload: u8(10) }, s) };
let l28 = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@next) };
let x29 = match l28 { None => { u8(0) }, Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } }, };
match try_allocate_one<Node>() { None => { unit }, Some(g10) => {
let OneBacking { allocation, raw } = g10; let al10 = allocation; let v10 = into_slot<Node>(raw);
let p10 = loan_read(life) { |s| initialize(v10, Node { next: Option<ptr<Node>>::None, prev: Option<ptr<Node>>::None, payload: u8(11) }, s) };
let k26_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b27_ = k26_ == u8(1);
let q21 = if (b27_) { p0 } else { p1 };
let l22 = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@next) };
match try_allocate_one<Node>() { None => { unit }, Some(g11) => {
let OneBacking { allocation, raw } = g11; let al11 = allocation; let v11 = into_slot<Node>(raw);
let p11 = loan_read(life) { |s| initialize(v11, Node { next: Option<ptr<Node>>::None, prev: Option<ptr<Node>>::None, payload: u8(12) }, s) };
let l24 = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@next) };
let x25 = match l24 { None => { u8(0) }, Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } }, };
let t28_ = loan_read(life) { |s| let w = ref_from_ptr(write, p1, s); replace(w@next, Option<ptr<Node>>::Some(p9)) };
let k29_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b30_ = k29_ == u8(99);
let q23 = if (b30_) { p1 } else { p1 };
let e11 = loan_exclusive_read(life) { |z| destroy(p11, z) }; let f11 = erase_slot<Node>(e11); deallocate(al11, f11);
unit }, };
let t31_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@next, Option<ptr<Node>>::Some(p10)) };
let e10 = loan_exclusive_read(life) { |z| destroy(p10, z) }; let f10 = erase_slot<Node>(e10); deallocate(al10, f10);
unit }, };
let k32_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b33_ = k32_ == u8(99);
if (b33_) { match try_allocate_one<Node>() { None => { unit }, Some(g12) => {
let OneBacking { allocation, raw } = g12; let al12 = allocation; let v12 = into_slot<Node>(raw);
let p12 = loan_read(life) { |s| initialize(v12, Node { next: Option<ptr<Node>>::None, prev: Option<ptr<Node>>::None, payload: u8(13) }, s) };
let t34_ = loan_read(life) { |s| let w = ref_from_ptr(write, p2, s); replace(w@next, Option<ptr<Node>>::Some(p2)) };
let x26 = match l1 { None => { u8(0) }, Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } }, };
let t35_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@next, Option<ptr<Node>>::Some(p12)) };
let e12 = loan_exclusive_read(life) { |z| destroy(p12, z) }; let f12 = erase_slot<Node>(e12); deallocate(al12, f12);
unit }, };
let t36_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@next, Option<ptr<Node>>::Some(p9)) };
unit } else { let t37_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@next, l20) };
let t38_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@prev, l1) };
let t39_ = loan_read(life) { |s| let w = ref_from_ptr(write, p2, s); replace(w@next, Option<ptr<Node>>::Some(p2)) };
unit };
let k40_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b41_ = k40_ == u8(99);
if (b41_) { unit } else { let t42_ = loan_read(life) { |s| let w = ref_from_ptr(write, p9, s); replace(w@prev, Option<ptr<Node>>::Some(p1)) };
let l27 = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@prev) };
unit };
let e9 = loan_exclusive_read(life) { |z| destroy(p9, z) }; let f9 = erase_slot<Node>(e9); deallocate(al9, f9);
unit }, };
match try_allocate_one<Node>() { None => { unit }, Some(g13) => {
let OneBacking { allocation, raw } = g13; let al13 = allocation; let v13 = into_slot<Node>(raw);
let p13 = loan_read(life) { |s| initialize(v13, Node { next: Option<ptr<Node>>::None, prev: Option<ptr<Node>>::None, payload: u8(14) }, s) };
let l46 = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@next) };
let x47 = match l46 { None => { u8(0) }, Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } }, };
let x30 = match l20 { None => { u8(0) }, Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } }, };
let x31 = match l20 { None => { u8(0) }, Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } }, };
match try_allocate_one<Node>() { None => { unit }, Some(g14) => {
let OneBacking { allocation, raw } = g14; let al14 = allocation; let v14 = into_slot<Node>(raw);
let p14 = loan_read(life) { |s| initialize(v14, Node { next: Option<ptr<Node>>::None, prev: Option<ptr<Node>>::None, payload: u8(15) }, s) };
let l38 = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@next) };
let x39 = match l38 { None => { u8(0) }, Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } }, };
match try_allocate_one<Node>() { None => { unit }, Some(g15) => {
let OneBacking { allocation, raw } = g15; let al15 = allocation; let v15 = into_slot<Node>(raw);
let p15 = loan_read(life) { |s| initialize(v15, Node { next: Option<ptr<Node>>::None, prev: Option<ptr<Node>>::None, payload: u8(16) }, s) };
let k43_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b44_ = k43_ == u8(1);
let q32 = if (b44_) { p2 } else { p13 };
let t45_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@next, Option<ptr<Node>>::Some(p2)) };
let x33 = match l19 { None => { u8(0) }, Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } }, };
let e15 = loan_exclusive_read(life) { |z| destroy(p15, z) }; let f15 = erase_slot<Node>(e15); deallocate(al15, f15);
unit }, };
let t46_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@next, l1) };
let k47_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b48_ = k47_ == u8(99);
if (b48_) { let x34 = match l1 { None => { u8(0) }, Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } }, };
let x35 = match l20 { None => { u8(0) }, Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } }, };
let t49_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@next, Option<ptr<Node>>::Some(p1)) };
unit } else { let k50_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b51_ = k50_ == u8(1);
let q36 = if (b51_) { p13 } else { p0 };
unit };
let k52_ = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) };
let b53_ = k52_ == u8(1);
let q37 = if (b53_) { p1 } else { p2 };
let e14 = loan_exclusive_read(life) { |z| destroy(p14, z) }; let f14 = erase_slot<Node>(e14); deallocate(al14, f14);
unit }, };
match try_allocate_one<Node>() { None => { unit }, Some(g16) => {
let OneBacking { allocation, raw } = g16; let al16 = allocation; let v16 = into_slot<Node>(raw);
let p16 = loan_read(life) { |s| initialize(v16, Node { next: Option<ptr<Node>>::None, prev: Option<ptr<Node>>::None, payload: u8(17) }, s) };
let l44 = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@next) };
let x45 = match l44 { None => { u8(0) }, Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } }, };
match try_allocate_one<Node>() { None => { unit }, Some(g17) => {
let OneBacking { allocation, raw } = g17; let al17 = allocation; let v17 = into_slot<Node>(raw);
let p17 = loan_read(life) { |s| initialize(v17, Node { next: Option<ptr<Node>>::None, prev: Option<ptr<Node>>::None, payload: u8(18) }, s) };
let l41 = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@next) };
let x42 = match l41 { None => { u8(0) }, Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } }, };
let t54_ = loan_read(life) { |s| let w = ref_from_ptr(write, p13, s); replace(w@prev, Option<ptr<Node>>::Some(p0)) };
let l40 = loan_read(life) { |s| let r = ref_from_ptr(read, p17, s); read(r@prev) };
let t55_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@next, Option<ptr<Node>>::Some(p17)) };
let e17 = loan_exclusive_read(life) { |z| destroy(p17, z) }; let f17 = erase_slot<Node>(e17); deallocate(al17, f17);
unit }, };
let l43 = loan_read(life) { |s| let r = ref_from_ptr(read, p16, s); read(r@prev) };
let t56_ = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w@next, Option<ptr<Node>>::Some(p16)) };
let e16 = loan_exclusive_read(life) { |z| destroy(p16, z) }; let f16 = erase_slot<Node>(e16); deallocate(al16, f16);
unit }, };
let e13 = loan_exclusive_read(life) { |z| destroy(p13, z) }; let f13 = erase_slot<Node>(e13); deallocate(al13, f13);
unit }, };
let x48 = match l1 { None => { u8(0) }, Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } }, };
let e2 = loan_exclusive_read(life) { |z| destroy(p2, z) }; let f2 = erase_slot<Node>(e2); deallocate(al2, f2);
let e1 = loan_exclusive_read(life) { |z| destroy(p1, z) }; let f1 = erase_slot<Node>(e1); deallocate(al1, f1);
let e0 = loan_exclusive_read(life) { |z| destroy(p0, z) }; let f0 = erase_slot<Node>(e0); deallocate(al0, f0);
finalize_domain(life);
unit }, }}, }}, }
}
