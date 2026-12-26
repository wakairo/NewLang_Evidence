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
    if (code == i32(0)) { Filled::Ok(d) } else { Filled::Bad(Failed { data: d, code: code }) }
}
export(c) fn go(n: usize, k: u8) -> i64 {
    match try_heap_array<u8>(n) {
        None => { i64(-1) },
        Some(d) => {
            match load(d, k) {
                Ok(b) => { i64(finish(b)) },
                Bad(f) => {
                    let Failed { data, code } = f;
                    release_heap(data);
                    i64(code)
                },
            }
        },
    }
}
