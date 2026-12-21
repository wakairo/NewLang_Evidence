struct Reading { value: u8, marker: u8 }
struct Dial { reading: u8, sibling: u8 }
sum Mode { Preset, Trim, Manual }

fn tune(writer: ref<write,u8>, mode: Mode, low: bool) -> Reading {
    let observed = match mode {
        Preset => {
            let old = replace(writer, u8(51));
            Reading { value: old, marker: u8(8) }
        },
        Trim => {
            let old = replace(writer, u8(63));
            Reading { value: u8(12), marker: u8(8) }
        },
        Manual => {
            let old = replace(writer, u8(75));
            Reading { value: u8(13), marker: u8(8) }
        },
    };
    observed
}

fn main() -> unit {
    let preset = Dial { reading: u8(23), sibling: u8(27) };
    let preset_value = loan_write(preset@reading) { |w| tune(w, Mode::Preset, true) };
    assert(preset_value@value == u8(23));
    assert(preset_value@marker == u8(8));
    assert(preset@reading == u8(51));
    assert(preset@sibling == u8(27));
    let trim = Dial { reading: u8(23), sibling: u8(27) };
    let trim_value = loan_write(trim@reading) { |w| tune(w, Mode::Trim, true) };
    assert(trim_value@value == u8(12));
    assert(trim_value@marker == u8(8));
    assert(trim@reading == u8(63));
    assert(trim@sibling == u8(27));
    let manual = Dial { reading: u8(23), sibling: u8(27) };
    let manual_value = loan_write(manual@reading) { |w| tune(w, Mode::Manual, true) };
    assert(manual_value@value == u8(13));
    assert(manual_value@marker == u8(8));
    assert(manual@reading == u8(75));
    assert(manual@sibling == u8(27));
    unit
}
