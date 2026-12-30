fn main() -> unit {
    match try_heap_array<u8>(usize(4)) { None => { unit }, Some(a) => {
        match try_heap_array<u8>(usize(8)) { None => { release_heap(a) }, Some(b) => {
            let k = if (false) { release_heap(b); a } else { release_heap(a); b };
            let x = loan_read(k) { |r| let s = array_span(r); read(element(s, usize(6))) };
            release_heap(k)
        }, } }, }
}
