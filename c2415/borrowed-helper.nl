sum Signal { Idle, Reading(u8) }

fn observe(readable: ref<read,Signal>) -> u8 {
    match readable {
        Idle => { u8(0) },
        Reading(payload) => { read(payload) },
    }
}

fn main() -> unit {
    let signal = Signal::Reading(u8(23));
    let actual = loan_read(signal) { |readable| observe(readable) };
    assert(actual == u8(23));
    unit
}
