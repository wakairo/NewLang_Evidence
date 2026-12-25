struct Tray { room: usize, used: usize }

fn close_after(w: Tray, n: usize) -> Tray {
    let before = w@room;
    if (n <= before) {
        loan_write(w@room) { |r| store(r, usize(0)) };
        Tray { room: w@room, used: before - n }
    } else { w }
}

fn main() -> unit {
    let start = Tray { room: usize(8), used: usize(1) };
    let closed = close_after(start, usize(3));
    let kept = close_after(start, usize(9));
    assert(closed@room == usize(0));
    assert(closed@used == usize(5));
    assert(kept@room == usize(8));
    assert(kept@used == usize(1));
    assert(start@room == usize(8));
    unit
}
