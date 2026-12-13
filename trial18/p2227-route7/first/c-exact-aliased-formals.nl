struct ChannelCell { limit: u8, flags: u8 }

fn update_twice(first: ref<write,u8>, next: u8, second: ref<write,u8>, later: u8) -> u8 {
    let one = replace(first, next);
    let two = replace(second, later);
    return two;
}

fn main() -> unit {
    let original = ChannelCell{flags: u8(211), limit: u8(61)};
    let old = loan_write(original@limit) { |same| update_twice(same, u8(143), same, u8(19)) };
    let current = original@limit;
    let sibling = original@flags;
    let received = old;
    unit
}
