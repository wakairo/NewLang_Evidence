fn main() -> unit {
    let captured: usize = wide_observation();
    take_wide(captured);
}

fn wide_observation() -> usize {
    let narrow: u8 = u8(49);
    let wide: usize = usize(30107);
    return select_wide(take_narrow(narrow), take_narrow(narrow));
}

fn select_wide(narrow: u8, wide: usize) -> usize {
    take_narrow(narrow);
    wide
}

fn take_narrow(value: u8) -> u8 {
    value
}

fn take_wide(value: usize) -> usize {
    return value;
}
