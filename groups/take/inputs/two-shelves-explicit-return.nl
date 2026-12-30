struct Record { channel: u8, marker: u8 }
struct Ticket { memory: Allocation, target: ptr<Record>, region: LifetimeDomain }
sum Slot { Full(Ticket), Empty, }

fn finish(slot: Slot) -> u8 {
    match slot {
        Empty => { u8(0) },
        Full(ticket) => {
            let Ticket { region, memory, target } = ticket;
            let observed = loan_read(region) { |stable|
                read(ref_from_ptr(read, target, stable))
            };
            let restored = loan_exclusive_read(region) { |ending| destroy(target, ending) };
            let raw = erase_slot<Record>(restored);
            finalize_domain(region);
            deallocate(memory, raw);
            observed@marker
        },
    }
}

fn withdraw(slot: ref<write,Slot>) -> Slot {
    return replace(slot, Slot::Empty);
}

fn main() -> unit {
    let bare = Slot::Empty;
    let empty_old = loan_write(bare) { |x| withdraw(x) };
    let e1 = finish(empty_old);
    let e2 = finish(bare);
    assert(e1 == u8(0) && e2 == u8(0));
    match try_allocate_one<Record>() {
        None => { unit },
        Some(grant) => {
            let OneBacking { allocation, raw } = grant;
            let vacant = into_slot<Record>(raw);
            let domain = lifetime_domain();
            let address = loan_read(domain) { |stable|
                initialize(vacant, Record { channel: u8(9), marker: u8(29) }, stable)
            };
            let local = Ticket { memory: allocation, target: address, region: domain };
            let slot = Slot::Full(local);
            match try_allocate_one<Record>() {
                None => {
                    let held = loan_write(slot) { |w| withdraw(w) };
                    let val = finish(held);
                    assert(val == u8(29));
                    let rest = finish(slot);
                    assert(rest == u8(0));
                },
                Some(next) => {
                    let OneBacking { allocation: b, raw: raw_b } = next;
                    let k = into_slot<Record>(raw_b);
                    let domain_b = lifetime_domain();
                    let ptr_b = loan_read(domain_b) { |s|
                        initialize(k, Record { channel: u8(11), marker: u8(81) }, s)
                    };
                    let second = Slot::Full(Ticket { memory: b, target: ptr_b, region: domain_b });
                    let old = loan_write(slot) { |w| withdraw(w) };
                    let storage = loan_write(second) { |w| withdraw(w) };
                    let pending_a = finish(slot);
                    let pending_b = finish(second);
                    assert(pending_a == u8(0) && pending_b == u8(0));
                    let b_val = finish(storage);
                    let a_val = finish(old);
                    assert(b_val == u8(81) && a_val == u8(29));
                },
            }
        },
    }
}
