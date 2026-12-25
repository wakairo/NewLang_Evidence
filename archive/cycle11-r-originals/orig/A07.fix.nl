struct Tray { room: usize, used: usize }

fn shrink_then_take(w: Tray, cap: usize, n: usize) -> usize {
    if (n <= w@room) {
        let left = w@room - n;
        loan_write(w@room) { |r| store(r, cap) };
        left
    } else { usize(88) }
}

fn main() -> unit {
    let w = Tray { room: usize(9), used: usize(0) };
    let lost = shrink_then_take(w, usize(2), usize(3));
    unit
}
