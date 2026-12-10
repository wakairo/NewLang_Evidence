fn sample(choose: bool) -> Sample {
    let initial = usize(513);
    let incoming = usize(701);
    let dial = Dial { tag: u8(37), serial: usize(307), marker: u8(91), mode: initial };
    let displaced = if (choose) {
        loan_write(dial@mode) { |slot|
            replace(slot, incoming)
        }
    } else {
        dial@mode
    };
    Sample { previous: displaced, current: dial@mode, marker: dial@marker, serial: dial@serial, tag: dial@tag }
}

struct Dial { mode: usize, marker: u8, serial: usize, tag: u8 }
struct Sample { previous: usize, current: usize, marker: u8, serial: usize, tag: u8 }

fn main() -> unit {
    let yes = usize(1) < usize(4);
    let no = usize(4) < usize(1);
    let changed = sample(yes);
    let kept = sample(no);
    changed;
    kept;
    unit
}
