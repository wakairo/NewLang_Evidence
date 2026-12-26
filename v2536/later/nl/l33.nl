// xmlParseTryOrFinish の見分け。3つの版で同じ。0 足りない、1 本文、2 終わりのタグ、3 PI、4 コメント、5 CDATA、6 DOCTYPE、7 開始のタグ
fn at(s: span<read,u8>, i: usize, c: u8) -> bool { if (i < len(s)) { read(element(s, i)) == c } else { false } }
fn word(s: span<read,u8>, w: span<read,u8>) -> bool {
    loop (i = usize(0)) { if (i < len(w)) { assert(i < usize(100)); if (at(s, i + usize(2), read(element(w, i)))) { continue(i + usize(1)); } else { return false; } } else { return true; } }
}
export(c) fn next_kind(nonnull s: span<read,u8>, terminate: bool, misc: bool) -> u8 {
    let n = len(s);
    if (n < usize(1)) { return u8(0); } else { unit };
    if (at(s, usize(0), u8(60))) { unit } else { return u8(1); };
    if (n < usize(2)) { if (terminate) { return u8(7); } else { return u8(0); } } else { unit };
    if (at(s, usize(1), u8(47))) { if (misc) { return u8(7); } else { return u8(2); } } else { unit };
    if (at(s, usize(1), u8(63))) { return u8(3); } else { unit };
    if (at(s, usize(1), u8(33))) { unit } else { return u8(7); };
    if (n < usize(3)) { if (terminate) { return u8(7); } else { return u8(0); } } else { unit };
    if (at(s, usize(2), u8(45))) {
        if (n < usize(4)) { if (terminate) { return u8(7); } else { return u8(0); } } else { unit };
        if (at(s, usize(3), u8(45))) { return u8(4); } else { return u8(7); }
    } else { unit };
    if (misc) { unit } else { if (at(s, usize(2), u8(91))) { unit } else { return u8(7); } };
    if (n < usize(9)) { if (terminate) { return u8(7); } else { return u8(0); } } else { unit };
    if (misc) {
        let d = Array<u8,7>{u8(68), u8(79), u8(67), u8(84), u8(89), u8(80), u8(69)};
        if (loan_read(d) { |w| word(s, array_span(w)) }) { u8(6) } else { u8(7) }
    } else {
        let c = Array<u8,7>{u8(91), u8(67), u8(68), u8(65), u8(84), u8(65), u8(91)};
        if (loan_read(c) { |w| word(s, array_span(w)) }) { u8(5) } else { u8(7) }
    }
}
