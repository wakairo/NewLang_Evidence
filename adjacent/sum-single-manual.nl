struct Dial { reading: u8, sibling: u8 }
sum Mode { Preset, Trim, Manual }

fn tune(writer: ref<write,u8>, mode: Mode, low: bool) -> Option<u8> {
    let observed = match mode {
        Preset => {
            let old = replace(writer, u8(51));
            Option<u8>::Some(old)
        },
        Trim => {
            let old = replace(writer, u8(63));
            Option<u8>::Some(u8(12))
        },
        Manual => {
            let old = replace(writer, u8(75));
            Option<u8>::Some(u8(13))
        },
    };
    observed
}

fn main() -> unit {
    let manual = Dial { reading: u8(23), sibling: u8(27) };
    let manual_value = loan_write(manual@reading) { |w| tune(w, Mode::Manual, true) };
    let manual_payload = match manual_value { Some(v) => { v }, None => { u8(1) } };
    assert(manual_payload == u8(13));
    assert(manual@reading == u8(75));
    assert(manual@sibling == u8(27));
    unit
}
