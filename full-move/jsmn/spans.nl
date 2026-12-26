// jsmn (Copyright (c) 2010 Serge Zaitsev, MIT), moved to Pank with a length beside
// each address. Every access is proved or checked. From jsmn.h of zserge/jsmn at
// 25647e6, without JSMN_PARENT_LINKS. NULL for tokens is None.
struct Parser { pos: u32, toknext: u32, toksuper: i32 }
struct Tok { kind: u32, start: i32, end: i32, size: i32 }

// JSMN_STRICT. The build script writes true here for the strict library.
fn strict() -> bool { false }

fn int(x: u32) -> i32 { assert(x <= u32(2147483647)); i32(x) }
fn up(x: u32) -> u32 { assert(x < u32(4294967295)); x + u32(1) }
fn down(x: u32) -> u32 { assert(x > u32(0)); x - u32(1) }
fn last(p: ref<read,Parser>) -> i32 { int(read(p@toknext)) - i32(1) }
// The character at pos, or 0 at the end.
fn char_at(js: span<read,u8>, pos: u32) -> u8 { if (usize(pos) < len(js)) { read(element(js, usize(pos))) } else { u8(0) } }
fn step(p: ref<write,Parser>) -> unit { let n = up(read(p@pos)); store(p@pos, n) }
fn back(p: ref<write,Parser>) -> unit { let n = down(read(p@pos)); store(p@pos, n) }
fn tok_at(t: span<read,Tok>, i: i32) -> Tok {
    assert(i >= i32(0));
    let at = usize(i);
    let n = len(t);
    assert(at < n);
    read(element(t, at))
}
fn put(t: span<write,Tok>, i: i32, x: Tok) -> unit {
    assert(i >= i32(0));
    let at = usize(i);
    let n = len(t);
    assert(at < n);
    store(element(t, at), x)
}
fn is_open(t: Tok) -> bool { t@start != i32(-1) && t@end == i32(-1) }
fn is_container(kind: u32) -> bool { kind == u32(1) || kind == u32(2) }
fn add_size(t: span<write,Tok>, i: i32) -> unit {
    let x = tok_at(t, i);
    let n = x@size;
    assert(n < i32(2147483647));
    put(t, i, Tok { kind: x@kind, start: x@start, end: x@end, size: n + i32(1) })
}

// The index of the new token, or -1 for NULL. start and end stay -1 until filled.
fn jsmn_alloc_token(p: ref<write,Parser>, t: span<write,Tok>) -> i32 {
    let next = read(p@toknext);
    if (usize(next) >= len(t)) { return i32(-1); } else { unit };
    store(p@toknext, up(next));
    let i = int(next);
    let old = tok_at(t, i);
    put(t, i, Tok { kind: old@kind, start: i32(-1), end: i32(-1), size: i32(0) });
    i
}
fn jsmn_fill_token(t: span<write,Tok>, i: i32, kind: u32, start: i32, end: i32) -> unit {
    put(t, i, Tok { kind: kind, start: start, end: end, size: i32(0) })
}

fn ends_primitive(c: u8) -> bool {
    if (c == u8(58)) { if (strict()) { false } else { true } }
    else { c == u8(9) || c == u8(13) || c == u8(10) || c == u8(32) || c == u8(44) || c == u8(93) || c == u8(125) }
}
// 0: an end character, 1: no more characters, 2: a wrong character.
fn scan_primitive(p: ref<write,Parser>, js: span<read,u8>) -> u8 {
    loop (n = u8(0)) {
        let c = char_at(js, read(p@pos));
        if (c == u8(0)) { return u8(1); } else { unit };
        if (ends_primitive(c)) { return u8(0); } else { unit };
        if (c < u8(32) || c >= u8(127)) { return u8(2); } else { unit };
        step(p);
        continue(n);
    }
}
fn jsmn_parse_primitive(p: ref<write,Parser>, js: span<read,u8>, tokens: Option<span<write,Tok>>) -> i32 {
    let start = read(p@pos);
    let end = scan_primitive(p, js);
    if (end == u8(2)) { store(p@pos, start); return i32(-2); } else { unit };
    if (end == u8(1)) { if (strict()) { store(p@pos, start); return i32(-3); } else { unit } } else { unit };
    match tokens {
        None => { back(p); i32(0) },
        Some(t) => {
            let i = jsmn_alloc_token(p, t);
            if (i < i32(0)) { store(p@pos, start); return i32(-1); } else { unit };
            jsmn_fill_token(t, i, u32(8), int(start), int(read(p@pos)));
            back(p);
            i32(0)
        },
    }
}

fn is_hex(c: u8) -> bool {
    { c >= u8(48) && c <= u8(57) } || { c >= u8(65) && c <= u8(70) } || { c >= u8(97) && c <= u8(102) }
}
fn is_escape(c: u8) -> bool {
    c == u8(34) || c == u8(47) || c == u8(92) || c == u8(98) || c == u8(102) || c == u8(114) || c == u8(110) || c == u8(116)
}
// The four digits after \u. False at a character that is not a digit.
fn skip_hex(p: ref<write,Parser>, js: span<read,u8>) -> bool {
    loop (i = u8(0)) {
        if (i < u8(4)) {
            let c = char_at(js, read(p@pos));
            if (c == u8(0)) { return true; } else { unit };
            if (is_hex(c)) { step(p); continue(i + u8(1)); } else { return false; }
        } else { return true; }
    }
}
fn jsmn_parse_string(p: ref<write,Parser>, js: span<read,u8>, tokens: Option<span<write,Tok>>) -> i32 {
    let start = read(p@pos);
    step(p);
    loop (n = u8(0)) {
        let c = char_at(js, read(p@pos));
        if (c == u8(0)) { store(p@pos, start); return i32(-3); } else { unit };
        if (c == u8(34)) {
            return match tokens {
                None => { i32(0) },
                Some(t) => {
                    let i = jsmn_alloc_token(p, t);
                    if (i < i32(0)) { store(p@pos, start); i32(-1) } else {
                        jsmn_fill_token(t, i, u32(4), int(up(start)), int(read(p@pos)));
                        i32(0)
                    }
                },
            };
        } else { unit };
        if (c == u8(92)) {
            if (usize(up(read(p@pos))) < len(js)) {
                step(p);
                let e = char_at(js, read(p@pos));
                if (is_escape(e)) { unit } else {
                    if (e == u8(117)) {
                        step(p);
                        if (skip_hex(p, js)) { unit } else { store(p@pos, start); return i32(-2); };
                        back(p)
                    } else { store(p@pos, start); return i32(-2); }
                }
            } else { unit }
        } else { unit };
        step(p);
        continue(n);
    }
}

// The last token that is open, looking down from i. -1 if there is none.
fn find_open(t: span<read,Tok>, from: i32) -> i32 {
    loop (i = from) {
        if (i >= i32(0)) {
            if (is_open(tok_at(t, i))) { return i; } else { unit };
            continue(i - i32(1));
        } else { return i32(-1); }
    }
}
fn open(p: ref<write,Parser>, t: span<write,Tok>, kind: u32) -> i32 {
    let i = jsmn_alloc_token(p, t);
    if (i < i32(0)) { return i32(-1); } else { unit };
    let super_ = read(p@toksuper);
    if (super_ != i32(-1)) {
        if (strict()) { let x = tok_at(t, super_); if (x@kind == u32(1)) { return i32(-2); } else { unit } } else { unit };
        add_size(t, super_)
    } else { unit };
    let x = tok_at(t, i);
    put(t, i, Tok { kind: kind, start: int(read(p@pos)), end: x@end, size: x@size });
    let n = last(p);
    store(p@toksuper, n);
    i32(0)
}
fn close(p: ref<write,Parser>, t: span<write,Tok>, kind: u32) -> i32 {
    let i = find_open(t, last(p));
    if (i == i32(-1)) { return i32(-2); } else { unit };
    let x = tok_at(t, i);
    if (x@kind != kind) { return i32(-2); } else { unit };
    put(t, i, Tok { kind: x@kind, start: x@start, end: int(up(read(p@pos))), size: x@size });
    let above = find_open(t, i);
    store(p@toksuper, above);
    i32(0)
}
// The first open container, looking down from the last token.
fn comma(p: ref<write,Parser>, t: span<write,Tok>) -> unit {
    let super_ = read(p@toksuper);
    if (super_ == i32(-1)) { return unit; } else { unit };
    let s = tok_at(t, super_);
    if (is_container(s@kind)) { return unit; } else { unit };
    loop (i = last(p)) {
        if (i >= i32(0)) {
            let x = tok_at(t, i);
            if (is_container(x@kind) && is_open(x)) { store(p@toksuper, i); return unit; } else { unit };
            continue(i - i32(1));
        } else { return unit; }
    }
}
fn may_start_primitive(c: u8) -> bool {
    c == u8(45) || { c >= u8(48) && c <= u8(57) } || c == u8(116) || c == u8(102) || c == u8(110)
}
// Strict mode: a primitive must not be a key.
fn is_key_place(t: span<read,Tok>, super_: i32) -> bool {
    if (super_ != i32(-1)) {
        let x = tok_at(t, super_);
        x@kind == u32(1) || { x@kind == u32(4) && x@size != i32(0) }
    } else { false }
}
fn value_done(p: ref<write,Parser>, tokens: Option<span<write,Tok>>) -> unit {
    let super_ = read(p@toksuper);
    match tokens { None => { unit }, Some(t) => { if (super_ != i32(-1)) { add_size(t, super_) } else { unit } }, }
}
fn next_count(n: i32) -> i32 { assert(n < i32(2147483647)); n + i32(1) }

fn jsmn_parse_all(p: ref<write,Parser>, js: span<read,u8>, tokens: Option<span<write,Tok>>) -> i32 {
    loop (count = int(read(p@toknext))) {
        let c = char_at(js, read(p@pos));
        if (c == u8(0)) {
            return match tokens {
                None => { count },
                Some(t) => { if (find_open(t, last(p)) != i32(-1)) { i32(-3) } else { count } },
            };
        } else { unit };
        if (c == u8(123) || c == u8(91)) {
            let r = match tokens { None => { i32(0) }, Some(t) => { open(p, t, if (c == u8(123)) { u32(1) } else { u32(2) }) }, };
            if (r < i32(0)) { return r; } else { unit };
            step(p);
            continue(next_count(count));
        } else { unit };
        if (c == u8(125) || c == u8(93)) {
            let r = match tokens { None => { i32(0) }, Some(t) => { close(p, t, if (c == u8(125)) { u32(1) } else { u32(2) }) }, };
            if (r < i32(0)) { return r; } else { unit };
            step(p);
            continue(count);
        } else { unit };
        if (c == u8(34)) {
            let r = jsmn_parse_string(p, js, tokens);
            if (r < i32(0)) { return r; } else { unit };
            value_done(p, tokens);
            step(p);
            continue(next_count(count));
        } else { unit };
        if (c == u8(9) || c == u8(13) || c == u8(10) || c == u8(32)) { step(p); continue(count); } else { unit };
        if (c == u8(58)) { let n = last(p); store(p@toksuper, n); step(p); continue(count); } else { unit };
        if (c == u8(44)) {
            match tokens { None => { unit }, Some(t) => { comma(p, t) }, };
            step(p);
            continue(count);
        } else { unit };
        if (strict()) {
            if (may_start_primitive(c)) { unit } else { return i32(-2); };
            let key = match tokens { None => { false }, Some(t) => { is_key_place(t, read(p@toksuper)) }, };
            if (key) { return i32(-2); } else { unit }
        } else { unit };
        let r = jsmn_parse_primitive(p, js, tokens);
        if (r < i32(0)) { return r; } else { unit };
        value_done(p, tokens);
        step(p);
        continue(next_count(count));
    }
}
fn jsmn_init_parser() -> Parser { Parser { pos: u32(0), toknext: u32(0), toksuper: i32(-1) } }

// ---- From C. C cannot pass an array of a struct here (EXPORT-PARAMETER), so the
// tokens come as four arrays, and are copied in and out. Once the callers are Pank
// too, they call jsmn_parse_all, and all of this goes.
fn copy_in(t: span<write,Tok>, kind: span<read,u32>, start: span<read,i32>, end: span<read,i32>, size: span<read,i32>) -> unit {
    loop (i = usize(0)) {
        if (i < len(t)) {
            let a = len(kind); let b = len(start); let c = len(end); let d = len(size);
            assert(i < a); assert(i < b); assert(i < c); assert(i < d);
            store(element(t, i), Tok { kind: read(element(kind, i)), start: read(element(start, i)), end: read(element(end, i)), size: read(element(size, i)) });
            continue(i + usize(1));
        } else { return unit; }
    }
}
fn copy_out(t: span<read,Tok>, kind: span<write,u32>, start: span<write,i32>, end: span<write,i32>, size: span<write,i32>) -> unit {
    loop (i = usize(0)) {
        if (i < len(t)) {
            let a = len(kind); let b = len(start); let c = len(end); let d = len(size);
            assert(i < a); assert(i < b); assert(i < c); assert(i < d);
            let x = read(element(t, i));
            store(element(kind, i), x@kind);
            store(element(start, i), x@start);
            store(element(end, i), x@end);
            store(element(size, i), x@size);
            continue(i + usize(1));
        } else { return unit; }
    }
}
fn run(pos: ref<write,u32>, toknext: ref<write,u32>, toksuper: ref<write,i32>, js: span<read,u8>, tokens: Option<span<write,Tok>>) -> i32 {
    let p = Parser { pos: read(pos), toknext: read(toknext), toksuper: read(toksuper) };
    let r = loan_write(p) { |w| jsmn_parse_all(w, js, tokens) };
    store(pos, p@pos);
    store(toknext, p@toknext);
    store(toksuper, p@toksuper);
    r
}
export(c) fn jsmn_count_pk(nonnull pos: ref<write,u32>, nonnull toknext: ref<write,u32>, nonnull toksuper: ref<write,i32>, nonnull js: span<read,u8>) -> i32 {
    run(pos, toknext, toksuper, js, Option<span<write,Tok>>::None)
}
// -4 if there is no memory for the copy.
export(c) fn jsmn_parse_pk(nonnull pos: ref<write,u32>, nonnull toknext: ref<write,u32>, nonnull toksuper: ref<write,i32>, nonnull js: span<read,u8>, nonnull kind: span<write,u32>, nonnull start: span<write,i32>, nonnull end: span<write,i32>, nonnull size: span<write,i32>) -> i32 {
    match try_heap_array<Tok>(len(kind)) {
        None => { i32(-4) },
        Some(h) => {
            let k = h;
            let r = loan_write(k) { |w|
                copy_in(array_span(w), kind, start, end, size);
                let r = run(pos, toknext, toksuper, js, Option<span<write,Tok>>::Some(array_span(w)));
                copy_out(array_span(w), kind, start, end, size);
                r
            };
            release_heap(k);
            r
        },
    }
}
export(c) fn jsmn_init_pk(nonnull pos: ref<write,u32>, nonnull toknext: ref<write,u32>, nonnull toksuper: ref<write,i32>) -> unit {
    let p = jsmn_init_parser();
    store(pos, p@pos);
    store(toknext, p@toknext);
    store(toksuper, p@toksuper)
}
