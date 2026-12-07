fn keep(value: u8) -> u8 { value }
fn take(value: u8, other: u8) -> u8 {
    let copied = value;
    copied
}

fn main() -> unit {
    let small = take(if (usize(4) < usize(7)) {
        let good = keep(u8(19));
        good
    } else {
        keep(u8(71))
    }, keep(u8(83)));
    let large = take(if (usize(40) < usize(7)) {
        let good = keep(u8(19));
        good
    } else {
        keep(u8(71))
    }, keep(u8(83)));
    let first_copy = small;
    let second_copy = large;
}
