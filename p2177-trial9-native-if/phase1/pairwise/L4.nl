struct Dial { value: usize }
struct Sample { previous: usize, current: usize }

fn sample(choose: bool) -> Sample {
    let initial = usize(513);
    let incoming = usize(701);
    let dial = Dial { value: initial };
    let displaced = if (choose) {
        usize(1) < usize(4);
        loan_write(dial@value) { |slot|
            replace(slot, incoming)
        }
    } else {
        dial@value
    };
    Sample { previous: displaced, current: dial@value }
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
