fn carry_verdict(input: bool) -> bool {
    let saved = input;
    return // The returned Copy follows.
        saved;
}

fn main() -> unit {
    let request = usize(12);
    let limit = usize(38);
    let verdict = request != limit;
    let lane = if (carry_verdict(verdict)) { usize(4097) } else { usize(73) };
    let delivered = lane;
    let retained = verdict;
    unit
}
