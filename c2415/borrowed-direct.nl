sum Signal { Idle, Reading(u8) }

fn main() -> unit {
    let signal = Signal::Reading(u8(23));
    let actual = loan_read(signal) { |readable|
        match readable {
            Idle => { u8(0) },
            Reading(payload) => { read(payload) },
        }
    };
    assert(actual == u8(23));
    unit
}
