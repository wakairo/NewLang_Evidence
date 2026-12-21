sum Mode { Preset(u8), Trim }
fn extract(input: ref<read,Mode>) -> Mode { read(input) }
fn main() -> unit {
    let v = Mode::Preset(u8(13));
    let result = loan_read(v) { |r| extract(r) };
    let x = match result { Preset(payload) => { payload }, Trim => { u8(0) }, };
    assert(x == u8(13));
    unit
}
