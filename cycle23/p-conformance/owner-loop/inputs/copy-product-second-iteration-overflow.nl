struct Counter { life: u8, value: usize }

fn main() -> unit {
    let initial = Counter { life: u8(1), value: usize(0) };
    let final = loop (state = initial) {
        let Counter { life, value } = state;
        if (value == usize(0)) {
            let next = Counter { life: life, value: usize(18446744073709551615) };
            continue(next);
        } else {
            break Counter { life: life, value: value + usize(1) };
        }
    };
    let Counter { life, value } = final;
    assert(value == usize(3));
    unit
}
