struct Stats { lines: usize, words: usize, longest: usize }
fn blank(c: u8) -> bool { c == u8(32) || c == u8(10) || c == u8(9) }
fn count(s: span<read,u8>) -> Stats {
    loop (i = usize(0), lines = usize(0), words = usize(0), longest = usize(0), width = usize(0), inside = false) {
        if (i >= len(s)) {
            break Stats { lines: lines, words: words, longest: longest };
        } else { unit };
        let c = read(element(s, i));
        let l = if (c == u8(10) && lines < usize(1000000)) { lines + usize(1) } else { lines };
        let w = if (blank(c)) { words } else { if (inside || words > usize(1000000)) { words } else { words + usize(1) } };
        let now = if (c == u8(10) || width > usize(1000000)) { usize(0) } else { width + usize(1) };
        continue(i + usize(1), l, w, if (now > longest) { now } else { longest }, now, if (blank(c)) { false } else { true });
    }
}
fn main() -> unit {
    let t = Array<u8,8>{u8(97), u8(98), u8(32), u8(99), u8(10), u8(100), u8(32), u8(10)};
    let r = loan_read(t) { |r| count(array_span(r)) };
    let Stats { lines, words, longest } = r;
    assert(lines == usize(2));
    assert(words == usize(3));
    assert(longest == usize(4));
}
