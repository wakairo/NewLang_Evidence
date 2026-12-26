fn rotate_left_one(s: span<write,u32>) -> unit {
    let n = len(s);
    if (usize(0) < n) {
        let first = read(element(s, usize(0)));
        let last = loop (prev = usize(0), i = usize(1)) {
            if (i < n && prev < n) {
                let v = read(element(s, i));
                store(element(s, prev), v);
                continue(i, i + usize(1));
            } else {
                break prev;
            }
        };
        if (last < n) {
            store(element(s, last), first);
        } else {
        };
        unit
    } else {
        unit
    }
}
fn relay_call(s: span<write,u32>) -> unit {
    rotate_left_one(s)
}
