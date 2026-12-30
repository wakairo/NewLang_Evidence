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

fn main() -> unit {
    match try_allocate_one<u8>() {
        None => { unit },
        Some(outer) => {
            let OneBacking { allocation: bank, raw: storage } = outer;
            let slot = into_slot<u8>(storage);
            let life = lifetime_domain();
            let p = loan_read(life) { |guard| initialize(slot, u8(217), guard) };
            let seen = loan_read(life) { |guard|
                let retained = ref_from_ptr(read, p, guard);
                let before = read(retained);
                assert(before == u8(217));
                let parcel_1 = issue(u8(29));
                let parcel_2 = issue(u8(67));
                let parcel_3 = issue(u8(113));
                let seen_3 = finish(parcel_3);
                assert(seen_3 == u8(113) || seen_3 == u8(0));
                let seen_2 = finish(parcel_2);
                assert(seen_2 == u8(67) || seen_2 == u8(0));
                let seen_1 = finish(parcel_1);
                assert(seen_1 == u8(29) || seen_1 == u8(0));
                read(retained)
            };
            assert(seen == u8(217));
            let hole = loan_exclusive_read(life) { |gate| destroy(p, gate) };
            deallocate(bank, erase_slot<u8>(hole));
            finalize_domain(life);
        },
    }
}
