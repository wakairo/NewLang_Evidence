sum Any { Words(HeapArray<u16>), Nothing, }
fn bad(d: HeapArray<u8>, ready: bool) -> bool {
    let a = Any::Words(d);
    match a {
        Nothing => { false },
        Words(w) => {
            release_heap(w);
            true
        },
    }
}
fn main() -> unit { unit }
