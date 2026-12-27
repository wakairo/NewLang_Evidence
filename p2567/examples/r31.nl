struct P { x: u8, y: u8 }
fn add(t: u32, x: u8) -> u32 { if (t < u32(1000000)) { t + u32(x) } else { t } }
fn g1(w: ref<write,P>, k: u8) -> Option<u8> {
if (k > u8(3)) {
return Option<u8>::Some(u8(1)); } else { unit };
store(w@x, u8(6));
Option<u8>::None }
fn h(r: ref<write,P>, w: ref<write,P>, a: u8, c: bool) -> u32 {
store(r@x, u8(7));
let y9 = read(r@x); let z9 = y9 - u8(1);
store(r@y, u8(5));
let k99981 = match g1(r, u8(7)) { Some(t) => { t }, None => { u8(6) }, };
let y12 = read(r@y); let z12 = y12 - u8(3);
let k849733 = read(r@y);
let q14 = if (k849733 >= u8(5)) {
let k771286 = read(r@x);
let q16 = if (k771286 >= u8(2)) {
let y17 = read(r@x); let z17 = y17 - u8(2);
let z18 = k771286 - u8(1);
let t19 = add(u32(0), z17);
let t20 = add(t19, z18);
t20 } else {
let y21 = read(r@x); let z21 = y21 - u8(5);
let t22 = add(u32(0), z21);
t22 }; let z16 = if (q16 < u32(200)) { u8(q16) } else { u8(200) };
let y23 = read(r@y); let z23 = y23 - u8(5);
let t24 = add(u32(0), z16);
let t25 = add(t24, z23);
t25 } else {
u32(0) }; let z14 = if (q14 < u32(200)) { u8(q14) } else { u8(200) };
let t26 = add(u32(0), z9);
let t27 = add(t26, z12);
let t28 = add(t27, z14);
t28 }