fn extract(input: ref<read,Option<u8>>) -> Option<u8> { read(input) }
fn main() -> unit {
    let option = Option<u8>::Some(u8(17));
    let result = loan_read(option) { |r| extract(r) };
    let unwrapped = match result {
        Some(payload) => { payload },
        None => { u8(0) },
    };
    assert(unwrapped == u8(17));
    unit
}
