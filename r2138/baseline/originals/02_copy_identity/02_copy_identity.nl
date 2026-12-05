fn pass_sample(payload: u8) -> u8 {
    return payload;
}

fn repeat_sample(payload: u8) -> u8 {
    let first = pass_sample(payload);
    let second = pass_sample(payload);
    pass_sample(first);
    second
}

fn main() -> unit {
    let seed = u8(43);
    repeat_sample(seed);
    pass_sample(seed);
}
