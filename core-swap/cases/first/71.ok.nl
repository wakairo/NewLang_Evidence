struct Fold { last_width: usize }
// kind: 0 a character, 8 backspace, 9 tab, 13 return
fn adjust_column(s: ref<write,Fold>, column: usize, kind: u8, width: usize) -> usize {
    if (column > usize(9223372036854775807)) { return column; } else { unit };
    if (width > usize(2)) { return column; } else { unit };
    if (kind == u8(8)) {
        let w = read(s@last_width);
        return if (w < column) { column - w } else { usize(0) };
    } else { unit };
    if (kind == u8(13)) { return usize(0); } else { unit };
    if (kind == u8(9)) {
        store(s@last_width, usize(1));
        let past = column % usize(8);
        let step = usize(8) - past;
        return column + step;
    } else { unit };
    store(s@last_width, width);
    column + width
}
fn main() -> unit {
    let s = Fold { last_width: usize(0) };
    let r = loan_write(s) { |p| adjust_column(p, usize(0), u8(9), usize(0)) };
    unit
}
