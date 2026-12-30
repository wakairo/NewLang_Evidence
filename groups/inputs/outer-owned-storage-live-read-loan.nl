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
            if (early) {
                let previous = replace(dest, u8(61));
                assert(previous == u8(9));
                return u8(33);
            } else { unit };
            observed@key
        },
    }
}

fn allocate_flag() -> bool {
    match try_allocate_one<u8>() {
        None => { false },
        Some(grant) => {
            let OneBacking { allocation: token, raw: area } = grant;
            deallocate(token, area);
            true
        },
    }
}

fn run(mark: u8, dest: ref<write,u8>, early: bool) -> u8 {
    let result = match issue(mark) {
        Empty => {
            let previous = replace(dest, u8(41));
            assert(previous == u8(9));
            return u8(11);
        },
        Full(ticket) => {
            let Ticket { region, memory, target } = ticket;
            let observed = loan_read(region) { |stable|
                read(ref_from_ptr(read, target, stable))
            };
            let restored = loan_exclusive_read(region) { |ending| destroy(target, ending) };
            let raw = erase_slot<Record>(restored);
            finalize_domain(region);
            deallocate(memory, raw);
            if (early) {
                let previous = replace(dest, u8(61));
                assert(previous == u8(9));
                return u8(33);
            } else { unit };
            observed@key
        },
    };
    let previous = replace(dest, u8(52));
    assert(previous == u8(9));
    assert(result == mark);
    result
}
fn main() -> unit {
    match try_allocate_one<u8>() {
        None => { unit },
        Some(outside) => {
            let OneBacking { allocation: memory, raw } = outside;
            let home = into_slot<u8>(raw);
            let lifetime = lifetime_domain();
            let ptr_outer = loan_read(lifetime) { |stable| initialize(home, u8(203), stable) };
            let state = u8(9);
            let still_live = loan_read(lifetime) { |stable|
                let before = ref_from_ptr(read, ptr_outer, stable);
                let early = allocate_flag();
                let got = loan_write(state) { |dest| run(u8(101), dest, early) };
                let vacant = got == u8(11) && state == u8(41);
                let early_full = early && got == u8(33) && state == u8(61);
                let normal_full = !early && got == u8(101) && state == u8(52);
                assert(vacant || early_full || normal_full);
                read(before)
            };
            assert(still_live == u8(203));
            let rest = loan_exclusive_read(lifetime) { |ending| destroy(ptr_outer, ending) };
            let storage = erase_slot<u8>(rest);
            finalize_domain(lifetime);
            deallocate(memory, storage)
        },
    }
}
