struct Tray { room: usize, used: usize }

fn shrink_then_take(w: Tray, cap: usize, n: usize) -> usize {
    if (n <= w@room) {
        loan_write(w@room) { |r| store(r, cap) };
        if (n <= w@room) { w@room - n } else { usize(77) }
    } else { usize(88) }
}

fn main() -> unit {
    let w = Tray { room: usize(9), used: usize(0) };
    let fits = shrink_then_take(w, usize(5), usize(3));
    let lost = shrink_then_take(w, usize(2), usize(3));
    let over = shrink_then_take(w, usize(20), usize(10));
    assert(fits == usize(2));
    assert(lost == usize(77));
    assert(over == usize(88));
    unit
}
