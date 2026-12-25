struct Tray { room: usize, used: usize }

fn maybe_shrink(w: Tray, cut: bool, n: usize) -> usize {
    if (n <= w@room) {
        if (cut) {
            loan_write(w@room) { |r| store(r, usize(1)) };
        } else {
        };
        if (n <= w@room) { w@room - n } else { usize(77) }
    } else { usize(88) }
}

fn main() -> unit {
    let w = Tray { room: usize(9), used: usize(0) };
    let whole = maybe_shrink(w, false, usize(3));
    let lost = maybe_shrink(w, true, usize(3));
    unit
}
