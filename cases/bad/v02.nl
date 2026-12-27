struct Ratio { data: HeapArray<u8>, div: u32 }
fn reset(d: ref<write,u32>) -> unit { store(d, u32(0)) }
fn divide(t: ref<write,Ratio>) -> u32 {
    if (read(t@div) != u32(0)) {
        reset(t@div);
        u32(100) / read(t@div)
    } else { u32(0) }
}
fn main() -> unit {
    match try_heap_array<u8>(usize(1)) {
        None => { unit },
        Some(b) => {
            let t = Ratio { data: b, div: u32(5) };
            let q = loan_write(t) { |w| divide(w) };
            let Ratio { data, div } = t;
            release_heap(data)
        },
    }
}
