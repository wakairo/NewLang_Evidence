struct ChannelCell { limit: u8, flags: u8 }

fn update_copy(first: ChannelCell, next: u8, second: ChannelCell) -> ChannelCell {
    let old = loan_write(first@limit) { |p| let prior = replace(p, next); prior };
    let current = first@limit;
    let intact = second@limit;
    let sibling = first@flags;
    ChannelCell{limit: current, flags: old}
}

fn main() -> unit {
    let original = ChannelCell{flags: u8(211), limit: u8(61)};
    let delivered = update_copy(original, u8(143), original);
    let old = delivered@flags;
    let current = delivered@limit;
    let intact = original@limit;
    let neighbor = original@flags;
    unit
}
