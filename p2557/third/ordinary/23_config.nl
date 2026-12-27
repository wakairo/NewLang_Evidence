struct Settings { width: u32, height: u32, color: bool }
sum ParseError { UnknownKey(usize), BadValue(usize), MissingEquals(usize), }
sum Parsed { Good(Settings), Failed(ParseError), }
fn same(a: span<read,u8>, b: span<read,u8>) -> bool {
    if (len(a) != len(b)) { return false; } else { unit };
    loop (i = usize(0)) {
        if (i >= len(a)) { return true; } else { unit };
        if (read(element(a, i)) != read(element(b, i))) { return false; } else { continue(i + usize(1)); }
    }
}
fn find(s: span<read,u8>, from: usize, c: u8) -> usize {
    loop (i = from) {
        if (i >= len(s)) { return len(s); } else { unit };
        if (read(element(s, i)) == c) { return i; } else { continue(i + usize(1)); }
    }
}
fn number(s: span<read,u8>) -> Option<u32> {
    if (len(s) == usize(0) || len(s) > usize(9)) { return Option<u32>::None; } else { unit };
    loop (i = usize(0), v = u32(0)) {
        if (i >= len(s)) { return Option<u32>::Some(v); } else { unit };
        let c = read(element(s, i));
        if (c < u8(48) || c > u8(57) || v >= u32(100000000)) { return Option<u32>::None; } else { unit };
        continue(i + usize(1), { v * u32(10) } + u32(c - u8(48)));
    }
}
fn is_width(k: span<read,u8>) -> bool { let w = Array<u8,1>{u8(119)}; loan_read(w) { |r| same(k, array_span(r)) } }
fn is_height(k: span<read,u8>) -> bool { let w = Array<u8,1>{u8(104)}; loan_read(w) { |r| same(k, array_span(r)) } }
fn parse(s: span<read,u8>) -> Parsed {
    loop (at = usize(0), cfg = Settings { width: u32(80), height: u32(24), color: false }) {
        if (at >= len(s)) { return Parsed::Good(cfg); } else { unit };
        let end = find(s, at, u8(10));
        if (end < at || end > len(s)) { return Parsed::Good(cfg); } else { unit };
        let line = subspan(s, at, end - at);
        let eq = find(line, usize(0), u8(61));
        if (eq >= len(line)) { return Parsed::Failed(ParseError::MissingEquals(at)); } else { unit };
        let key = subspan(line, usize(0), eq);
        let rest = eq + usize(1);
        let value = subspan(line, rest, len(line) - rest);
        let v = match number(value) { None => { return Parsed::Failed(ParseError::BadValue(at)); }, Some(x) => { x } };
        let next = if (end < len(s)) { end + usize(1) } else { end };
        if (is_width(key)) { continue(next, Settings { width: v, height: cfg@height, color: cfg@color }); } else { unit };
        if (is_height(key)) { continue(next, Settings { width: cfg@width, height: v, color: cfg@color }); } else { unit };
        return Parsed::Failed(ParseError::UnknownKey(at));
    }
}
fn main() -> unit {
    let t = Array<u8,9>{u8(119), u8(61), u8(49), u8(50), u8(10), u8(104), u8(61), u8(55), u8(10)};
    match loan_read(t) { |r| parse(array_span(r)) } {
        Good(c) => { let w = c@width; let h = c@height; assert(w == u32(12)); assert(h == u32(7)); },
        Failed(e) => { assert(false); },
    }
}
