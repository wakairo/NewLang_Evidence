sum Pos { At(usize), Missing, }
fn find(s: span<read,u8>, c: u8) -> Pos {
    loop (i = usize(0)) {
        if (i < len(s)) {
            if (read(element(s, i)) == c) { return Pos::At(i); } else { unit };
            continue(i + usize(1));
        } else { break unit; }
    };
    Pos::Missing
}
