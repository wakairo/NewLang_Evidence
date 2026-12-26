unchecked extern(c) fn x_fill(s: span<write,u8>, k: u8) -> i32;
unchecked extern(c) fn x_sum(s: span<read,u8>) -> u32;
fn finish(d: HeapArray<u8>) -> u32 {
    let t = loan_read(d) { |r| x_sum(array_span(r)) };
    release_heap(d);
    t
}
struct Buf { data: HeapArray<u8>, code: i32 }
fn stage(o: Option<Buf>, k: u8) -> Option<Buf> {
    match o {
        None => { Option<Buf>::None },
        Some(b) => {
            let code = loan_write(b@data) { |w| x_fill(array_span(w), k) };
            let Buf { data, code: old } = b;
            Option<Buf>::Some(Buf { data: data, code: code })
        },
    }
}
export(c) fn go(n: usize, k: u8) -> u32 {
    let o = match try_heap_array<u8>(n) {
        None => { Option<Buf>::None },
        Some(d) => { Option<Buf>::Some(Buf { data: d, code: i32(1) }) },
    };
    match stage(o, k) {
        None => { u32(7777) },
        Some(b) => {
            let Buf { data, code } = b;
            finish(data)
        },
    }
}
