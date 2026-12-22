struct Item { down: Option<ptr<Item>>, up: Option<ptr<Item>>, val: u8 }


fn main() -> unit {
    match try_allocate_one<Item>() {
        None => { unit },
        Some(grant_a) => {
            let life = lifetime_domain();
            let OneBacking { allocation, raw } = grant_a;
            let allocation_a = allocation;
            let empty_a = into_slot<Item>(raw);
            let a = loan_read(life) { |s|
                initialize(empty_a, Item { down: Option<ptr<Item>>::None, up: Option<ptr<Item>>::None, val: u8(1) }, s)
            };
            match try_allocate_one<Item>() {
                None => {
                    let vacant_a = loan_exclusive_read(life) { |ending| destroy(a, ending) };
                    let full_a = erase_slot<Item>(vacant_a);
                    deallocate(allocation_a, full_a);
                    finalize_domain(life);
                    unit
                },
                Some(grant_b) => {
                    let OneBacking { allocation, raw } = grant_b;
                    let allocation_b = allocation;
                    let empty_b = into_slot<Item>(raw);
                    let b = loan_read(life) { |s|
                        initialize(empty_b, Item { down: Option<ptr<Item>>::None, up: Option<ptr<Item>>::None, val: u8(2) }, s)
                    };
                    match try_allocate_one<Item>() {
                        None => {
                            let vacant_b = loan_exclusive_read(life) { |ending| destroy(b, ending) };
                            let full_b = erase_slot<Item>(vacant_b);
                            deallocate(allocation_b, full_b);
                            let vacant_a = loan_exclusive_read(life) { |ending| destroy(a, ending) };
                            let full_a = erase_slot<Item>(vacant_a);
                            deallocate(allocation_a, full_a);
                            finalize_domain(life);
                            unit
                        },
                        Some(grant_c) => {
                            let OneBacking { allocation, raw } = grant_c;
                            let allocation_c = allocation;
                            let empty_c = into_slot<Item>(raw);
                            let c = loan_read(life) { |s|
                                initialize(empty_c, Item { down: Option<ptr<Item>>::None, up: Option<ptr<Item>>::None, val: u8(3) }, s)
                            };
                            let i1 = loan_read(life) { |s| let w = ref_from_ptr(write, a, s); replace(w@up, Option<ptr<Item>>::None) };
                            let i2 = loan_read(life) { |s| let w = ref_from_ptr(write, a, s); replace(w@down, Option<ptr<Item>>::None) };
                            let jn = loan_read(life) { |s| let r = ref_from_ptr(read, a, s); read(r@down) };
                            let j1 = loan_read(life) { |s| let w = ref_from_ptr(write, c, s); replace(w@down, jn) };
                            let j2 = loan_read(life) { |s| let w = ref_from_ptr(write, c, s); replace(w@up, Option<ptr<Item>>::Some(a)) };
                            let j3 = loan_read(life) { |s| let w = ref_from_ptr(write, a, s); replace(w@down, Option<ptr<Item>>::Some(c)) };
                            let jm = loan_read(life) { |s| let r = ref_from_ptr(read, c, s); read(r@down) };
                            
                            let kn = loan_read(life) { |s| let r = ref_from_ptr(read, a, s); read(r@down) };
                            let k1 = loan_read(life) { |s| let w = ref_from_ptr(write, b, s); replace(w@down, kn) };
                            let k2 = loan_read(life) { |s| let w = ref_from_ptr(write, b, s); replace(w@up, Option<ptr<Item>>::Some(a)) };
                            let k3 = loan_read(life) { |s| let w = ref_from_ptr(write, a, s); replace(w@down, Option<ptr<Item>>::Some(b)) };
                            let km = loan_read(life) { |s| let r = ref_from_ptr(read, b, s); read(r@down) };
                            let k4 = loan_read(life) { |s| let w = ref_from_ptr(write, c, s); replace(w@up, Option<ptr<Item>>::Some(b)) };
                            let ab_link = loan_read(life) { |s| let r = ref_from_ptr(read, a, s); read(r@down) };
                            let ab_seen = match ab_link {
                                None => { u8(0) },
                                Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@val) } },
                            };
                            assert(ab_seen == u8(2));
                            let bc_link = loan_read(life) { |s| let r = ref_from_ptr(read, b, s); read(r@down) };
                            let bc_seen = match bc_link {
                                None => { u8(0) },
                                Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@val) } },
                            };
                            assert(bc_seen == u8(3));
                            let cb_link = loan_read(life) { |s| let r = ref_from_ptr(read, c, s); read(r@up) };
                            let cb_seen = match cb_link {
                                None => { u8(0) },
                                Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@val) } },
                            };
                            assert(cb_seen == u8(2));
                            let ba_link = loan_read(life) { |s| let r = ref_from_ptr(read, b, s); read(r@up) };
                            let ba_seen = match ba_link {
                                None => { u8(0) },
                                Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@val) } },
                            };
                            assert(ba_seen == u8(1));
                            let rn = loan_read(life) { |s| let r = ref_from_ptr(read, b, s); read(r@down) };
                            let rp = loan_read(life) { |s| let r = ref_from_ptr(read, b, s); read(r@up) };
                            let r1 = loan_read(life) { |s| let w = ref_from_ptr(write, c, s); replace(w@up, rp) };
                            let r2 = loan_read(life) { |s| let w = ref_from_ptr(write, a, s); replace(w@down, rn) };
                            let vacant_b = loan_exclusive_read(life) { |ending| destroy(b, ending) };
                            let full_b = erase_slot<Item>(vacant_b);
                            deallocate(allocation_b, full_b);
                            let ac_link = loan_read(life) { |s| let r = ref_from_ptr(read, a, s); read(r@down) };
                            let ac_seen = match ac_link {
                                None => { u8(0) },
                                Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@val) } },
                            };
                            assert(ac_seen == u8(3));
                            let ca_link = loan_read(life) { |s| let r = ref_from_ptr(read, c, s); read(r@up) };
                            let ca_seen = match ca_link {
                                None => { u8(0) },
                                Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@val) } },
                            };
                            assert(ca_seen == u8(1));
                            let vacant_c = loan_exclusive_read(life) { |ending| destroy(c, ending) };
                            let full_c = erase_slot<Item>(vacant_c);
                            deallocate(allocation_c, full_c);
                            let vacant_a = loan_exclusive_read(life) { |ending| destroy(a, ending) };
                            let full_a = erase_slot<Item>(vacant_a);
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
