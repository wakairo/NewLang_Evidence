struct Dial { rate: u8 }
struct Sample { previous: u8, current: u8 }

fn sample(choose: bool) -> Sample {
    let initial = u8(12);
    let incoming = u8(67);
    let dial = Dial { rate: initial };
    let displaced = if (choose) {
        loan_write(dial@rate) { |slot|
            replace(slot, incoming)
        }
    } else {
        dial@rate
    };
    Sample { previous: displaced, current: dial@rate }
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
