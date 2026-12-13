struct StreamWindow { capacity: u8, retries: u8 }

fn write_limit(target: ref<write,u8>, next: u8) -> u8 {
    replace(target, next)
}

fn main() -> unit {
    let config = StreamWindow{capacity: u8(199), retries: u8(53)};
    let requested = u8(7);
    let previous = loan_write(config@retries) { |lend|
        let prior = replace(lend, requested);
        prior
    };
    let current = config@retries;
    let sibling = config@capacity;
    let old_copy = previous;
    return unit;
}
