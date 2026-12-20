struct Measurement { amount: u16, exact: bool }
sum Reply { Found(Measurement), NoMemory }

fn measure(input: u16) -> Reply {
    let reply = match try_allocate_one<u16>() {
        None => { Reply::NoMemory },
        Some(carrier) => {
            let OneBacking { allocation, raw } = carrier;
            let cell = into_slot<u16>(raw);
            let domain = lifetime_domain();
            let pointer = loan_read(domain) { |capability|
                initialize(cell, input, capability)
            };
            let actual = loan_read(domain) { |capability|
                read(ref_from_ptr(read, pointer, capability))
            };
            let empty = loan_exclusive_read(domain) { |end|
                destroy(pointer, end)
            };
            let recovered = erase_slot<u16>(empty);
            finalize_domain(domain);
            deallocate(allocation, recovered);
            assert(actual < u16(65535));
            Reply::Found(Measurement { amount: actual + u16(1), exact: true })
        },
    };
    reply
}

fn main() -> unit {
    let reply = measure(u16(513));
    let observed = match reply {
        NoMemory => { u8(0) },
        Found(value) => {
            let exact = value@exact;
            let amount = value@amount;
            assert(exact);
            assert(amount == u16(514));
            u8(153)
        },
    };
    assert(observed == u8(153));
    unit
}
