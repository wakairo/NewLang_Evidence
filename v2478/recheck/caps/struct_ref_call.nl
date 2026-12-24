struct S { on: bool, n: u32 }
fn clear(r: ref<write,S>) -> unit { store(r@n, u32(0)) }
fn step(r: ref<write,S>, enable: bool) -> unit {
    if (enable) { unit } else { store(r@on, false); clear(r) }
}
fn main() -> unit {
    let v = S { on: true, n: u32(5) };
    loan_write(v) { |r| step(r, false) };
    let x = v@n;
    assert(x == u32(0));
    unit
}
