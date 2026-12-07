fn field_is_short(free: usize, width: usize) -> bool {
    let copied = free;
    return copied < width;
}

fn main() -> unit {
    let available = usize(14);
    let width = usize(15);
    let verdict = field_is_short(available, width);
    let retained = verdict;
    unit
}
