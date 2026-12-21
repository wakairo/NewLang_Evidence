sum Mode { Preset(u8), Trim }
fn main() -> unit {
    let mode = Mode::Preset(u8(13));
    let actual = loan_read(mode) { |r| read(r) };
    let decoded = match actual {
        Preset(payload) => { payload },
        Trim => { u8(0) },
    };
    assert(decoded == u8(13));
    let option = Option<u8>::Some(u8(17));
    let optional = loan_read(option) { |r| read(r) };
    let unwrapped = match optional {
        Some(payload) => { payload },
        None => { u8(0) },
    };
    assert(unwrapped == u8(17));
    let array = Array<u8,3>{u8(25), u8(39), u8(51)};
    let first = loan_read(array) { |r| read(element(array_span(r), usize(0))) };
    assert(first == u8(25));
    unit
}
