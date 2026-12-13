struct ChannelCell { limit: u8, flags: u8 }

fn update_slot(slot: ref<write,u8>, next: u8) -> u8 {
    replace(slot, next)
}

fn refresh_channel(short: bool, desired: u8) -> u8 {
    let original = ChannelCell{flags: u8(211), limit: u8(61)};
    let prior = if (short) {
        { return u8(229); }
    } else {
        { loan_write(original@limit) { |p| let old = update_slot(p, desired); old } }
    };
    let current = original@limit;
    let sibling = original@flags;
    let used = prior;
    used
}
fn main() -> unit {
    let short = usize(8) < usize(3);
    let delivered = refresh_channel(short, u8(143));
    let result = delivered;
    unit
}
