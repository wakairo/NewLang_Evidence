fn main() -> unit {
    let request = usize(12);
    let limit = usize(38);
    let verdict = request > limit;
    let copied = verdict;
    let lane = if (copied) { usize(4097) } else { usize(73) };
    let delivered = lane;
    unit
}
