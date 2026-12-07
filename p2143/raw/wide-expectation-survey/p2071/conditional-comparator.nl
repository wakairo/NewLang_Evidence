fn quota_ready(pending: usize) -> bool {
    let allowed = pending < usize(19);
    let retained = allowed;
    if (retained) { retained } else { retained }
}

fn main() -> unit {
    let pending = usize(7);
    let decision = quota_ready(pending);
    let selected = if (decision) { u8(164) } else { u8(53) };
    let observed = selected;
    let retained = pending;
    unit
}
