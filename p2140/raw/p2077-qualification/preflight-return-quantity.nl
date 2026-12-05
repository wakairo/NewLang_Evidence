fn main() -> unit {
    let extent = usize(36);
    let cursor = usize(21);
    let request = extent - cursor;
    let limit = usize(16);
    let lane = if (request >= limit) { usize(4097) } else { usize(73) };
    let delivered = lane;
    let retained_request = request;
    return unit;
}
