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
    release_heap(g@data);
    lost
}
