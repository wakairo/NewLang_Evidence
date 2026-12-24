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
                            loan_read(life) { |s| requeue(a, Option<ptr<Node>>::Some(c), u8(4), s) };
                            let k1 = loan_read(life) { |s| next_payload(b, s) };
                            assert(k1 == u8(3));
                            let k2 = loan_read(life) { |s| prev_payload(b, s) };
                            assert(k2 == u8(0));
                            let k3 = loan_read(life) { |s| next_payload(c, s) };
                            assert(k3 == u8(4));
                            let k4 = loan_read(life) { |s| prev_payload(c, s) };
                            assert(k4 == u8(2));
                            let k5 = loan_read(life) { |s| next_payload(a, s) };
                            assert(k5 == u8(0));
                            let k6 = loan_read(life) { |s| prev_payload(a, s) };
                            assert(k6 == u8(3));
                            let seen = loan_read(life) { |s| evict(b, s) };
                            assert(seen == u8(2));
                            let vacant_b = loan_exclusive_read(life) { |ending| destroy(b, ending) };
                            let full_b = erase_slot<Node>(vacant_b);
                            deallocate(allocation_b, full_b);
                            let k7 = loan_read(life) { |s| next_payload(c, s) };
                            assert(k7 == u8(4));
                            let k8 = loan_read(life) { |s| prev_payload(c, s) };
                            assert(k8 == u8(0));
                            let k9 = loan_read(life) { |s| next_payload(a, s) };
                            assert(k9 == u8(0));
                            let k10 = loan_read(life) { |s| prev_payload(a, s) };
                            assert(k10 == u8(3));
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
