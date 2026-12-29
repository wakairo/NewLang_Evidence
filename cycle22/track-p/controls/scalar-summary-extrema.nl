struct Facts { min: i64, neg: i32, max: u64, small: u8, ready: bool }
fn min() -> i64 { i64(-9223372036854775808) }
fn neg() -> i32 { i32(-37) }
fn max() -> u64 { u64(18446744073709551615) }
fn small() -> u8 { u8(255) }
fn ready() -> bool { true }
fn facts() -> Facts {
    Facts { min: min(), neg: neg(), max: max(), small: small(), ready: ready() }
}
fn main() -> unit {
    let got = facts();
    assert(got@min == i64(-9223372036854775808));
    assert(got@neg == i32(-37));
    assert(got@max == u64(18446744073709551615));
    assert(got@small == u8(255));
    let is_ready = got@ready;
    assert(is_ready);
    unit
}
