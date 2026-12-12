struct ChannelCell { limit: u8, flags: u8 }

fn update_slot(slot: ref<write,u8>, next: u8) -> u8 {
    replace(slot, next)
}

fn refresh_channel() -> u8 {
    let calibration = ChannelCell{flags: u8(211), limit: u8(61)};
    let next = u8(143);
    let earlier = loan_write(calibration@limit) { |permit|
        let displaced = update_slot(permit, next);
        displaced
    };
    let current = calibration@limit;
    let nearby = calibration@flags;
    let result = earlier;
    result
}

fn main() -> unit {
    let delivered = refresh_channel();
    let reported = delivered;
    return unit;
}
