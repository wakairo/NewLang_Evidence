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

fn put(slot: ref<write,Slot>, ticket: Ticket) -> Slot {
    replace(slot, Slot::Full(ticket))
}

fn main() -> unit {
    match try_allocate_one<Record>() {
        None => { unit },
        Some(grant) => {
            let OneBacking { allocation, raw } = grant;
            let cold = into_slot<Record>(raw);
            let life = lifetime_domain();
            let address = loan_read(life) { |stable|
                initialize(cold, Record { channel: u8(7), marker: u8(181) }, stable)
            };
            let shelf = Slot::Empty;
            let old = loan_write(shelf) { |w|
                put(w, Ticket { memory: allocation, target: address, region: life })
            };
            match old {
                Empty => { unit },
                Full(old_ticket) => {
                    let Ticket { unknown: unused_target, memory: unused_memory, region: unused_region } = old_ticket;
                    let restored = loan_exclusive_read(unused_region) { |ending| destroy(unused_target, ending) };
                    let old_raw = erase_slot<Record>(restored);
                    finalize_domain(unused_region);
                    deallocate(unused_memory, old_raw);
                    assert(u8(1) == u8(2))
                },
            };
            let found = finish(shelf);
            assert(found == u8(181))
        },
    }
}
