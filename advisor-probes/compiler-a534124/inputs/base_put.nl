extern(c) type Log;
unchecked extern(c) fn c_read(fd: i32, to: span<write,u8>) -> i64;
unchecked extern(c) fn c_write(fd: i32, from: span<read,u8>) -> i64;
unchecked extern(c) fn log_put(l: ref<write,Log>, t: span<read,u8>) -> i32;
unchecked extern(c) fn pick(n: usize) -> usize;
unchecked extern(c) fn mix(a: span<write,u8>, b: span<read,u8>) -> unit;
struct Buf { data: HeapArray<u8>, used: usize }
sum Got { Ok(Buf), Full(Buf), Gone, }
struct Hdr { at: usize, n: usize, tag: Pair }
struct Pair { x: u8, y: u8 }
fn zero() -> Hdr { Hdr { at: usize(0), n: usize(0), tag: Pair { x: u8(0), y: u8(0) } } }
fn sum2(s: span<read,u8>, at: usize, n: usize) -> i64 { if (at <= len(s)) { if (n <= { len(s) - at }) { log_len(subspan(s, at, n)) } else { i64(-1) } } else { i64(-1) } }
fn log_len(s: span<read,u8>) -> i64 { if (usize(0) < len(s)) { i64(read(element(s, usize(0)))) } else { i64(0) } }
struct Cur { pos: usize, left: usize }
fn grab1(q: ref<write,Cur>, s: span<read,u8>) -> Option<u8> {
    let p = read(q@pos); let n = read(q@left);
    if (p < len(s) && usize(0) < n) { store(q@pos, p + usize(1)); store(q@left, n - usize(1)); Option<u8>::Some(read(element(s, p))) } else { store(q@left, usize(0)); Option<u8>::None }
}
fn hop(q: ref<write,Cur>, s: span<read,u8>, m: usize) -> bool {
    let p = read(q@pos);
    if (p <= len(s)) { if (m <= { len(s) - p }) { store(q@pos, p + m); return true; } else { store(q@pos, len(s)); unit } } else { return false; };
    false
}
export(c) fn go(nonnull l: ref<write,Log>, nonnull s: span<read,u8>, nonnull o: span<write,u8>, fd: i32) -> i64 {
    let c = Cur { pos: usize(0), left: usize(3) };
    let a = loan_write(c) { |q| grab1(q, s) };
    let x = match a { None => { u8(0) }, Some(v) => { v }, };
    let g = loan_write(c) { |q| hop(q, s, usize(x)) };
    let Cur { pos, left } = c;
    if (g) { if (pos < len(s)) { let y = read(element(s, pos)); if (left < len(o)) { store(element(o, left), y); i64(1) } else { i64(2) } } else { i64(3) } } else { i64(4) }
}
