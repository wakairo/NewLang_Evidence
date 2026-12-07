fn field_is_short(free: usize, width: usize) -> bool {
    return free < width;
}

fn main() -> unit {
    let available = usize(14);
    let width = usize(15);
    let verdict = field_is_short(available, usize(15));
    let retained = verdict;
    unit
}
