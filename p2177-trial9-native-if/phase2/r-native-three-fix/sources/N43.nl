struct Cell { live: usize, neighbor: u8 }
struct Report { old: usize, current: usize, neighbor: u8 }
fn action(slot: ref<write,usize>, choose: bool) -> usize {
    let selected = if (choose) {
        replace(slot, usize(316))
    } else {
        return replace(slot, usize(492));
    };
    replace(slot, usize(701));
    selected
}
fn r9witness(choose: bool) -> Report {
    let cell = Cell { live: usize(101), neighbor: u8(91) };
    let received = loan_write(cell@live) { |w| action(w, choose) };
    received;
    Report { old: received, current: cell@live, neighbor: cell@neighbor }
}
fn main() -> unit {
    let yes = usize(2) < usize(9);
    let no = usize(9) < usize(2);
    r9witness(yes);
    r9witness(no);
    r9witness(yes);
    unit
}
