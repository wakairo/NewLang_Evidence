fn main() -> unit {
    let east: u8 = observe_east();
    let west: u8 = observe_west();
    let result: usize = reverse_select(east, west);
    result;
    return unit;
}

fn observe_east() -> u8 {
    let seed: u8 = u8(53);
    let copy: u8 = relay_cell(seed);
    let answer: u8 = keep_second(
        prepare_west(seed),
        prepare_east(relay_cell(copy))
    );
    keep_first(answer, seed);
    answer
}

fn observe_west() -> u8 {
    return keep_first(prepare_west(u8(79)), prepare_east(u8(19)));
}

fn reverse_select(first: u8, second: u8) -> u8 {
    let answer: u8 = keep_second(second, first);
    keep_second(first, second);
    answer
}

fn keep_first(first: u8, second: u8) -> u8 {
    relay_cell(second);
    return first;
}

fn keep_second(first: u8, second: u8) -> u8 {
    relay_cell(first);
    second
}

fn prepare_west(payload: u8) -> u8 {
    payload
}

fn prepare_east(payload: u8) -> u8 {
    relay_cell(payload);
    u8(167)
}

fn relay_cell(payload: u8) -> u8 {
    payload
}
