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
            Option<u8>::None
        },
    };
    observed
}

fn payload(input: Option<u8>) -> u8 {
    match input { Some(value) => { value }, None => { u8(1) } }
}

fn main() -> unit {
    let preset = Dial { reading: u8(23), sibling: u8(27) };
    let preset_value = loan_write(preset@reading) { |w| tune(w, Mode::Preset, true) };
    assert(preset@reading == u8(51));
    assert(preset@sibling == u8(27));
    let trim = Dial { reading: u8(23), sibling: u8(27) };
    let trim_value = loan_write(trim@reading) { |w| tune(w, Mode::Trim, true) };
    assert(trim@reading == u8(63));
    assert(trim@sibling == u8(27));
    let manual = Dial { reading: u8(23), sibling: u8(27) };
    let manual_value = loan_write(manual@reading) { |w| tune(w, Mode::Manual, true) };
    assert(manual@reading == u8(75));
    assert(manual@sibling == u8(27));
    let preset_payload = payload(preset_value);
    assert(preset_payload == u8(23));
    let trim_payload = payload(trim_value);
    assert(trim_payload == u8(12));
    let manual_payload = payload(manual_value);
    assert(manual_payload == u8(1));
    unit
}
