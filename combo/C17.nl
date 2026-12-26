struct Node { next: Option<ptr<Node>>, key: u8 }
fn main() -> unit {
    match try_allocate_one<Node>() {
        None => { unit },
        Some(g1) => {
            match try_allocate_one<Node>() {
                None => {
                    let OneBacking { allocation, raw } = g1;
                    deallocate(allocation, raw)
                },
                Some(g2) => {
                    let OneBacking { allocation: a1, raw: r1 } = g1;
                    let OneBacking { allocation: a2, raw: r2 } = g2;
                    let life = lifetime_domain();
                    let e1 = into_slot<Node>(r1);
                    let e2 = into_slot<Node>(r2);
                    let p2 = loan_read(life) { |st| initialize(e2, Node { next: Option<ptr<Node>>::None, key: u8(22) }, st) };
                    let p1 = loan_read(life) { |st| initialize(e1, Node { next: Option<ptr<Node>>::Some(p2), key: u8(11) }, st) };
                    let head = loan_read(life) { |st| read(ref_from_ptr(read, p1, st)) };
                    let far = match head@next {
                        None => { u8(0) },
                        Some(q) => {
                            loan_read(life) { |st|
                                let r = ref_from_ptr(read, q, st);
                                read(r@key)
                            }
                        },
                    };
                    assert(far == u8(22));
                    let v1 = loan_exclusive_read(life) { |en| destroy(p1, en) };
                    let v2 = loan_exclusive_read(life) { |en| destroy(p2, en) };
                    finalize_domain(life);
                    deallocate(a1, erase_slot<Node>(v1));
                    deallocate(a2, erase_slot<Node>(v2))
                },
            }
        },
    }
}
