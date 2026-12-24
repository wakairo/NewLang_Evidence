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

fn maybe(on: bool, e: ptr<Node>, p: ptr<Node>, s: ref<read,LifetimeDomain>) -> unit { if (on) { insque(e, Option<ptr<Node>>::Some(p), s); return unit; } else { unit }; unit }
fn pickc() -> bool { match try_allocate_one<u8>() { None => { false }, Some(c0) => { let OneBacking { allocation, raw } = c0; deallocate(allocation, raw); true }, } }
fn later(on: bool) -> unit { if (on) { return unit; } else { unit }; let d0 = lifetime_domain(); finalize_domain(d0); let d1 = lifetime_domain(); finalize_domain(d1); let d2 = lifetime_domain(); finalize_domain(d2); let d3 = lifetime_domain(); finalize_domain(d3); let d4 = lifetime_domain(); finalize_domain(d4); let d5 = lifetime_domain(); finalize_domain(d5); let d6 = lifetime_domain(); finalize_domain(d6); let d7 = lifetime_domain(); finalize_domain(d7); let d8 = lifetime_domain(); finalize_domain(d8); let d9 = lifetime_domain(); finalize_domain(d9); let d10 = lifetime_domain(); finalize_domain(d10); let d11 = lifetime_domain(); finalize_domain(d11); let d12 = lifetime_domain(); finalize_domain(d12); let d13 = lifetime_domain(); finalize_domain(d13); let d14 = lifetime_domain(); finalize_domain(d14); let d15 = lifetime_domain(); finalize_domain(d15); let d16 = lifetime_domain(); finalize_domain(d16); let d17 = lifetime_domain(); finalize_domain(d17); let d18 = lifetime_domain(); finalize_domain(d18); let d19 = lifetime_domain(); finalize_domain(d19); let d20 = lifetime_domain(); finalize_domain(d20); let d21 = lifetime_domain(); finalize_domain(d21); let d22 = lifetime_domain(); finalize_domain(d22); let d23 = lifetime_domain(); finalize_domain(d23); let d24 = lifetime_domain(); finalize_domain(d24); let d25 = lifetime_domain(); finalize_domain(d25); let d26 = lifetime_domain(); finalize_domain(d26); let d27 = lifetime_domain(); finalize_domain(d27); let d28 = lifetime_domain(); finalize_domain(d28); let d29 = lifetime_domain(); finalize_domain(d29); let d30 = lifetime_domain(); finalize_domain(d30); let d31 = lifetime_domain(); finalize_domain(d31); let d32 = lifetime_domain(); finalize_domain(d32); let d33 = lifetime_domain(); finalize_domain(d33); let d34 = lifetime_domain(); finalize_domain(d34); let d35 = lifetime_domain(); finalize_domain(d35); let d36 = lifetime_domain(); finalize_domain(d36); let d37 = lifetime_domain(); finalize_domain(d37); let d38 = lifetime_domain(); finalize_domain(d38); let d39 = lifetime_domain(); finalize_domain(d39); unit }
fn main() -> unit {
    let c0 = pickc();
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
                            let z = later(c0);
 let i = loan_read(life) { |s| insque(a, Option<ptr<Node>>::None, s) };
                            let j = loan_read(life) { |s| insque(c, Option<ptr<Node>>::Some(a), s) };
                            let k = loan_read(life) { |s| maybe(c0, b, a, s) };
                            let ab_link = loan_read(life) { |s| let r = ref_from_ptr(read, a, s); read(r@next) };
                            let ab_seen = match ab_link {
                                None => { u8(0) },
                                Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } },
                            };
                            let bc_link = loan_read(life) { |s| let r = ref_from_ptr(read, b, s); read(r@next) };
                            let bc_seen = match bc_link {
                                None => { u8(0) },
                                Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } },
                            };
                            let cb_link = loan_read(life) { |s| let r = ref_from_ptr(read, c, s); read(r@prev) };
                            let cb_seen = match cb_link {
                                None => { u8(0) },
                                Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } },
                            };
                            let ba_link = loan_read(life) { |s| let r = ref_from_ptr(read, b, s); read(r@prev) };
                            let ba_seen = match ba_link {
                                None => { u8(0) },
                                Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } },
                            };
                            let r = loan_read(life) { |s| remque(b, s) };
                            let vacant_b = loan_exclusive_read(life) { |ending| destroy(b, ending) };
                            let full_b = erase_slot<Node>(vacant_b);
                            deallocate(allocation_b, full_b);
                            let ac_link = loan_read(life) { |s| let r = ref_from_ptr(read, a, s); read(r@next) };
                            let ac_seen = match ac_link {
                                None => { u8(0) },
                                Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } },
                            };
                            let ca_link = loan_read(life) { |s| let r = ref_from_ptr(read, c, s); read(r@prev) };
                            let ca_seen = match ca_link {
                                None => { u8(0) },
                                Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } },
                            };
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
