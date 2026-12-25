struct Tray { room: usize, used: usize }

fn rounds(first: Tray, n: usize) -> Tray {
    loop (w = first) {
        let Tray { room, used } = w;
        if (used < usize(50)) {
            if (n <= room) {
                continue(Tray { room: room - n, used: used + usize(1) });
            } else { break w; }
        } else { break w; }
    }
}

fn main() -> unit {
    let start = Tray { room: usize(11), used: usize(0) };
    let some = rounds(start, usize(4));
    let none = rounds(start, usize(12));
    let exact = rounds(start, usize(11));
    let capped = rounds(start, usize(0));
    assert(some@room == usize(3));
    assert(some@used == usize(2));
    assert(none@room == usize(11));
    assert(none@used == usize(0));
    assert(exact@room == usize(0));
    assert(exact@used == usize(1));
    assert(capped@room == usize(11));
    assert(capped@used == usize(50));
    unit
}
