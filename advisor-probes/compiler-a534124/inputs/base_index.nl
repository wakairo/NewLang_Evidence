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
fn step(e: ref<write,Hdr>, m: usize) -> usize { let n = read(e@n); if (n < m) { store(e@n, n + usize(1)); n } else { store(e@n, usize(0)); usize(0) } }
fn exch(a: ref<write,Hdr>, b: ref<write,Hdr>) -> unit { let x = read(a); store(a, read(b)); store(b, x) }
export(c) fn go(nonnull l: ref<write,Log>, nonnull s: span<read,u8>, nonnull o: span<write,u8>, fd: i32) -> i64 {
    let a = Array<Hdr,3>{zero(), zero(), zero()};
    let i = if (len(s) < usize(3)) { len(s) } else { usize(2) };
    loan_write(a) { |w| let t = array_span(w); if (i < len(t)) { let e = element(t, i); store(e@at, i); let q = step(e, usize(3)); exch(element(t, i), element(t, usize(0))); unit } else { unit } };
    let j = loan_read(a) { |r| let t = array_span(r); if (usize(0) < len(t)) { { let z = element(t, usize(0)); read(z@at) } } else { usize(0) } };
    if (j < len(s)) { let c = read(element(s, j)); if (j < len(o)) { store(element(o, j), c); i64(1) } else { i64(2) } } else { i64(0) }
}
