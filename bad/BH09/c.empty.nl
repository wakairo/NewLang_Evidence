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
fn main() -> unit { unit }
