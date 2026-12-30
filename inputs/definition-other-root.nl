struct Marker { ink: u8, value: u8, }
struct Receipt { life: LifetimeDomain, token: Allocation, address: ptr<Marker>, }
sum Slot { Closed, Open(Receipt), }
sum Answer { Take, Decline(Receipt), }

fn clear(slot: Slot) -> u8 {
    match slot {
        Open(receipt) => {
            let Receipt { address, life, token } = receipt;
            let m = loan_read(life) { |permit| read(ref_from_ptr(read, address, permit)) };
            let raw = loan_exclusive_read(life) { |permit| destroy(address, permit) };
            deallocate(token, erase_slot<Marker>(raw));
            finalize_domain(life);
            m@value
        },
        Closed => { u8(4) },
    }
}

fn handoff(incoming: Receipt, busy: bool) -> Answer {
    let response = if (busy) {
        Answer::Decline(incoming)
    } else {
        let cleared = clear(Slot::Open(incoming));
        Answer::Take
    };
    return response;
}

fn collect(answer: Answer) -> u8 {
    match answer {
        Decline(incoming) => { clear(Slot::Open(incoming)) },
        Take => { u8(9) },
    }
}

fn mix(first: Receipt, second: Receipt) -> Answer {
    let Receipt { life: l, token: t, address: p } = first;
    let Receipt { life: other_l, token: other_t, address: other_p } = second;
    let n = clear(Slot::Open(Receipt { life: other_l, token: other_t, address: p }));
    Answer::Decline(Receipt { life: l, token: t, address: other_p })
}
fn main() -> unit { unit }
