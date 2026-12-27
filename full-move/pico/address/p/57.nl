// 57 ptr of a heap element
fn main() -> unit {
    match try_heap_array<u8>(usize(16)) { None => { unit }, Some(b) => {
        let p = loan_read(b) { |r| let s = array_span(r); if (len(s) > usize(0)) { let e = element(s, usize(0)); Option<ptr<u8>>::Some(ptr_from_ref(e)) } else { Option<ptr<u8>>::None } };
        release_heap(b)
    }, }
}
