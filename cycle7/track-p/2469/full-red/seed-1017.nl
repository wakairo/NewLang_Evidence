struct Plain { a: u8, b: u16 }
struct Chain { up: Option<ptr<Chain>>, k: u16 }
struct Node { node: Option<ptr<Node>>, a: bool, size: u8, tag: Option<ptr<Node>>, next: u8, value: Option<ptr<Node>> }
fn put0(n: ref<write, Node>, v: Option<ptr<Node>>) -> unit { store(n@node, v); unit }
fn put1(n: ref<write, Node>, v: bool) -> unit { store(n@a, v); unit }
fn get1(n: ref<read, Node>) -> bool { read(n@a) }
fn put2(n: ref<write, Node>, v: u8) -> unit { store(n@size, v); unit }
fn get2(n: ref<read, Node>) -> u8 { read(n@size) }
fn put3(n: ref<write, Node>, v: Option<ptr<Node>>) -> unit { store(n@tag, v); unit }
fn put4(n: ref<write, Node>, v: u8) -> unit { store(n@next, v); unit }
fn get4(n: ref<read, Node>) -> u8 { read(n@next) }
fn put5(n: ref<write, Node>, v: Option<ptr<Node>>) -> unit { store(n@value, v); unit }
fn f(x: u8) -> unit {
match try_allocate_one<Node>() { None => { unit }, Some(g0) => {
let OneBacking { allocation, raw } = g0; let a0 = allocation; let s0 = into_slot<Node>(raw); let d0 = lifetime_domain(); let p0 = loan_read(d0) { |s| initialize(s0, Node { size: u8(48), next: u8(24), node: Option<ptr<Node>>::None, a: true, value: Option<ptr<Node>>::None, tag: Option<ptr<Node>>::None }, s) };
loan_read(d0) { |s| let t0 = ref_from_ptr(write, p0, s); store(t0@a, true); unit };
loop (t1 = usize(0)) { if (t1 < usize(2)) { loan_read(d0) { |s| let t2 = ref_from_ptr(read, p0, s); let t3 = read(t2@size); assert(t3 == u8(48)); unit; unit };
loan_read(d0) { |s| let t4 = ref_from_ptr(read, p0, s); let t5 = read(t4@node); match t5 { None => { assert(true); unit }, Some(q) => { assert(false); unit }, }; unit };
let t6 = loan_read(d0) { |s| let t7 = ref_from_ptr(read, p0, s); read(t7@value) }; loan_read(d0) { |s| let t8 = ref_from_ptr(write, p0, s); store(t8@node, t6); unit };
let t9 = loan_read(d0) { |s| let t10 = ref_from_ptr(read, p0, s); read(t10@node) }; loan_read(d0) { |s| let t11 = ref_from_ptr(write, p0, s); store(t11@value, t9); unit };
continue(t1 + usize(1)); } else { break unit; } };
match try_allocate_one<Node>() { None => { let t12 = loan_exclusive_read(d0) { |z| destroy(p0, z) }; let t13 = erase_slot<Node>(t12); deallocate(a0, t13);
finalize_domain(d0);
unit }, Some(g1) => {
let OneBacking { allocation, raw } = g1; let a1 = allocation; let s1 = into_slot<Node>(raw); let d1 = lifetime_domain(); let p1 = loan_read(d1) { |s| initialize(s1, Node { node: Option<ptr<Node>>::None, value: Option<ptr<Node>>::None, a: true, size: u8(131), tag: Option<ptr<Node>>::None, next: u8(175) }, s) };
loan_read(d1) { |s| let t14 = ref_from_ptr(read, p1, s); let t15 = read(t14@node); match t15 { None => { assert(true); unit }, Some(q) => { assert(false); unit }, }; unit };
loan_read(d0) { |s| let t16 = ref_from_ptr(write, p0, s); replace(t16@value, Option<ptr<Node>>::Some(p1)); unit };
loan_read(d1) { |s| let t17 = ref_from_ptr(write, p1, s); store(t17@node, Option<ptr<Node>>::Some(p0)); unit };
let t18 = loan_read(d0) { |s| let t19 = ref_from_ptr(read, p0, s); read(t19@value) }; match t18 { None => { assert(false); unit }, Some(t20) => { loan_read(d1) { |s| let t21 = ref_from_ptr(write, t20, s); store(t21@value, Option<ptr<Node>>::Some(p1)); unit }; unit }, };
let t22 = loan_read(d1) { |s| let t23 = ref_from_ptr(read, p1, s); read(t23@node) }; match t22 { None => { assert(false); unit }, Some(t24) => { loan_read(d0) { |s| let t25 = ref_from_ptr(write, t24, s); put2(t25, u8(196)); unit }; unit }, };
match try_allocate_one<Node>() { None => { let t26 = loan_exclusive_read(d1) { |z| destroy(p1, z) }; let t27 = erase_slot<Node>(t26); deallocate(a1, t27);
finalize_domain(d1);
let t28 = loan_exclusive_read(d0) { |z| destroy(p0, z) }; let t29 = erase_slot<Node>(t28); deallocate(a0, t29);
finalize_domain(d0);
unit }, Some(g2) => {
let OneBacking { allocation, raw } = g2; let a2 = allocation; let s2 = into_slot<Node>(raw); let p2 = loan_read(d1) { |s| initialize(s2, Node { size: u8(24), value: Option<ptr<Node>>::None, tag: Option<ptr<Node>>::Some(p0), a: false, node: Option<ptr<Node>>::None, next: u8(127) }, s) };
loan_read(d0) { |s| let t30 = ref_from_ptr(read, p0, s); let t31 = read(t30@tag); match t31 { None => { assert(true); unit }, Some(q) => { assert(false); unit }, }; unit };
let t32 = loan_read(d0) { |s| let t33 = ref_from_ptr(read, p0, s); read(t33@value) }; match t32 { None => { assert(false); unit }, Some(t34) => { let t35 = loan_read(d1) { |s| let t36 = ref_from_ptr(read, t34, s); read(t36@value) }; match t35 { None => { assert(false); unit }, Some(t37) => { loan_read(d1) { |s| let t38 = ref_from_ptr(read, t37, s); let t39 = read(t38@next); assert(t39 == u8(175)); unit; unit }; unit }, }; unit }, };
let t40 = loan_read(d1) { |s| let t41 = ref_from_ptr(read, p1, s); read(t41@node) }; match t40 { None => { assert(false); unit }, Some(t42) => { let t43 = loan_read(d0) { |s| let t44 = ref_from_ptr(read, t42, s); read(t44@value) }; match t43 { None => { assert(false); unit }, Some(t45) => { let t46 = loan_read(d1) { |s| let t47 = ref_from_ptr(read, t45, s); read(t47@node) }; match t46 { None => { assert(false); unit }, Some(t48) => { loan_read(d0) { |s| let t49 = ref_from_ptr(read, t48, s); let t50 = read(t49@tag); match t50 { None => { assert(true); unit }, Some(q) => { assert(false); unit }, }; unit }; unit }, }; unit }, }; unit }, };
loop (t51 = usize(0)) { if (t51 < usize(2)) { let t52 = loan_read(d1) { |s| let t53 = ref_from_ptr(read, p2, s); read(t53@tag) }; match t52 { None => { assert(false); unit }, Some(t54) => { let t55 = loan_read(d0) { |s| let t56 = ref_from_ptr(read, t54, s); read(t56@value) }; match t55 { None => { assert(false); unit }, Some(t57) => { loan_read(d1) { |s| let t58 = ref_from_ptr(write, t57, s); put0(t58, Option<ptr<Node>>::Some(p0)); unit }; unit }, }; unit }, };
let t59 = loan_read(d1) { |s| let t60 = ref_from_ptr(read, p1, s); read(t60@node) }; match t59 { None => { assert(false); unit }, Some(t61) => { let t62 = loan_read(d0) { |s| let t63 = ref_from_ptr(read, t61, s); read(t63@value) }; match t62 { None => { assert(false); unit }, Some(t64) => { let t65 = loan_read(d1) { |s| let t66 = ref_from_ptr(read, t64, s); read(t66@node) }; match t65 { None => { assert(false); unit }, Some(t67) => { loan_read(d0) { |s| let t68 = ref_from_ptr(write, t67, s); store(t68@tag, Option<ptr<Node>>::Some(p2)); unit }; unit }, }; unit }, }; unit }, };
loan_read(d1) { |s| let t69 = ref_from_ptr(write, p2, s); store(t69@value, Option<ptr<Node>>::Some(p2)); unit };
continue(t51 + usize(1)); } else { break unit; } };
loan_read(d1) { |s| let t70 = ref_from_ptr(write, p1, s); store(t70@value, Option<ptr<Node>>::Some(p2)); unit };
let t71 = loan_exclusive_read(d0) { |z| destroy(p0, z) }; let t72 = erase_slot<Node>(t71); deallocate(a0, t72);
let t73 = loan_exclusive_read(d1) { |z| destroy(p2, z) }; let t74 = erase_slot<Node>(t73); deallocate(a2, t74);
let t75 = loan_exclusive_read(d1) { |z| destroy(p1, z) }; let t76 = erase_slot<Node>(t75); deallocate(a1, t76);
finalize_domain(d1);
finalize_domain(d0);
unit }, };
unit }, };
unit }, };
unit }
fn main() -> unit { f(u8(0)); f(u8(1)); unit }
