struct S { last: usize }
fn step(s: ref<write,S>, column: usize, c: u8) -> usize {
    if (column > usize(1000000)) { return column; } else { unit };
    if (c == u8(8)) {
        let w = read(s@last);
        if (w < column) { column - w } else { usize(0) }
    } else {
        if (c == u8(9)) {
            store(s@last, usize(1));
            let r = column % usize(8);
            let d = usize(8) - r;
            column + d
        } else { store(s@last, usize(1)); column + usize(1) }
    }
}
fn main() -> unit { unit }
