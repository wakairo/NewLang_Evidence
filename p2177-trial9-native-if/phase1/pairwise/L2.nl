fn sample(choose: bool) -> Sample {
    let initial = u8(12);
    let incoming = u8(67);
    let dial = Dial { marker: u8(91), mode: initial };
    let displaced = if (choose) {
        usize(1) < usize(4);
        loan_write(dial@mode) { |slot|
            replace(slot, incoming)
        }
    } else {
        dial@mode
    };
    Sample { previous: displaced, current: dial@mode, marker: dial@marker }
}

struct Dial { mode: u8, marker: u8 }
struct Sample { previous: u8, current: u8, marker: u8 }

fn main() -> unit {
    let yes = usize(1) < usize(4);
    let no = usize(4) < usize(1);
    let changed = sample(yes);
    let kept = sample(no);
    changed;
    kept;
    unit
}
