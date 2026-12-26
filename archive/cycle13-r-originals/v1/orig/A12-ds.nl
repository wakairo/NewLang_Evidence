fn tally(s: span<read,u8>, hist: ref<write,Array<u32,4>>) -> unit {
    let h = array_span(hist);
    loop (i = usize(0)) {
        if (i < len(s)) {
            let k = usize(read(element(s, i)) % u8(4));
            if (k < len(h)) {
                let c = read(element(h, k));
                if (c < u32(4294967295)) {
                    store(element(h, k), c + u32(1));
                } else {
                };
                continue(i + usize(1));
            } else {
                break unit;
            }
        } else {
            break unit;
        }
    }
}
fn relay_call(s: span<read,u8>, hist: ref<write,Array<u32,4>>) -> unit {
    tally(s, hist)
}
