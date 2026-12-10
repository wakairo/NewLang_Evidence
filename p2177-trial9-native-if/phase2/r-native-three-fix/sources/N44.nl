struct Cell { live: u8, neighbor: u8 }
struct Report { old: u8, current: u8, neighbor: u8 }
fn action(slot: ref<write,u8>, choose: bool) -> u8 {
    if (choose) {
        replace(slot, u8(31));
        return u8(31);
    } else {
        replace(slot, u8(47));
        return u8(47);
    }
}
fn r9witness(choose: bool) -> Report {
    let cell = Cell { live: u8(11), neighbor: u8(91) };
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
