struct Node { next: Option<ptr<Node>>, payload: u8 }

fn insert_after(p: ptr<Node>, e: ptr<Node>, s: ref<read,LifetimeDomain>) -> unit {
    let rp = ref_from_ptr(read, p, s);
    let after = read(rp@next);
    let we = ref_from_ptr(write, e, s);
    let o1 = replace(we@next, after);
    let wp = ref_from_ptr(write, p, s);
    let o2 = replace(wp@next, Option<ptr<Node>>::Some(e));
    unit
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
                initialize(empty_a, Node { next: Option<ptr<Node>>::None, payload: u8(1) }, s)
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
                        initialize(empty_b, Node { next: Option<ptr<Node>>::None, payload: u8(2) }, s)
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
                                initialize(empty_c, Node { next: Option<ptr<Node>>::None, payload: u8(3) }, s)
                            };
                            let j = loan_read(life) { |s| insert_after(a, c, s) };
                            let k = loan_read(life) { |s| insert_after(a, b, s) };
                            let ab_link = loan_read(life) { |s| let r = ref_from_ptr(read, a, s); read(r@next) };
                            let ab_seen = match ab_link {
                                None => { u8(0) },
                                Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } },
                            };
                            assert(ab_seen == u8(2));
                            let bc_link = loan_read(life) { |s| let r = ref_from_ptr(read, b, s); read(r@next) };
                            let bc_seen = match bc_link {
                                None => { u8(0) },
                                Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } },
                            };
                            assert(bc_seen == u8(3));
                            let rn = loan_read(life) { |s| let r = ref_from_ptr(read, a, s); read(r@next) };
                            match rn {
                                None => { unit },
                                Some(q) => {
                                    let rm = loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@next) };
                                    let r1 = loan_read(life) { |s| let w = ref_from_ptr(write, a, s); replace(w@next, rm) };
                                    unit
                                },
                            };
                            let vacant_b = loan_exclusive_read(life) { |ending| destroy(b, ending) };
                            let full_b = erase_slot<Node>(vacant_b);
                            deallocate(allocation_b, full_b);
                            let ac_link = loan_read(life) { |s| let r = ref_from_ptr(read, a, s); read(r@next) };
                            let ac_seen = match ac_link {
                                None => { u8(0) },
                                Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } },
                            };
                            assert(ac_seen == u8(3));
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
