struct Carry { life: LifetimeDomain, value: u8 }

fn traverse(start: Carry, repeat: bool) -> u8 {
    loop (current = start, again = repeat) {
        let Carry { life, value } = current;
        if (again) {
            continue(Carry { life: life, value: u8(42) }, false);
        } else {
            finalize_domain(life);
            break value;
        }
    }
}

fn main() -> unit {
    let first = Carry { life: lifetime_domain(), value: u8(7) };
    let second = Carry { life: lifetime_domain(), value: u8(7) };
    let unchanged = traverse(first, false);
    let changed = traverse(second, true);
    assert(unchanged == u8(7) && changed == u8(42));
}
