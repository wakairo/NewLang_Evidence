struct Pile { data: HeapArray<u8>, used: usize }
fn main() -> unit {
    match try_heap_array<u8>(usize(8)) {
        None => { unit },
        Some(first) => {
            let final = loop (state = Pile { data: first, used: usize(0) }, i = usize(0)) {
                if (i < usize(3)) { continue(state, i + usize(1)); }
                else { break state; }
            };
            let Pile { data, used } = final;
            release_heap(data)
        },
    }
}
