struct P { x: u8, y: u8 }
fn add(t: u32, x: u8) -> u32 { if (t < u32(1000000)) { t + u32(x) } else { t } }
fn g0(w: ref<write,P>, k: u8) -> Option<u8> {
if (k >= u8(3)) {
store(w@x, k);
return Option<u8>::Some(k); } else {
return Option<u8>::Some(u8(5)); } }
fn h(r: ref<write,P>, w: ref<write,P>, a: u8, c: bool) -> u32 {
let k996613 = match g0(w, u8(6)) { Some(t) => { t }, None => { u8(6) }, };
let z6 = k996613 - u8(2);
store(r@x, u8(7));
let k456205 = match g0(r, u8(6)) { Some(t) => { t }, None => { u8(6) }, };
let z9 = k456205 - u8(3);
let k927394 = read(r@x);
let q11 = if (k927394 > u8(1)) {
let y12 = read(r@x); let z12 = y12 - u8(1);
let t13 = add(u32(0), z12);
t13 } else {
let k482267 = read(w@x);
let q15 = if (k482267 >= u8(2)) {
let y17 = read(r@x); let z17 = y17 - u8(2);
let t18 = add(u32(0), z17);
t18 } else {
u32(0) }; let z15 = if (q15 < u32(200)) { u8(q15) } else { u8(200) };
let t19 = add(u32(0), z15);
t19 }; let z11 = if (q11 < u32(200)) { u8(q11) } else { u8(200) };
store(w@x, u8(5));
let y22 = read(w@x); let z22 = y22 - u8(1);
let t23 = add(u32(0), z6);
let t24 = add(t23, z9);
let t25 = add(t24, z11);
let t26 = add(t25, z22);
t26 }