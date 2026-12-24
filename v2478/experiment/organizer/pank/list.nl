struct Node { next: Option<ptr<Node>>, prev: Option<ptr<Node>>, payload: u8 }

fn insque(e: ptr<Node>, pred: Option<ptr<Node>>, s: ref<read,LifetimeDomain>) -> unit {
    match pred {
        None => {
            let w = ref_from_ptr(write, e, s);
            let o1 = replace(w@prev, Option<ptr<Node>>::None);
            let o2 = replace(w@next, Option<ptr<Node>>::None);
            unit
        },
        Some(p) => {
            let wp = ref_from_ptr(write, p, s);
            let we = ref_from_ptr(write, e, s);
            let o1 = replace(we@next, read(wp@next));
            let o2 = replace(we@prev, Option<ptr<Node>>::Some(p));
            let o3 = replace(wp@next, Option<ptr<Node>>::Some(e));
            match read(we@next) {
                None => { unit },
                Some(n) => {
                    let wn = ref_from_ptr(write, n, s);
                    let o4 = replace(wn@prev, Option<ptr<Node>>::Some(e));
                    unit
                },
            }
        },
    }
}

fn remque(e: ptr<Node>, s: ref<read,LifetimeDomain>) -> unit {
    let r = ref_from_ptr(read, e, s);
    let next = read(r@next);
    let prev = read(r@prev);
    match next {
        None => { unit },
        Some(n) => {
            let wn = ref_from_ptr(write, n, s);
            let o1 = replace(wn@prev, prev);
            unit
        },
    };
    match prev {
        None => { unit },
        Some(p) => {
            let wp = ref_from_ptr(write, p, s);
            let o2 = replace(wp@next, next);
            unit
        },
    }
}

fn evict(e: ptr<Node>, s: ref<read,LifetimeDomain>) -> u8 {
    remque(e, s);
    let r = ref_from_ptr(read, e, s);
    read(r@payload)
}

fn requeue(e: ptr<Node>, pred: Option<ptr<Node>>, payload: u8, s: ref<read,LifetimeDomain>) -> unit {
    remque(e, s);
    let w = ref_from_ptr(write, e, s);
    store(w@payload, payload);
    insque(e, pred, s)
}

fn next_payload(e: ptr<Node>, s: ref<read,LifetimeDomain>) -> u8 {
    let r = ref_from_ptr(read, e, s);
    match read(r@next) {
        None => { u8(0) },
        Some(n) => { let q = ref_from_ptr(read, n, s); read(q@payload) },
    }
}

fn prev_payload(e: ptr<Node>, s: ref<read,LifetimeDomain>) -> u8 {
    let r = ref_from_ptr(read, e, s);
    match read(r@prev) {
        None => { u8(0) },
        Some(p) => { let q = ref_from_ptr(read, p, s); read(q@payload) },
    }
}
