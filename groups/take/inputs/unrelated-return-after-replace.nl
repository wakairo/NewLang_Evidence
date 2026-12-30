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

fn withdraw(slot: ref<write,Slot>) -> Slot {
    let real_old = replace(slot, Slot::Empty);
    let n = finish(real_old);
    Slot::Empty
}

fn main() -> unit {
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
            let previous = loan_write(slot) { |w| withdraw(w) };
            let received = finish(previous);
            let now_empty = loan_write(slot) { |w| withdraw(w) };
            let earlier = finish(now_empty);
            let remaining = finish(slot);
            assert(received == u8(29));
            assert(earlier == u8(0));
            assert(remaining == u8(0))
        },
    }
}
