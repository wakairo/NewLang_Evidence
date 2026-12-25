struct Tray { room: usize, used: usize }

fn twice(w: Tray, n: usize) -> usize {
    if (n <= w@room) {
        loop (i = usize(0)) {
            if (i < usize(2)) {
                if (n <= w@room) {
                    let left = w@room - n;
                    loan_write(w@room) { |r| store(r, left) };
                    continue(i + usize(1));
                } else { break w@room; }
            } else { break w@room; }
        }
    } else { usize(88) }
}

fn main() -> unit {
    let w = Tray { room: usize(5), used: usize(0) };
    let lost = twice(w, usize(4));
    unit
}
