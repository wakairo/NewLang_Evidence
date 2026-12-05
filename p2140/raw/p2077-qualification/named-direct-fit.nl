fn field_is_short(free: usize, width: usize) -> bool {
    let is_short = free < width;
    return is_short;
}

fn main() -> unit {
    let extent = usize(103);
    let cursor = usize(87);
    let available = extent - cursor;
    let width = usize(15);
    let decision = if (field_is_short(available, width)) { usize(4097) } else { usize(73) };
    let copied = decision;
    let original = available;
    return unit;
}
