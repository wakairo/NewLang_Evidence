struct Record { mode: u8, key: u8 }
struct Ticket { memory: Allocation, target: ptr<Record>, region: LifetimeDomain }
sum Slot { Empty, Full(Ticket), }

fn issue(mark: u8) -> Slot {
    match try_allocate_one<Record>() {
        None => { Slot::Empty },
        Some(grant) => {
            let OneBacking { allocation, raw } = grant;
            let uninitialized = into_slot<Record>(raw);
            let domain = lifetime_domain();
            let target = loan_read(domain) { |stable|
                initialize(uninitialized, Record { mode: u8(2), key: mark }, stable)
            };
            Slot::Full(Ticket { memory: allocation, target: target, region: domain })
        },
    }
}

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
            observed@key
        },
    }
}

fn run(mark: u8) -> u8 {
    let result = match issue(mark) {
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
            return observed@key;
        },
    };
    result
}
fn main() -> unit {
    let value = run(u8(101));
    assert(value == u8(101) || value == u8(0));
}
