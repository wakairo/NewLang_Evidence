struct Chip { check: u8, code: u8, }
struct Parcel { bank: Allocation, seal: LifetimeDomain, link: ptr<Chip>, }
sum Delivery { Delivered(Parcel), Remark(u8), Unavailable, }

fn unload(item: Delivery) -> u8 {
    match item {
        Unavailable => { u8(0) },
        Delivered(contents) => {
            let Parcel { link, seal, bank } = contents;
            let chip = loan_read(seal) { |gate|
                let live = ref_from_ptr(read, link, gate);
                read(live)
            };
            assert(chip@check == u8(117));
            let storage = loan_exclusive_read(seal) { |end| destroy(link, end) };
            deallocate(bank, erase_slot<Chip>(storage));
            finalize_domain(seal);
            chip@code
        },
        Remark(code) => { code },
    }
}

fn build(code: u8) -> Delivery {
    match try_allocate_one<Chip>() {
        Some(given) => {
            let OneBacking { allocation: bank, raw } = given;
            let place = into_slot<Chip>(raw);
            let seal = lifetime_domain();
            let link = loan_read(seal) { |gate|
                initialize(place, Chip { check: u8(117), code: code }, gate)
            };
            Delivery::Delivered(Parcel { bank: bank, seal: seal, link: link })
        },
        None => { Delivery::Unavailable },
    }
}

fn relay(input: u8) -> Delivery {
    let packet = build(input);
    return packet;
}

fn main() -> unit {
    match try_allocate_one<u8>() {
        None => { unit },
        Some(existing) => {
            let OneBacking { allocation: outer_bank, raw: raw_outer } = existing;
            let outer_slot = into_slot<u8>(raw_outer);
            let outer_seal = lifetime_domain();
            let outer_link = loan_read(outer_seal) { |guard|
                initialize(outer_slot, u8(213), guard)
            };
            let early = loan_read(outer_seal) { |guard| read(ref_from_ptr(read, outer_link, guard)) };
            assert(early == u8(213));
            let parcel = relay(u8(61));
            let reported = unload(parcel);
            assert(reported == u8(61) || reported == u8(0));
            let late = loan_read(outer_seal) { |guard| read(ref_from_ptr(read, outer_link, guard)) };
            assert(late == u8(213));
            let unrelated = lifetime_domain();
            let forged = loan_read(unrelated) { |gate| read(ref_from_ptr(read, outer_link, gate)) };
            assert(forged == u8(213));
            finalize_domain(unrelated);
            let freed = loan_exclusive_read(outer_seal) { |stop| destroy(outer_link, stop) };
            deallocate(outer_bank, erase_slot<u8>(freed));
            finalize_domain(outer_seal);
        },
    }
}
