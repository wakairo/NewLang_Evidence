struct Dial { rate: bool, marker: u8, serial: usize, tag: u8 }
struct Sample { previous: bool, current: bool, marker: u8, serial: usize, tag: u8 }

fn sample(choose: bool) -> Sample {
    let initial = usize(4) < usize(1);
    let incoming = usize(1) < usize(4);
    let dial = Dial { rate: initial, marker: u8(91), serial: usize(307), tag: u8(37) };
    let displaced = if (choose) {
        usize(1) < usize(4);
        loan_write(dial@rate) { |slot|
            replace(slot, incoming)
        }
    } else {
        dial@rate
    };
    Sample { previous: displaced, current: dial@rate, marker: dial@marker, serial: dial@serial, tag: dial@tag }
}

fn main() -> unit {
    let yes = usize(1) < usize(4);
    let no = usize(4) < usize(1);
    let changed = sample(yes);
    let kept = sample(no);
    changed;
    kept;
    unit
}
