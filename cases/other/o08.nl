struct Stats { data: HeapArray<u8>, used: usize, low: u8, high: u8 }
fn widen(low: ref<write,u8>, high: ref<write,u8>, x: u8) -> unit {
    if (x < read(low)) { store(low, x) } else { unit };
    if (x > read(high)) { store(high, x) } else { unit }
}
fn record(s: ref<write,Stats>, x: u8) -> bool {
    if (read(s@used) < len(array_span(s@data))) {
        widen(s@low, s@high, x);
        store(element(array_span(s@data), read(s@used)), x);
        store(s@used, read(s@used) + usize(1));
        true
    } else { false }
}
fn run() -> u8 {
    match try_heap_array<u8>(usize(3)) {
        None => { u8(0) },
        Some(b) => {
            let s = Stats { data: b, used: usize(0), low: u8(255), high: u8(0) };
            loan_write(s) { |w|
                let a = record(w, u8(40));
                let c = record(w, u8(9));
                let d = record(w, u8(90));
                let e = record(w, u8(200));
                unit
            };
            let Stats { data, used, low, high } = s;
            release_heap(data);
            if (used == usize(3)) { if (high > low) { high - low } else { u8(1) } } else { u8(2) }
        },
    }
}
fn main() -> unit {
    let a = run();
    assert(a == u8(81));
}
