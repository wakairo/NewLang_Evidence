unchecked extern(c) fn x_fill(s: span<write,u8>, k: u8) -> i32;
unchecked extern(c) fn x_sum(s: span<read,u8>) -> u32;
fn finish(d: HeapArray<u8>) -> u32 {
    let t = loan_read(d) { |r| x_sum(array_span(r)) };
    release_heap(d);
    t
}
struct Failed { data: HeapArray<u8>, code: i32 }
sum Filled { Ok(HeapArray<u8>), Bad(Failed), }
fn load(d: HeapArray<u8>, k: u8) -> Filled {
    let code = loan_write(d) { |w| x_fill(array_span(w), k) };
    if (code != i32(0)) { return Filled::Bad(Failed { code: code, data: d }); } else { };
    return Filled::Ok(d);
}
export(c) fn go(n: usize, k: u8) -> i64 {
    let d = match try_heap_array<u8>(n) {
        None => { return i64(-1); },
        Some(x) => { x },
    };
    let r = load(d, k);
    let b = match r {
        Ok(x) => { x },
        Bad(f) => {
            let Failed { data: back, code: why } = f;
            release_heap(back);
            return i64(why);
        },
    };
    let t = finish(b);
    i64(t)
}
