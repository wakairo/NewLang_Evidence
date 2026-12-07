struct Gauge { stamp: u8, limit: u8 }

fn tune(slot: ref<write,u8>, value: u8) -> u8 {
    let target = slot;
    let displaced = replace(target, value);
    displaced
}

fn main() -> unit {
    let gauge = Gauge{stamp: u8(219), limit: u8(91)};
    let request = u8(0);
    let previous = loan_write(gauge@limit) { |permit|
        let access = permit;
        tune(access, request)
    };
    let current = gauge@limit;
    let sibling = gauge@stamp;
    let previous_copy = previous;
    return unit;
}
