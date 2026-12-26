struct Dyn { buf: HeapArray<u8>, used: usize }
fn grow(d: ref<write,Dyn>) -> bool {
    match try_heap_array<u8>(usize(8)) { None => { false }, Some(n) => { let old = replace(d@buf, n); release_heap(old); true }, }
}
fn main() -> unit {
    match try_heap_array<u8>(usize(4)) { None => { unit }, Some(a) => {
        let d = Dyn { buf: a, used: usize(0) }; let ok = loan_write(d) { |r| grow(r) };
        let Dyn { buf, used } = d; release_heap(buf) }, }
}
