// Is a text one right JSON value?
struct Place { at: usize }

fn peek(s: span<read,u8>, p: ref<write,Place>) -> u8 {
    let at = read(p@at);
    if (at < len(s)) { read(element(s, at)) } else { u8(0) }
}
// Goes over the character c, if it is the next one.
fn advance(s: span<read,u8>, p: ref<write,Place>, c: u8) -> bool {
    let at = read(p@at);
    if (at >= len(s)) { return false; } else { unit };
    if (read(element(s, at)) != c) { return false; } else { unit };
    store(p@at, at + usize(1));
    true
}
fn blanks(s: span<read,u8>, p: ref<write,Place>) -> unit {
    loop () {
        if (advance(s, p, u8(32)) || advance(s, p, u8(9)) || advance(s, p, u8(10)) || advance(s, p, u8(13))) { continue(); } else { return unit; }
    }
}
fn digits(s: span<read,u8>, p: ref<write,Place>) -> bool {
    let first = peek(s, p);
    if (first < u8(48) || first > u8(57)) { return false; } else { unit };
    loop () {
        let c = peek(s, p);
        if (c < u8(48) || c > u8(57)) { return true; } else { unit };
        if (advance(s, p, c)) { continue(); } else { return true; }
    }
}
fn number(s: span<read,u8>, p: ref<write,Place>) -> bool {
    let sign = advance(s, p, u8(45));
    let zero = advance(s, p, u8(48));
    if (zero) { unit } else { if (digits(s, p)) { unit } else { return false; }; };
    if (advance(s, p, u8(46))) { if (digits(s, p)) { unit } else { return false; }; } else { unit };
    if (advance(s, p, u8(101)) || advance(s, p, u8(69))) {
        let plus = advance(s, p, u8(43));
        let minus = if (plus) { false } else { advance(s, p, u8(45)) };
        return digits(s, p);
    } else { unit };
    true
}
fn is_hex(c: u8) -> bool {
    if (c >= u8(48) && c <= u8(57)) { return true; } else { unit };
    if (c >= u8(65) && c <= u8(70)) { return true; } else { unit };
    c >= u8(97) && c <= u8(102)
}
fn string(s: span<read,u8>, p: ref<write,Place>) -> bool {
    if (advance(s, p, u8(34))) { unit } else { return false; };
    loop () {
        let c = peek(s, p);
        if (c < u8(32)) { return false; } else { unit };
        if (advance(s, p, c)) { unit } else { return false; };
        if (c == u8(34)) { return true; } else { unit };
        if (c != u8(92)) { continue(); } else { unit };
        let e = peek(s, p);
        if (advance(s, p, e)) { unit } else { return false; };
        if (e == u8(34) || e == u8(92) || e == u8(47) || e == u8(98) || e == u8(102) || e == u8(110) || e == u8(114) || e == u8(116)) { continue(); } else { unit };
        if (e != u8(117)) { return false; } else { unit };
        loop (k = usize(0)) {
            if (k == usize(4)) { break unit; } else { unit };
            let h = peek(s, p);
            if (is_hex(h)) { unit } else { return false; };
            if (advance(s, p, h)) { continue(k + usize(1)); } else { return false; }
        };
        continue();
    }
}
fn literal(s: span<read,u8>, p: ref<write,Place>, word: span<read,u8>) -> bool {
    loop (k = usize(0)) {
        if (k >= len(word)) { return true; } else { unit };
        if (advance(s, p, read(element(word, k)))) { continue(k + usize(1)); } else { return false; }
    }
}
fn keyword(s: span<read,u8>, p: ref<write,Place>) -> bool {
    let yes = Array<u8,4>{u8(116), u8(114), u8(117), u8(101)};
    let no = Array<u8,5>{u8(102), u8(97), u8(108), u8(115), u8(101)};
    let nothing = Array<u8,4>{u8(110), u8(117), u8(108), u8(108)};
    let c = peek(s, p);
    if (c == u8(116)) { return loan_read(yes) { |r| literal(s, p, array_span(r)) }; } else { unit };
    if (c == u8(102)) { return loan_read(no) { |r| literal(s, p, array_span(r)) }; } else { unit };
    loan_read(nothing) { |r| literal(s, p, array_span(r)) }
}

fn object(s: span<read,u8>, p: ref<write,Place>) -> bool {
    if (advance(s, p, u8(123))) { unit } else { return false; };
    blanks(s, p);
    if (advance(s, p, u8(125))) { return true; } else { unit };
    loop () {
        blanks(s, p);
        if (string(s, p)) { unit } else { return false; };
        blanks(s, p);
        if (advance(s, p, u8(58))) { unit } else { return false; };
        if (value(s, p)) { unit } else { return false; };
        if (advance(s, p, u8(44))) { continue(); } else { return advance(s, p, u8(125)); }
    }
}
fn list(s: span<read,u8>, p: ref<write,Place>) -> bool {
    if (advance(s, p, u8(91))) { unit } else { return false; };
    blanks(s, p);
    if (advance(s, p, u8(93))) { return true; } else { unit };
    loop () {
        if (value(s, p)) { unit } else { return false; };
        if (advance(s, p, u8(44))) { continue(); } else { return advance(s, p, u8(93)); }
    }
}
fn value(s: span<read,u8>, p: ref<write,Place>) -> bool {
    blanks(s, p);
    let c = peek(s, p);
    let good = if (c == u8(123)) { object(s, p) } else {
        if (c == u8(91)) { list(s, p) } else {
            if (c == u8(34)) { string(s, p) } else {
                if (c == u8(116) || c == u8(102) || c == u8(110)) { keyword(s, p) } else { number(s, p) }
            }
        }
    };
    blanks(s, p);
    good
}

export(c) fn json_ok(nonnull s: span<read,u8>) -> bool {
    let place = Place { at: usize(0) };
    loan_write(place) { |p|
        if (value(s, p)) { read(p@at) == len(s) } else { false }
    }
}
