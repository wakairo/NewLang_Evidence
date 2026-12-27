fn put(have: i64, amount: i64) -> i64 {
    if (amount <= i64(0) || amount > i64(1000000)) { return i64(0); } else { unit };
    if (have > i64(1000000000000)) { return i64(0); } else { unit };
    have + amount
}
fn main() -> unit { unit }
