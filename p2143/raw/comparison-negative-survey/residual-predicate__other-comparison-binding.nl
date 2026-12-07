fn field_is_short(free: usize, width: usize) -> bool {
    let is_short = free < width;
    let separate = free < width;
    return separate;
}

fn main() -> unit {
    let extent = usize(101);
    let cursor = usize(87);
    let available = extent - cursor;
    let width = usize(15);
    let verdict = field_is_short(available, width);
    let retained = verdict;
    let decision = if (retained) { u8(41) } else { u8(183) };
    let copied = decision;
    unit
}
