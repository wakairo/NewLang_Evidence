struct Sample<Count> { mark: u8, count: Count }

fn main() -> unit {
    let summary = Sample<usize>{mark: u8(19), count: usize(769)};
    let Sample<usize>{mark, count} = summary;
    let copy_mark = mark;
    let copy_count = count;
    unit
}
