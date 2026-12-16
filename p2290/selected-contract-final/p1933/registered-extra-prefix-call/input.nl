fn sample_slots(load: usize) -> u8 {
    if (load < usize(80)) { u8(27) } else { u8(203) }
}

fn slots_count(octet: u8) -> usize {
    let count = usize(octet);
    count
}

fn retain_selected(input: u8) -> unit {
    let seen = input;
    seen;
    return unit;
}

fn main() -> unit {
    let load = usize(80);
    let extra = sample_slots(load);
    let octet = sample_slots(load);
    let quantity = slots_count(octet);
    let count = quantity;
    let bound = usize(128);
    let compare = bound < count;
    let decision = compare;
    let selected = if (decision) { u8(61) } else { u8(179) };
    let argument = selected;
    retain_selected(argument);
    let later = argument;
    let original = selected;
    return unit;
}
