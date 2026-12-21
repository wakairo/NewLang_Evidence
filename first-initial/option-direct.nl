
fn sample(value: Option<u8>) -> u8 {
    match value {
        Some(payload) => { payload },
        None => { u8(47) },
    }
}

fn main() -> unit {
    let input = Option<u8>::Some(u8(23));
    let independent = Option<u8>::Some(u8(23));
    let seen = loan_read(input) { |r| read(r) };
    let old = loan_write(input) { |w| replace(w, Option<u8>::None) };
    let current = loan_read(input) { |r| read(r) };
    assert(sample(seen) == u8(23));
    assert(sample(old) == u8(23));
    assert(sample(current) == u8(47));
    assert(sample(independent) == u8(23));
    unit
}
