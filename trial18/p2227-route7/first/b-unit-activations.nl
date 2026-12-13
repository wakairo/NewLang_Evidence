struct ChannelCell { limit: u8, flags: u8 }

fn update_slot(slot: ref<write,u8>, next: u8) -> u8 {
    replace(slot, next)
}

fn refresh_channel(desired: u8, ignored: u8) -> unit {
    let original = ChannelCell{flags: u8(211), limit: u8(61)};
    loan_write(original@limit) { |permit| update_slot(permit, desired) };
    let current = original@limit;
    let sibling = original@flags;
    ignored;
    unit
}

fn main() -> unit {
    refresh_channel(u8(143), u8(17));
    refresh_channel(u8(19), u8(151));
    unit
}
