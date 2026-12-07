fn quota_ready(pending: usize) -> bool {
    return // The checked operand follows.
        pending == usize(7);
}

fn main() -> unit {
    let pending = usize(7);
    let selected = if (quota_ready(usize(7))) { u8(164) } else { u8(53) };
    let observed = selected;
    let retained = pending;
    unit
}
