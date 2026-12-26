struct Log { data: HeapArray<u8>, used: usize, dropped: u32 }

fn log_byte(g: ref<write,Log>, x: u8) -> unit {
    let data = array_span(g@data);
    let at = read(g@used);
    if (at < len(data)) {
        store(element(data, at), x);
        store(g@used, at + usize(1));
    } else {
        let lost = read(g@dropped);
        if (lost < u32(4294967295)) {
            store(g@dropped, lost + u32(1));
        } else {
        };
    };
    unit
}

fn end_log(g: Log) -> u32 {
    let lost = g@dropped;
    let Log { data, used, dropped } = g;
    release_heap(data);
    lost
}
fn main() -> unit {
    match try_heap_array<u8>(usize(1)) {
        None => { unit },
        Some(b) => {
            let g = Log { data: b, used: usize(0), dropped: u32(0) };
            loan_write(g) { |w| log_byte(w, u8(1)) };
            loan_write(g) { |w| log_byte(w, u8(2)) };
            let lost = end_log(g);
            assert(lost == u32(1));
            unit
        },
    }
}
