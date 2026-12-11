fn carry_verdict(input: bool) -> bool {
    let saved = input;
    return // The returned Copy follows.
        saved;
}

fn main() -> unit {
    let extent = usize(36);
    let cursor = usize(21);
    let request = extent - cursor;
    let limit = usize(16);
    let verdict = request >= limit;
    let lane = if (carry_verdict(verdict)) { u8(173) } else { u8(48) };
    let delivered = lane;
    let retained_request = request;
    let retained = verdict;
    unit
}
