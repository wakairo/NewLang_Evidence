struct Pile { data: HeapArray<u8>, used: usize }
fn main() -> unit {
    match try_heap_array<u8>(usize(8)) {
        None => { unit },
        Some(first) => {
            let p = Pile { data: first, used: usize(0) };
            let n = loop (i = usize(0)) {
                if (i < usize(3)) { loan_write(p) { |w| store(w@used, i) }; continue(i + usize(1)); }
                else { break i; }
            };
            let Pile { data, used } = p;
            release_heap(data)
        },
    }
}
