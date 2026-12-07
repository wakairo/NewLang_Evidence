fn field_is_short(free: usize, width: usize) -> bool {
    free < width
}

fn main() -> unit {
    let extent = usize(101);
    let cursor = usize(87);
    let available = extent - cursor;
    let width = usize(15);
    let decoy = usize(14);
    let verdict = field_is_short(decoy, width);
    let retained = verdict;
    let decision = if (retained) { u8(41) } else { u8(183) };
    let copied = decision;
    unit
}
