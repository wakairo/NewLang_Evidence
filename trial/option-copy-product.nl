struct Reading { value: u8, marker: u16 }

fn sample(value: Option<Reading>) -> u8 {
    match value {
        Some(payload) => { payload@value },
        None => { u8(47) },
    }
}

fn observe(input: ref<read,Option<Reading>>) -> Option<Reading> { read(input) }
fn revise(output: ref<write,Option<Reading>>, value: Option<Reading>) -> Option<Reading> { replace(output, value) }

fn main() -> unit {
    let input = Option<Reading>::Some(Reading { value: u8(23), marker: u16(500) });
    let independent = Option<Reading>::Some(Reading { value: u8(23), marker: u16(500) });
    let seen = loan_read(input) { |r| observe(r) };
    let old = loan_write(input) { |w| revise(w, Option<Reading>::None) };
    let current = loan_read(input) { |r| observe(r) };
    let seen_value = sample(seen);
    let old_value = sample(old);
    let current_value = sample(current);
    let independent_value = sample(independent);
    assert(seen_value == u8(23));
    assert(old_value == u8(23));
    assert(current_value == u8(47));
    assert(independent_value == u8(23));
    unit
}
