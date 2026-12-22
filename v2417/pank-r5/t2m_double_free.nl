struct Node { next: Option<ptr<Node>>, payload: u8 }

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
                    let jn = loan_read(life) { |s| let r = ref_from_ptr(read, a, s); read(r@next) };
                    let j1 = loan_read(life) { |s| let w = ref_from_ptr(write, b, s); replace(w@next, jn) };
                    let j2 = loan_read(life) { |s| let w = ref_from_ptr(write, a, s); replace(w@next, Option<ptr<Node>>::Some(b)) };
                    let ab_link = loan_read(life) { |s| let r = ref_from_ptr(read, a, s); read(r@next) };
                    let ab_seen = match ab_link {
                        None => { u8(0) },
                        Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); let v = read(r); v@payload } },
                    };
                    assert(ab_seen == u8(2));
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
                    let again = loan_exclusive_read(life) { |ending| destroy(b, ending) };
                    let full_again = erase_slot<Node>(again);
                    deallocate(allocation_b, full_again);
                    let ax_link = loan_read(life) { |s| let r = ref_from_ptr(read, a, s); read(r@next) };
                    let ax_seen = match ax_link {
                        None => { u8(0) },
                        Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); let v = read(r); v@payload } },
                    };
                    assert(ax_seen == u8(0));
                    let keep = loan_read(life) { |s| let r = ref_from_ptr(read, a, s); let v = read(r); v@payload };
                    assert(keep == u8(1));
                    let vacant_a = loan_exclusive_read(life) { |ending| destroy(a, ending) };
                    let full_a = erase_slot<Node>(vacant_a);
                    deallocate(allocation_a, full_a);
                    finalize_domain(life);
                    unit
                },
            }
        },
    }
}
