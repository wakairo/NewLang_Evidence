struct Receipt<T> { mark: u8, count: T }

fn main() -> unit {
    let record = Receipt<usize>{mark: u8(21), count: usize(1097)};
    let Receipt<usize>{mark, count} = record;
    let tag = mark;
    let for_log = count;
    let for_budget = count;
    unit
}
