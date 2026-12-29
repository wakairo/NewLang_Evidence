struct Pile { data: HeapArray<u8>, used: usize }
fn main() -> unit {
    match try_heap_array<u8>(usize(8)) {
        None => { unit },
        Some(first) => {
            let final = loop (state = Pile { data: first, used: usize(0) }) {
                let Pile { data, used } = state;
                if (used < usize(3)) { continue(Pile { data: data, used: used + usize(1) }); }
                else { break Pile { data: data, used: used }; }
            };
            let Pile { data, used } = final;
            release_heap(data)
        },
    }
}
