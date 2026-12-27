// 41 heap: release while lent
fn first(s: span<read,u8>) -> u8 { if (len(s) > usize(0)) { read(element(s, usize(0))) } else { u8(0) } }
fn main() -> unit {
    match try_heap_array<u8>(usize(16)) { None => { unit }, Some(b) => {
        let c = loan_read(b) { |r| let s = array_span(r); release_heap(b); first(s) };
        unit
    }, }
}
