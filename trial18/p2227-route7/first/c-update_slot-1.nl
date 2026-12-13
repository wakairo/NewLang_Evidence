struct ChannelCell { limit: u8, flags: u8 }

fn update_slot(slot: ref<write,u8>, next: u8) -> u8 {
    replace(slot, next)
}

fn refresh_channel(desired: u8, alternate: u8) -> u8 {
    let original = ChannelCell{flags: u8(211), limit: u8(61)};
    let prior = loan_write(original@limit) { |permit|
        let displaced = update_slot(permit, desired);
        displaced
    };
    let another = loan_write(original@flags) { |second|
        let previous = update_slot(second, alternate);
        previous
    };
    let current = original@limit;
    let nearby = original@flags;
    return another;
}

fn main() -> unit {
    let incoming = u8(143);
    let delivered = refresh_channel(incoming, u8(19));
    let reported = delivered;
    return unit;
}
