fn sample(choose: bool) -> Sample {
    let initial = usize(4) < usize(1);
    let incoming = usize(1) < usize(4);
    let dial = Dial { mode: initial };
    let displaced = if (choose) {
        loan_write(dial@mode) { |slot|
            usize(1) < usize(4);
            replace(slot, incoming)
        }
    } else {
        dial@mode
    };
    Sample { previous: displaced, current: dial@mode }
}

struct Dial { mode: bool }
struct Sample { previous: bool, current: bool }

fn main() -> unit {
    let yes = usize(1) < usize(4);
    let no = usize(4) < usize(1);
    let changed = sample(yes);
    let kept = sample(no);
    changed;
    kept;
    unit
}
