struct Carry { life: LifetimeDomain, value: u8 }

fn traverse(start: Carry, repeat: bool) -> u8 {
    loop (again = repeat) {
        if (again) {
            loan_write(start@value) { |w| store(w, u8(42)) };
            continue(false);
        } else {
            break unit;
        }
    };
    let Carry { life, value } = start;
    finalize_domain(life);
    value
}

fn main() -> unit {
    let first = Carry { life: lifetime_domain(), value: u8(7) };
    let second = Carry { life: lifetime_domain(), value: u8(7) };
    let unchanged = traverse(first, false);
    let changed = traverse(second, true);
    assert(unchanged == u8(7) && changed == u8(42));
}
