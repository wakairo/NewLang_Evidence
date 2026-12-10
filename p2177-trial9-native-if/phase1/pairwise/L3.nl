struct Dial { marker: u8, serial: usize, tag: u8, value: u8 }
struct Sample { previous: u8, current: u8, marker: u8, serial: usize, tag: u8 }

fn sample(choose: bool) -> Sample {
    let initial = u8(12);
    let incoming = u8(67);
    let dial = Dial { marker: u8(91), serial: usize(307), tag: u8(37), value: initial };
    let displaced = if (choose) {
        loan_write(dial@value) { |slot|
            usize(1) < usize(4);
            replace(slot, incoming)
        }
    } else {
        dial@value
    };
    Sample { previous: displaced, current: dial@value, marker: dial@marker, serial: dial@serial, tag: dial@tag }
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
