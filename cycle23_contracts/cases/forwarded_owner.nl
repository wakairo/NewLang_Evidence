struct Carry { life: LifetimeDomain, value: u8 }

fn traverse(start: Carry, repeat: bool) -> u8 {
    loop (current = start, again = repeat) {
        if (again) {
            loan_write(current@value) { |w| store(w, u8(42)) };
            continue(current, false);
        } else {
            let Carry { life, value } = current;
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
