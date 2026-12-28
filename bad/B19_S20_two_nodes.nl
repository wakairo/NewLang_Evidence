struct Node { next: Option<ptr<Node>>, value: u32 }

fn node_value(n: ref<read,Node>) -> u32 {
    read(n@value)
}

fn linked_pair() -> u32 {
    match try_allocate_one<Node>() {
        None => { u32(0) },
        Some(first) => {
            let OneBacking { allocation: head_memory, raw: head_raw } = first;
            match try_allocate_one<Node>() {
                None => { deallocate(head_memory, head_raw); u32(0) },
                Some(second) => {
                    let OneBacking { allocation: tail_memory, raw: tail_raw } = second;
                    let life = lifetime_domain();
                    let tail_slot = into_slot<Node>(tail_raw);
                    let tail = loan_read(life) { |stable|
                        initialize(tail_slot, Node { next: Option<ptr<Node>>::None, value: u32(20) }, stable)
                    };
                    let head_slot = into_slot<Node>(head_raw);
                    let head = loan_read(life) { |stable|
                        initialize(head_slot, Node { next: Option<ptr<Node>>::Some(tail), value: u32(10) }, stable)
                    };
                    let beyond = loan_read(life) { |stable|
                        let h = ref_from_ptr(read, head, stable);
                        match read(h@next) {
                            None => { u32(0) },
                            Some(q) => { node_value(ref_from_ptr(read, q, stable)) },
                        }
                    };
                    loan_read(life) { |stable|
                        let h = ref_from_ptr(write, head, stable);
                        store(h@next, Option<ptr<Node>>::None);
                        store(h@value, u32(11));
                    };
                    let tail_empty = loan_exclusive_read(life) { |ending| destroy(tail, ending) };
                    let tail_again = erase_slot<Node>(tail_empty);
                    deallocate(tail_memory, tail_again);
                    deallocate(tail_memory, tail_again);
                    let kept = loan_read(life) { |stable| node_value(ref_from_ptr(read, head, stable)) };
                    let head_empty = loan_exclusive_read(life) { |ending| destroy(head, ending) };
                    finalize_domain(life);
                    deallocate(head_memory, erase_slot<Node>(head_empty));
                    if (beyond < u32(1000) && kept < u32(1000)) { beyond * u32(1000) + kept } else { u32(1) }
                },
            }
        },
    }
}

fn main() -> unit {
    let result = linked_pair();
    assert(result == u32(20011));
}
