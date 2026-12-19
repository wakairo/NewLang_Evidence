fn count(stop: u16) -> u16 {
    loop (i = u16(0)) {
        if (i == stop) {
            return i;
        } else {
            if (i < u16(3)) {
                continue(i + u16(1));
            } else {
                break i;
            }
        }
    }
}
fn main() -> unit {
    assert(count(u16(1)) == u16(1));
    assert(count(u16(5)) == u16(3));
    unit
}
