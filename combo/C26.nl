extern(c) type Handle;
unchecked extern(c) fn handle_fill(h: ref<write,Handle>, to: span<write,u8>) -> usize;
export(c) fn find_in(nonnull h: ref<write,Handle>, x: u8) -> usize {
    let buf = Array<u8,3>{u8(0), u8(0), u8(0)};
    loop (round = usize(0)) {
        if (round < usize(4)) {
            let n = loan_write(buf) { |w| handle_fill(h, array_span(w)) };
            if (n == usize(0)) { return usize(100); } else {
                let hit = loan_read(buf) { |r|
                    let s = array_span(r);
                    read(element(s, usize(0))) == x || read(element(s, usize(1))) == x || read(element(s, usize(2))) == x
                };
                if (hit) { return round; } else { continue(round + usize(1)); }
            }
        } else { return usize(200); }
    }
}
