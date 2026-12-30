struct Node { next: Option<ptr<Node>>, payload: u8, }

fn close_node(address: ptr<Node>, ticket: Allocation, lifetime: LifetimeDomain) -> unit {
    let ended = loan_exclusive_read(lifetime) { |ending| destroy(address, ending) };
    let bytes = erase_slot<Node>(ended);
    finalize_domain(lifetime);
    deallocate(ticket, bytes);
    unit
}

fn choose_packet(keep_first: bool, first: OneBacking, second: OneBacking) -> OneBacking {
    let chosen = if (keep_first) {
        let OneBacking { allocation, raw } = second;
        deallocate(allocation, raw);
        return first;
    } else {
        let OneBacking { allocation, raw } = first;
        deallocate(allocation, raw);
        second
    };
    let selected_again = chosen;
    selected_again
}

fn main() -> unit {
    match try_allocate_one<Node>() {
        None => { unit },
        Some(first) => {
            match try_allocate_one<Node>() {
                None => {
                let OneBacking { allocation, raw } = first;
                deallocate(allocation, raw);
                unit
                },
                Some(second) => {
                let keep_first = usize(3) < usize(2);
                let picked = choose_packet(keep_first, first, second);
                let OneBacking { allocation, raw } = picked;
                let vacant = into_slot<Node>(raw);
                let domain = lifetime_domain();
                let p = loan_read(domain) { |stable|
                    initialize(vacant, Node { next: Option<ptr<Node>>::None, payload: u8(43) }, stable)
                };
                let seen = loan_read(domain) { |stable|
                    let reader = ref_from_ptr(read, p, stable);
                    read(reader@payload)
                };
                close_node(p, allocation, domain);
                unit
                },
            }
        },
    }
}
