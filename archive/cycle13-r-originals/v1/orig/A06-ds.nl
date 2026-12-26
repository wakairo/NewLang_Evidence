struct Stats { count: u32, peak: u32 }

fn record(st: ref<write,Stats>, v: u32) -> unit {
    let c = read(st@count);
    if (c < u32(4294967295)) {
        store(st@count, c + u32(1));
    } else {
    };
    let p = read(st@peak);
    if (p < v) {
        store(st@peak, v);
    } else {
    };
    unit
}
fn relay_call(st: ref<write,Stats>, v: u32) -> unit {
    record(st, v)
}
