struct P { x: u8, y: u8 }
fn add(t: u32, x: u8) -> u32 { if (t < u32(1000000)) { t + u32(x) } else { t } }
fn g1(w: ref<write,P>, k: u8) -> u8 {
if (k < u8(4)) {
store(w@x, u8(6));
return k; } else {
store(w@x, u8(7));
return k; } }
fn h(r: ref<write,P>, w: ref<write,P>, a: u8, c: bool) -> u32 {
let k535077 = g1(r, u8(6));
let z10 = k535077 - u8(2);
let k790042 = read(r@x);
let q12 = if (k790042 >= u8(2)) {
let y13 = read(r@x); let z13 = y13 - u8(2);
let t14 = add(u32(0), z13);
t14 } else {
let y15 = read(r@x); let z15 = y15 - u8(3);
let t16 = add(u32(0), z15);
t16 }; let z12 = if (q12 < u32(200)) { u8(q12) } else { u8(200) };
let t17 = add(u32(0), z10);
let t18 = add(t17, z12);
t18 }