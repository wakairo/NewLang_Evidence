struct S { on: bool, n: u32 }
fn step(r: ref<write,S>, enable: bool) -> unit {
    if (enable) { unit } else { store(r@n, u32(0)); unit }
}
fn get(r: ref<read,S>) -> u32 { read(r@n) }
fn main() -> unit {
    let v = S { on: true, n: u32(5) };
    loan_write(v) { |r| step(r, false) };
    let x = loan_read(v) { |r| get(r) };
    assert(x == u32(0));
    unit
}
