struct Tray { room: usize, used: usize }

fn place(w: Tray, n: usize) -> Tray {
    if (n <= w@room) {
        if (w@used < usize(1000)) {
            if (n < usize(1000)) {
                Tray { room: w@room - n, used: w@used + n }
            } else { w }
        } else { w }
    } else { w }
}

fn main() -> unit {
    let start = Tray { room: usize(10), used: usize(5) };
    let one = place(start, usize(4));
    let two = place(one, usize(7));
    let all = place(one, usize(6));
    assert(one@room == usize(6));
    assert(one@used == usize(9));
    assert(two@room == usize(6));
    assert(two@used == usize(9));
    assert(all@room == usize(0));
    assert(all@used == usize(15));
    unit
}
