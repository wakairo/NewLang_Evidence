struct Frame { length: usize, flags: u8 }

fn set_length(slot: ref<write,usize>, marker: u8, next: usize) -> usize {
    marker;
    let old = replace(slot, next);
    return old;
}

fn prepare(copy: Frame, marker: u8, count: usize, keep: Frame) -> Frame {
    let old = loan_write(copy@length) { |slot| set_length(slot, marker, count) };
    let next = copy@length;
    let other = keep@length;
    let flag = keep@flags;
    Frame{flags: flag, length: old}
}
fn main() -> unit {
    let original = Frame{flags: u8(211), length: usize(300)};
    let delivered = prepare(original, u8(27), usize(513), original);
    let old = delivered@length;
    let intact = original@length;
    let flag = delivered@flags;
    unit
}
