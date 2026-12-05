fn field_is_short(free: usize, width: usize) -> bool {
    free < width
}

fn main() -> unit {
    let seed = usize(83);
    let available = if (seed < usize(90)) { usize(14) } else { usize(2) };
    let width = usize(15);
    let verdict = field_is_short(available, width);
    let retained = verdict;
    unit
}
