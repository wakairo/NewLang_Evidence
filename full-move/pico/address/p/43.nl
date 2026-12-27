// 43 heap: a place outlives its input, used in the next one
fn first(s: span<read,u8>) -> u8 { if (len(s) > usize(0)) { read(element(s, usize(0))) } else { u8(0) } }
fn find(s: span<read,u8>, x: u8) -> usize {
    loop (i = usize(0)) { if (i < len(s)) { if (read(element(s, i)) == x) { return i; } else { continue(i + usize(1)); } } else { return i; } }
}
fn at_or(s: span<read,u8>, at: usize) -> u8 { if (at < len(s)) { read(element(s, at)) } else { u8(0) } }
fn main() -> unit {
    match try_heap_array<u8>(usize(16)) { None => { unit }, Some(b) => {
        let at = loan_read(b) { |r| find(array_span(r), u8(0)) };
        release_heap(b);
        match try_heap_array<u8>(usize(4)) { None => { unit }, Some(c) => {
            let x = loan_read(c) { |r| at_or(array_span(r), at) };
            release_heap(c)
        }, }
    }, }
}
