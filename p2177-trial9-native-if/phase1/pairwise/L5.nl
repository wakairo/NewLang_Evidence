struct Dial { rate: usize, marker: u8 }
struct Sample { previous: usize, current: usize, marker: u8 }

fn sample(choose: bool) -> Sample {
    let initial = usize(513);
    let incoming = usize(701);
    let dial = Dial { rate: initial, marker: u8(91) };
    let displaced = if (choose) {
        loan_write(dial@rate) { |slot|
            usize(1) < usize(4);
            replace(slot, incoming)
        }
    } else {
        dial@rate
    };
    Sample { previous: displaced, current: dial@rate, marker: dial@marker }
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
