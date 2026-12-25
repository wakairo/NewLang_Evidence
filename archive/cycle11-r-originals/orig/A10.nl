struct Tray { room: usize, used: usize }

fn stale(w: Tray, cap: usize, n: usize) -> usize {
    let Tray { room, used } = w;
    loan_write(w@room) { |r| store(r, cap) };
    if (n <= room) { w@room - n } else { used }
}

fn main() -> unit {
    let w = Tray { room: usize(9), used: usize(0) };
    let lost = stale(w, usize(2), usize(3));
    unit
}
