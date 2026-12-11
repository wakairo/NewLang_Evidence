fn trim(value: usize, spare: usize) -> usize {
    value % usize(13)
}

fn settle(inflow: usize) -> usize {
    let available = inflow;
    let result = if (available < usize(100)) {
        trim(available / usize(3), available)
    } else {
        let carried = available;
        trim(carried, available)
    };
    result
}

fn main() -> unit {
    let lower = settle(usize(86));
    let higher = settle(usize(115));
    unit
}
