// The last readings of a sensor, in a ring.


unchecked extern(c) fn sensor_read() -> u16;

fn put(cells: span<write,u16>, at: usize, value: u16) -> unit {
    let n = len(cells);
    assert(at < n);
    store(element(cells, at), value)
}
fn after(at: usize, n: usize) -> usize {
    if (at < n && n - at > usize(1)) { at + usize(1) } else { usize(0) }
}
fn fill(cells: span<write,u16>, rounds: usize) -> usize {
    loop (i = usize(0), at = usize(0)) {
        if (i >= rounds) { return at; } else { unit };
        put(cells, at, sensor_read());
        continue(i + usize(1), after(at, len(cells)));
    }
}
fn low_byte(value: usize) -> u8 { u8(value % usize(256)) }
export(c) fn sample(nonnull out: span<write,u16>, rounds: usize) -> u8 {
    if (len(out) == usize(0)) { return u8(0); } else { unit };
    let at = fill(out, rounds);
    low_byte(at)
}
