struct Frame { mode: u8, field1: usize, field2: u8, field3: usize, field4: u8, field5: usize, field6: u8, field7: usize, field8: u8, field9: usize, field10: u8, field11: usize, field12: u8, field13: usize, field14: u8, field15: usize, field16: u8 }
struct Receipt { old: u8, frame: Frame }
fn examine(take: bool) -> Receipt {
    let frame = Frame { field16: u8(66), field15: usize(65), field14: u8(64), field13: usize(63), field12: u8(62), field11: usize(61), field10: u8(60), field9: usize(59), field8: u8(58), field7: usize(57), field6: u8(56), field5: usize(55), field4: u8(54), field3: usize(53), field2: u8(52), field1: usize(51), mode: u8(41) };
    let old = if (take) {
        loan_write(frame@mode) { |writer| replace(writer, u8(143)) }
    } else { frame@mode };
    Receipt { old: old, frame: frame }
}
fn main() -> unit {
    let yes = examine(usize(1) < usize(2));
    let no = examine(usize(2) < usize(1));
    yes; no; unit
}
