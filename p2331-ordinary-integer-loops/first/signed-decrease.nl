fn descend(start: i64) -> i64 {
    loop (i = start) {
        if (i > i64(-3)) {
            continue(i - i64(1));
        } else {
            break i;
        }
    }
}
fn main() -> unit {
    assert(descend(i64(3)) == i64(-3));
    assert(descend(i64(-5)) == i64(-5));
    unit
}
