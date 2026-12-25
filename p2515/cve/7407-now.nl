fn marks(text: ref<read,Array<u8,8>>, n: usize) -> usize {
    if (n > usize(8)) { return usize(0); } else { unit };
    let s = array_span(text);
    loop (i = usize(0), found = usize(0)) {
        if (i < n) {
            if (read(element(s, i)) == u8(37)) {
                let next = i + usize(1);
                if (next >= n) { return found; } else { unit };
                let hit = read(element(s, next)) == u8(98);
                if (hit) { if (found < usize(8)) { continue(i + usize(2), found + usize(1)); } else { return found; } } else { continue(i + usize(2), found); }
            } else { continue(i + usize(1), found); }
        } else { return found; }
    }
}
fn main() -> unit {
    let t = Array<u8,8>{u8(97), u8(37), u8(98), u8(0), u8(0), u8(0), u8(0), u8(0)};
    let n = loan_read(t) { |r| marks(r, usize(3)) };
    assert(n == usize(1));
    unit
}
