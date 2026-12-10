struct Cell { counter: usize, neighbor: u8 }
struct Report { selected: u8, current: usize, neighbor: u8 }
fn condition(slot: ref<write,usize>, choose: bool) -> bool {
    let old = replace(slot, usize(73));
    if (old < usize(50)) {
        replace(slot, usize(71));
    } else {
        replace(slot, usize(92));
    };
    choose
}
fn r9witness(choose: bool) -> Report {
    let cell = Cell { counter: usize(11), neighbor: u8(91) };
    let selected = if (loan_write(cell@counter) { |w| condition(w, choose) }) {
        u8(41)
    } else {
        u8(59)
    };
    Report { selected: selected, current: cell@counter, neighbor: cell@neighbor }
}
fn main() -> unit {
    let yes = usize(2) < usize(9);
    let no = usize(9) < usize(2);
    r9witness(yes);
    r9witness(no);
    r9witness(yes);
    unit
}
