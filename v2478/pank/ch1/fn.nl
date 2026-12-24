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

fn main() -> unit {
    match try_allocate_one<Node>() {
        None => { unit },
        Some(grant_a) => {
            let life = lifetime_domain();
            let OneBacking { allocation, raw } = grant_a;
            let allocation_a = allocation;
            let empty_a = into_slot<Node>(raw);
            let a = loan_read(life) { |s|
                initialize(empty_a, Node { next: Option<ptr<Node>>::None, prev: Option<ptr<Node>>::None, payload: u8(1) }, s)
            };
            match try_allocate_one<Node>() {
                None => {
                    let vacant_a = loan_exclusive_read(life) { |ending| destroy(a, ending) };
                    let full_a = erase_slot<Node>(vacant_a);
                    deallocate(allocation_a, full_a);
                    finalize_domain(life);
                    unit
                },
                Some(grant_b) => {
                    let OneBacking { allocation, raw } = grant_b;
                    let allocation_b = allocation;
                    let empty_b = into_slot<Node>(raw);
                    let b = loan_read(life) { |s|
                        initialize(empty_b, Node { next: Option<ptr<Node>>::None, prev: Option<ptr<Node>>::None, payload: u8(2) }, s)
                    };
                    match try_allocate_one<Node>() {
                        None => {
                            let vacant_b = loan_exclusive_read(life) { |ending| destroy(b, ending) };
                            let full_b = erase_slot<Node>(vacant_b);
                            deallocate(allocation_b, full_b);
                            let vacant_a = loan_exclusive_read(life) { |ending| destroy(a, ending) };
                            let full_a = erase_slot<Node>(vacant_a);
                            deallocate(allocation_a, full_a);
                            finalize_domain(life);
                            unit
                        },
                        Some(grant_c) => {
                            let OneBacking { allocation, raw } = grant_c;
                            let allocation_c = allocation;
                            let empty_c = into_slot<Node>(raw);
                            let c = loan_read(life) { |s|
                                initialize(empty_c, Node { next: Option<ptr<Node>>::None, prev: Option<ptr<Node>>::None, payload: u8(3) }, s)
                            };
                            loan_read(life) { |s| insque(a, Option<ptr<Node>>::None, s) };
                            loan_read(life) { |s| insque(c, Option<ptr<Node>>::Some(a), s) };
                            loan_read(life) { |s| insque(b, Option<ptr<Node>>::Some(a), s) };
                            let ab = loan_read(life) { |s| next_payload(a, s) };
                            assert(ab == u8(2));
                            let bc = loan_read(life) { |s| next_payload(b, s) };
                            assert(bc == u8(3));
                            let cb = loan_read(life) { |s| prev_payload(c, s) };
                            assert(cb == u8(2));
                            let ba = loan_read(life) { |s| prev_payload(b, s) };
                            assert(ba == u8(1));
                            loan_read(life) { |s| requeue(b, Option<ptr<Node>>::Some(c), u8(5), s) };
                            let ac1 = loan_read(life) { |s| next_payload(a, s) };
                            assert(ac1 == u8(3));
                            let cb1 = loan_read(life) { |s| next_payload(c, s) };
                            assert(cb1 == u8(5));
                            let bc1 = loan_read(life) { |s| prev_payload(b, s) };
                            assert(bc1 == u8(3));
                            let ca1 = loan_read(life) { |s| prev_payload(c, s) };
                            assert(ca1 == u8(1));
                            let bn1 = loan_read(life) { |s| next_payload(b, s) };
                            assert(bn1 == u8(0));
                            let seen = loan_read(life) { |s| evict(b, s) };
                            assert(seen == u8(5));
                            let vacant_b = loan_exclusive_read(life) { |ending| destroy(b, ending) };
                            let full_b = erase_slot<Node>(vacant_b);
                            deallocate(allocation_b, full_b);
                            let ac = loan_read(life) { |s| next_payload(a, s) };
                            assert(ac == u8(3));
                            let ca = loan_read(life) { |s| prev_payload(c, s) };
                            assert(ca == u8(1));
                            let cn = loan_read(life) { |s| next_payload(c, s) };
                            assert(cn == u8(0));
                            let vacant_c = loan_exclusive_read(life) { |ending| destroy(c, ending) };
                            let full_c = erase_slot<Node>(vacant_c);
                            deallocate(allocation_c, full_c);
                            let vacant_a = loan_exclusive_read(life) { |ending| destroy(a, ending) };
                            let full_a = erase_slot<Node>(vacant_a);
                            deallocate(allocation_a, full_a);
                            finalize_domain(life);
                            unit
                        },
                    }
                },
            }
        },
    }
}
