struct Node { next: Option<ptr<Node>>, prev: Option<ptr<Node>>, payload: u8 }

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
                            loan_read(life) { |s|
                                let wp = ref_from_ptr(write, a, s);
                                let we = ref_from_ptr(write, c, s);
                                store(we@next, read(wp@next));
                                store(we@prev, Option<ptr<Node>>::Some(a));
                                store(wp@next, Option<ptr<Node>>::Some(c));
                                match read(we@next) {
                                    None => { unit },
                                    Some(n) => { let wn = ref_from_ptr(write, n, s); store(wn@prev, Option<ptr<Node>>::Some(c)) },
                                }
                            };
                            loan_read(life) { |s|
                                let wp = ref_from_ptr(write, a, s);
                                let we = ref_from_ptr(write, b, s);
                                store(we@next, read(wp@next));
                                store(we@prev, Option<ptr<Node>>::Some(a));
                                store(wp@next, Option<ptr<Node>>::Some(b));
                                match read(we@next) {
                                    None => { unit },
                                    Some(n) => { let wn = ref_from_ptr(write, n, s); store(wn@prev, Option<ptr<Node>>::Some(b)) },
                                }
                            };
                            let ab = loan_read(life) { |s|
                                let r = ref_from_ptr(read, a, s);
                                match read(r@next) {
                                    None => { u8(0) },
                                    Some(q) => { let t = ref_from_ptr(read, q, s); read(t@payload) },
                                }
                            };
                            assert(ab == u8(2));
                            let bc = loan_read(life) { |s|
                                let r = ref_from_ptr(read, b, s);
                                match read(r@next) {
                                    None => { u8(0) },
                                    Some(q) => { let t = ref_from_ptr(read, q, s); read(t@payload) },
                                }
                            };
                            assert(bc == u8(3));
                            let cb = loan_read(life) { |s|
                                let r = ref_from_ptr(read, c, s);
                                match read(r@prev) {
                                    None => { u8(0) },
                                    Some(q) => { let t = ref_from_ptr(read, q, s); read(t@payload) },
                                }
                            };
                            assert(cb == u8(2));
                            let ba = loan_read(life) { |s|
                                let r = ref_from_ptr(read, b, s);
                                match read(r@prev) {
                                    None => { u8(0) },
                                    Some(q) => { let t = ref_from_ptr(read, q, s); read(t@payload) },
                                }
                            };
                            assert(ba == u8(1));
                            loan_read(life) { |s|
                                let r = ref_from_ptr(read, b, s);
                                let next = read(r@next);
                                let prev = read(r@prev);
                                match next {
                                    None => { unit },
                                    Some(n) => { let wn = ref_from_ptr(write, n, s); store(wn@prev, prev) },
                                };
                                match prev {
                                    None => { unit },
                                    Some(p) => { let wp = ref_from_ptr(write, p, s); store(wp@next, next) },
                                };
                                let we = ref_from_ptr(write, b, s);
                                store(we@payload, u8(5))
                            };
                            loan_read(life) { |s|
                                let wp = ref_from_ptr(write, c, s);
                                let we = ref_from_ptr(write, b, s);
                                store(we@next, read(wp@next));
                                store(we@prev, Option<ptr<Node>>::Some(c));
                                store(wp@next, Option<ptr<Node>>::Some(b));
                                match read(we@next) {
                                    None => { unit },
                                    Some(n) => { let wn = ref_from_ptr(write, n, s); store(wn@prev, Option<ptr<Node>>::Some(b)) },
                                }
                            };
                            let ac1 = loan_read(life) { |s|
                                let r = ref_from_ptr(read, a, s);
                                match read(r@next) {
                                    None => { u8(0) },
                                    Some(q) => { let t = ref_from_ptr(read, q, s); read(t@payload) },
                                }
                            };
                            assert(ac1 == u8(3));
                            let cb1 = loan_read(life) { |s|
                                let r = ref_from_ptr(read, c, s);
                                match read(r@next) {
                                    None => { u8(0) },
                                    Some(q) => { let t = ref_from_ptr(read, q, s); read(t@payload) },
                                }
                            };
                            assert(cb1 == u8(5));
                            let bc1 = loan_read(life) { |s|
                                let r = ref_from_ptr(read, b, s);
                                match read(r@prev) {
                                    None => { u8(0) },
                                    Some(q) => { let t = ref_from_ptr(read, q, s); read(t@payload) },
                                }
                            };
                            assert(bc1 == u8(3));
                            let ca1 = loan_read(life) { |s|
                                let r = ref_from_ptr(read, c, s);
                                match read(r@prev) {
                                    None => { u8(0) },
                                    Some(q) => { let t = ref_from_ptr(read, q, s); read(t@payload) },
                                }
                            };
                            assert(ca1 == u8(1));
                            let bn1 = loan_read(life) { |s|
                                let r = ref_from_ptr(read, b, s);
                                match read(r@next) {
                                    None => { u8(0) },
                                    Some(q) => { let t = ref_from_ptr(read, q, s); read(t@payload) },
                                }
                            };
                            assert(bn1 == u8(0));
                            let seen = loan_read(life) { |s|
                                let r = ref_from_ptr(read, b, s);
                                let next = read(r@next);
                                let prev = read(r@prev);
                                match next {
                                    None => { unit },
                                    Some(n) => { let wn = ref_from_ptr(write, n, s); store(wn@prev, prev) },
                                };
                                match prev {
                                    None => { unit },
                                    Some(p) => { let wp = ref_from_ptr(write, p, s); store(wp@next, next) },
                                };
                                read(r@payload)
                            };
                            assert(seen == u8(5));
                            let vacant_b = loan_exclusive_read(life) { |ending| destroy(b, ending) };
                            let full_b = erase_slot<Node>(vacant_b);
                            deallocate(allocation_b, full_b);
                            let ac = loan_read(life) { |s|
                                let r = ref_from_ptr(read, a, s);
                                match read(r@next) {
                                    None => { u8(0) },
                                    Some(q) => { let t = ref_from_ptr(read, q, s); read(t@payload) },
                                }
                            };
                            assert(ac == u8(3));
                            let ca = loan_read(life) { |s|
                                let r = ref_from_ptr(read, c, s);
                                match read(r@prev) {
                                    None => { u8(0) },
                                    Some(q) => { let t = ref_from_ptr(read, q, s); read(t@payload) },
                                }
                            };
                            assert(ca == u8(1));
                            let cn = loan_read(life) { |s|
                                let r = ref_from_ptr(read, c, s);
                                match read(r@next) {
                                    None => { u8(0) },
                                    Some(q) => { let t = ref_from_ptr(read, q, s); read(t@payload) },
                                }
                            };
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
