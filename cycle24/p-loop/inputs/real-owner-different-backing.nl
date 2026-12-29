struct Node { key: u8 }
struct Owner { pointer: ptr<Node>, capacity: Allocation, life: LifetimeDomain, count: usize }

fn main() -> unit {
    match try_allocate_one<Node>() {
        None => { unit },
        Some(first) => {
            let OneBacking { allocation: first_capacity, raw: first_raw } = first;
            match try_allocate_one<Node>() {
                None => { deallocate(first_capacity, first_raw) },
                Some(second) => {
                    let OneBacking { allocation: second_capacity, raw: second_raw } = second;
                    let slot = into_slot<Node>(first_raw);
                    let domain = lifetime_domain();
                    let root = loan_read(domain) { |stable|
                        initialize(slot, Node { key: u8(17) }, stable)
                    };
                    let initial = Owner { pointer: root, capacity: second_capacity, life: domain, count: usize(0) };
                    let final = loop (current = initial) {
                        let Owner { pointer, capacity, life, count } = current;
                        if (count < usize(1)) {
                            continue(Owner { pointer: pointer, capacity: capacity, life: life, count: count + usize(1) });
                        } else {
                            break Owner { pointer: pointer, capacity: capacity, life: life, count: count };
                        }
                    };
                    let Owner { pointer, capacity, life, count } = final;
                    let vacant = loan_exclusive_read(life) { |ending| destroy(pointer, ending) };
                    let restored_raw = erase_slot<Node>(vacant);
                    finalize_domain(life);
                    deallocate(first_capacity, restored_raw);
                    deallocate(capacity, second_raw)
                },
            }
        },
    }
}
