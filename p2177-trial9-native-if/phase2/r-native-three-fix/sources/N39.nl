struct Cell { live: u8, spare: u8 }
struct Report { answer: u8, exit_tag: u8, current: u8, neighbor: u8, saved: u8 }
struct Outer { report: Report, original: Cell }
fn action(cell: Cell, choose: bool) -> Report {
    let saved = cell;
    let selected = if (choose) {
        loan_write(cell@live) { |w| replace(w, u8(61)) };
        return Report { answer: cell@live, exit_tag: u8(1), current: cell@live, neighbor: cell@spare, saved: saved@live };
    } else {
        loan_write(cell@live) { |w| replace(w, u8(42)) };
        usize(513)
    };
    let converted = if (selected == usize(513)) { u8(29) } else { u8(33) };
    loan_write(cell@live) { |w| replace(w, u8(77)) };
    Report { answer: converted, exit_tag: u8(2), current: cell@live, neighbor: cell@spare, saved: saved@live }
}
fn r9witness(choose: bool) -> Outer {
    let original = Cell { live: u8(12), spare: u8(94) };
    let report = action(original, choose);
    Outer { report: report, original: original }
}
fn main() -> unit {
    let yes = usize(2) < usize(9);
    let no = usize(9) < usize(2);
    r9witness(yes);
    r9witness(no);
    r9witness(yes);
    unit
}
