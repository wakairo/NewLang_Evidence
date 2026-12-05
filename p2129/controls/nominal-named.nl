struct Sample<Count> { mark: u8, count: Count }

fn main() -> unit {
    let available_count = usize(769);
    let summary = Sample<usize>{mark: u8(19), count: available_count};
    let Sample<usize>{mark, count} = summary;
    let copy_mark = mark;
    let copy_count = count;
    unit
}
