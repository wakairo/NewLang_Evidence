sum Way { Go, Stop, }
fn bad(d: HeapArray<u8>, ready: bool) -> bool {
    let w = if (ready) { Way::Go } else { Way::Stop };
    let o = Option<HeapArray<u8>>::Some(d);
    match w {
        Go => {
            match o {
                None => { },
                Some(h) => { release_heap(h); },
            };
        },
        Stop => { },
    };
    true
}
fn main() -> unit {
    match try_heap_array<u8>(usize(5)) {
        None => { },
        Some(b) => {
            let r = bad(b, false);
        },
    }
}
