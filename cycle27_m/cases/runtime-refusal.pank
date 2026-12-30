struct Record { channel: u8, marker: u8 }
struct Ticket { memory: Allocation, target: ptr<Record>, region: LifetimeDomain }
sum Slot { Empty, Full(Ticket), }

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

sum Decision { Stored(u8), Returned(Ticket), }

fn admit(ticket: Ticket, full: bool) -> Decision {
    if (full) {
        Decision::Returned(ticket)
    } else {
        let receipt = finish(Slot::Full(ticket));
        Decision::Stored(receipt)
    }
}

fn buffer_full() -> bool {
    match try_allocate_one<u8>() {
        None => { false },
        Some(grant) => {
            let OneBacking { allocation, raw } = grant;
            deallocate(allocation, raw);
            true
        },
    }
}

fn run(full: bool) -> unit {
    match try_allocate_one<Record>() {
        None => { unit },
        Some(grant) => {
            let OneBacking { allocation, raw } = grant;
            let vacant = into_slot<Record>(raw);
            let domain = lifetime_domain();
            let address = loan_read(domain) { |stable|
                initialize(vacant, Record { channel: u8(9), marker: u8(63) }, stable)
            };
            let local = Ticket { memory: allocation, target: address, region: domain };
            match admit(local, full) {
                Stored(marker) => { assert(marker == u8(63)) },
                Returned(ticket) => {
                    let marker = finish(Slot::Full(ticket));
                    assert(marker == u8(63))
                },
            }
        },
    }
}

fn main() -> unit {
    let full = buffer_full();
    run(full)
}
