struct Meter { level: u8, limit: u8, alarms: u8 }
fn run(level: u8, limit: u8) -> u8 {
    let m = Meter { level: level, limit: limit, alarms: u8(0) };
    let r = loan_write(m) { |w|
        if (read(w@level) < u8(200)) {
            store(w@alarms, u8(3));
            store(w@limit, u8(255));
            store(w@level, read(w@level) + u8(55));
            read(w@level)
        } else { read(w@limit) }
    };
    let more = m@alarms % u8(4);
    if (r < u8(250)) { r + more } else { r }
}
fn main() -> unit {
    let a = run(u8(10), u8(1));
    assert(a == u8(68));
    let b = run(u8(199), u8(1));
    assert(b == u8(254));
    let c = run(u8(200), u8(9));
    assert(c == u8(9));
}
