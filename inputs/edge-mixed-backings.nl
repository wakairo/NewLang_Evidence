struct Token { mark: u8, }
fn forward(packet: OneBacking) -> OneBacking {
    let receiver = packet;
    return receiver;
}
fn choose(flag: bool, left: OneBacking, right: OneBacking) -> OneBacking {
    let selected = if (flag) {
        let OneBacking { allocation, raw } = right;
        deallocate(allocation, raw);
        left
    } else {
        let OneBacking { allocation, raw } = left;
        deallocate(allocation, raw);
        right
    };
    let received = forward(selected);
    received
}
fn main() -> unit {
    match try_allocate_one<Token>() {
        None => { unit },
        Some(left) => {
            match try_allocate_one<Token>() {
                None => { let OneBacking { allocation, raw } = left; deallocate(allocation, raw); },
                Some(right) => {
                    let OneBacking { allocation: a, raw: raw_a } = left;
                    let OneBacking { allocation: b, raw: raw_b } = right;
                    deallocate(a, raw_b);
                    deallocate(b, raw_a);
                    let selected = left;
                    let delivered = forward(selected);
                    let OneBacking { allocation, raw } = delivered;
                    let slot = into_slot<Token>(raw);
                    let life = lifetime_domain();
                    let p = loan_read(life) { |g| initialize(slot, Token { mark: u8(87) }, g) };
                    let seen = loan_read(life) { |g| read(ref_from_ptr(read, p, g)) };
                    assert(seen@mark == u8(87));
                    let vacated = loan_exclusive_read(life) { |g| destroy(p, g) };
                    deallocate(allocation, erase_slot<Token>(vacated));
                    finalize_domain(life);
                },
            }
        },
    }
}
