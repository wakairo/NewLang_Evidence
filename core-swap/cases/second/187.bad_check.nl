struct Pending { used: usize, column: usize }
fn blank(s: ref<write,Pending>, buf: span<write,u8>, ch: span<read,u8>, width: usize, next_tab: usize, prev_blank: bool) -> u8 {
    let before = read(s@column);
    if (before > usize(9223372036854775807)) { return u8(2); } else { unit };
    if (width > usize(2)) { return u8(2); } else { unit };
    let column = before + width;
    store(s@column, column);
    if (prev_blank) { if (column == next_tab) { return u8(1); } else { unit } } else { unit };
    let used = read(s@used);
    if (used > len(buf)) { return u8(3); } else { unit };
    let room = len(buf) - used;
    if (len(ch) > room) { return u8(3); } else { unit };
    let end = used + len(ch);
    let place = subspan(buf, used, len(ch));
    loop (i = usize(0)) {
        if (i < len(ch)) {
            if (i < len(place)) { store(element(place, i), read(element(ch, i))); continue(i + usize(1)); } else { break unit; }
        } else { break unit; }
    };
    store(s@used, end);
    u8(0)
}
fn main() -> unit {
    let b = Array<u8,4>{u8(0), u8(0), u8(0), u8(0)};
    let c = Array<u8,1>{u8(32)};
    let s = Pending { used: usize(0), column: usize(0) };
    let r = loan_write(s) { |p| loan_write(b) { |x| loan_read(c) { |y| blank(p, array_span(x), array_span(y), usize(1), usize(8), true) } } };
    unit
}
