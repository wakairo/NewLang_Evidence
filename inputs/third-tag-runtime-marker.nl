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
    let mark = unload(Delivery::Remark(u8(177)));
    assert(mark == u8(177));
    let delivered = relay(u8(59));
    let transported = delivered;
    let result = unload(transported);
    if (result == u8(0)) {
        match try_allocate_one<u8>() {
            None => { unit },
            Some(marker) => {
                let OneBacking { allocation, raw } = marker;
                deallocate(allocation, raw)
            },
        }
    } else {
        assert(result == u8(59))
    }
}
