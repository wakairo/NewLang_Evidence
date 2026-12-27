sum Slot { Free, Used(u32), }
fn main() -> unit {
    match try_heap_array<Slot>(usize(8)) { None => { unit }, Some(t) => {
        loan_write(t) { |w| let e = element(array_span(w), usize(2)); store(e, Slot::Used(u32(5))); match e { Free => { unit }, Used(v) => { store(v, u32(6)); } } };
        let x = loan_read(t) { |r| let e = read(element(array_span(r), usize(2))); match e { Free => { u32(0) }, Used(v) => { v } } };
        assert(x == u32(6));
        release_heap(t); unit } }
}
