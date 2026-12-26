struct Dyn { buf: HeapArray<u8>, used: usize }
fn step(d: Dyn) -> Dyn { let Dyn { buf, used } = d; Dyn { buf: buf, used: used } }
fn main() -> unit {
    match try_heap_array<u8>(usize(4)) { None => { unit }, Some(a) => {
        let d = loop (i = usize(0), d = Dyn { buf: a, used: usize(0) }) { if (i < usize(3)) { continue(i + usize(1), step(d)); } else { break d; } };
        let Dyn { buf, used } = d; release_heap(buf) }, }
}
