struct Cell { count: usize, marker: u8 }
struct Report { selected: bool, current: usize, neighbor: u8 }
struct Wrapper { member: bool }
fn r9witness(choose: bool) -> Report {
    let cell = Cell { count: usize(15), marker: u8(87) };
    let wrapper = Wrapper { member: if (choose) {
        loan_write(cell@count) { |w| replace(w, usize(39)) };
        usize(2) == usize(5)
    } else {
        loan_write(cell@count) { |w| replace(w, usize(58)) };
        usize(4) == usize(4)
    } };
    let selected = wrapper@member;
    Report { selected: selected, current: cell@count, neighbor: cell@marker }
}
fn main() -> unit {
    let yes = usize(2) < usize(9);
    let no = usize(9) < usize(2);
    r9witness(yes);
    r9witness(no);
    r9witness(yes);
    unit
}
