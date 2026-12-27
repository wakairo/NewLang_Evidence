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
fn open(h: ref<write,Hdr>, i: usize, c: u8) -> unit { store(h@at, i); store(h@n, usize(0)); store(h@tag, Pair { x: c, y: u8(1) }) }
fn more(h: ref<write,Hdr>) -> bool { let n = read(h@n); if (n < usize(9)) { store(h@n, n + usize(1)); true } else { false } }
fn parse(s: span<read,u8>, t: span<write,Hdr>, k: ref<write,usize>) -> bool {
    loop (i = usize(0)) {
        if (i < len(s)) {
            let c = read(element(s, i));
            let u = read(k);
            if (c == u8(1)) {
                if (u < len(t)) { open(element(t, u), i, c); store(k, u + usize(1)); unit } else { return false; }
            } else {
                if (usize(0) < u) { let j = u - usize(1); if (j < len(t)) { let ok = more(element(t, j)); unit } else { return false; } } else { unit }
            };
            continue(i + usize(1));
        } else { return true; }
    }
}
export(c) fn go(nonnull l: ref<write,Log>, nonnull s: span<read,u8>, nonnull o: span<write,u8>, fd: i32) -> i64 {
    match try_heap_array<Hdr>(usize(2)) { None => { i64(0) }, Some(h) => {
        let k = usize(0);
        loan_write(h) { |w| let t = array_span(w); if (usize(1) < len(t)) { store(element(t, usize(0)), zero()); store(element(t, usize(1)), zero()) } else { unit } };
        let ok = loan_write(h) { |w| loan_write(k) { |q| parse(s, array_span(w), q) } };
        let v = loan_read(h) { |r| let t = array_span(r); let u = k; if (u < len(t)) { let e = element(t, u); let a = read(e@at); let n = read(e@n); sum2(s, a, n) } else { i64(3) } };
        release_heap(h); v }, }
}
