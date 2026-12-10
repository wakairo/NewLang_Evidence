struct Dial { marker: u8, value: bool }
struct Sample { previous: bool, current: bool, marker: u8 }

fn sample(choose: bool) -> Sample {
    let initial = usize(4) < usize(1);
    let incoming = usize(1) < usize(4);
    let dial = Dial { marker: u8(91), value: initial };
    let displaced = if (choose) {
        loan_write(dial@value) { |slot|
            replace(slot, incoming)
        }
    } else {
        dial@value
    };
    Sample { previous: displaced, current: dial@value, marker: dial@marker }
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
