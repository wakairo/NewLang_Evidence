struct Pile { data: HeapArray<u8>, used: usize }
fn step(c: Pile) -> Pile {
    let Pile { data, used } = c;
    if (used < usize(100)) { Pile { data: data, used: used + usize(1) } } else { Pile { data: data, used: used } }
}
fn main() -> unit {
    match try_heap_array<u8>(usize(8)) {
        None => { unit },
        Some(first) => {
            let final = loop (state = Pile { data: first, used: usize(0) }) {
                let u = state@used;
                if (u < usize(3)) { continue(step(state)); }
                else { break state; }
            };
            let Pile { data, used } = final;
            release_heap(data)
        },
    }
}
