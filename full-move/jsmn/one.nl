// jsmn (Copyright (c) 2010 Serge Zaitsev, MIT), moved to Pank as it is.
// Every address is a number, and C helpers read and write. Nothing here is proved
// about memory. From jsmn.h of zserge/jsmn at 25647e6, without JSMN_PARENT_LINKS.
//
// parser: pos u32 at 0, toknext u32 at 4, toksuper i32 at 8.
// token:  type u32 at 0, start i32 at 4, end i32 at 8, size i32 at 12.
unchecked extern(c) fn rd8(at: usize) -> u8;
unchecked extern(c) fn rd32(at: usize) -> u32;
unchecked extern(c) fn wr32(at: usize, v: u32) -> unit;
unchecked extern(c) fn rds32(at: usize) -> i32;
unchecked extern(c) fn wrs32(at: usize, v: i32) -> unit;
unchecked extern(c) fn scan_primitive_at(js: usize, len: usize, pos: usize) -> u8;

// JSMN_STRICT. The build script writes true here for the strict library.
fn strict() -> bool { false }

fn at(base: usize, by: usize) -> usize {
    assert(base < usize(4611686018427387904));
    assert(by < usize(4611686018427387904));
    base + by
}
fn tok(tokens: usize, i: i32) -> usize { assert(i >= i32(0)); at(tokens, usize(i) * usize(16)) }
fn int(x: u32) -> i32 { assert(x <= u32(2147483647)); i32(x) }
fn up(x: u32) -> u32 { assert(x < u32(4294967295)); x + u32(1) }
fn down(x: u32) -> u32 { assert(x > u32(0)); x - u32(1) }
fn last(parser: usize) -> i32 { int(rd32(at(parser, usize(4)))) - i32(1) }
fn char_at(js: usize, pos: u32) -> u8 { rd8(at(js, usize(pos))) }
fn add_size(tokens: usize, i: i32) -> unit {
    let s = at(tok(tokens, i), usize(12));
    let n = rds32(s);
    assert(n < i32(2147483647));
    wrs32(s, n + i32(1))
}
// Is there a character to read at pos?
fn more(parser: usize, js: usize, len: usize) -> bool {
    let pos = rd32(parser);
    if (usize(pos) < len) { char_at(js, pos) != u8(0) } else { false }
}
fn step(parser: usize) -> unit { wr32(parser, up(rd32(parser))) }

// 0 stands for NULL.
fn jsmn_alloc_token(parser: usize, tokens: usize, num_tokens: usize) -> usize {
    let next = rd32(at(parser, usize(4)));
    if (usize(next) >= num_tokens) { return usize(0); } else { unit };
    wr32(at(parser, usize(4)), up(next));
    let t = tok(tokens, int(next));
    wrs32(at(t, usize(4)), i32(-1));
    wrs32(at(t, usize(8)), i32(-1));
    wrs32(at(t, usize(12)), i32(0));
    t
}
fn jsmn_fill_token(token: usize, kind: u32, start: i32, end: i32) -> unit {
    wr32(token, kind);
    wrs32(at(token, usize(4)), start);
    wrs32(at(token, usize(8)), end);
    wrs32(at(token, usize(12)), i32(0))
}

fn ends_primitive(c: u8) -> bool {
    if (c == u8(58)) { if (strict()) { false } else { true } }
    else { c == u8(9) || c == u8(13) || c == u8(10) || c == u8(32) || c == u8(44) || c == u8(93) || c == u8(125) }
}
// Moved to spans, with the sheet scan_primitive_at of C between.
// 0: an end character, 1: no more characters, 2: a wrong character.
export(c) fn scan_primitive(nonnull js: span<read,u8>, nonnull pos: ref<write,u32>) -> u8 {
    loop (p = read(pos)) {
        let c = if (usize(p) < len(js)) { read(element(js, usize(p))) } else { u8(0) };
        store(pos, p);
        if (c == u8(0)) { return u8(1); } else { unit };
        if (ends_primitive(c)) { return u8(0); } else { unit };
        if (c < u8(32) || c >= u8(127)) { return u8(2); } else { unit };
        continue(up(p));
    }
}
fn jsmn_parse_primitive(parser: usize, js: usize, len: usize, tokens: usize, num_tokens: usize) -> i32 {
    let start = rd32(parser);
    let end = scan_primitive_at(js, len, parser);
    if (end == u8(2)) { wr32(parser, start); return i32(-2); } else { unit };
    if (end == u8(1)) { if (strict()) { wr32(parser, start); return i32(-3); } else { unit } } else { unit };
    if (tokens == usize(0)) { wr32(parser, down(rd32(parser))); return i32(0); } else { unit };
    let token = jsmn_alloc_token(parser, tokens, num_tokens);
    if (token == usize(0)) { wr32(parser, start); return i32(-1); } else { unit };
    jsmn_fill_token(token, u32(8), int(start), int(rd32(parser)));
    wr32(parser, down(rd32(parser)));
    i32(0)
}

fn is_hex(c: u8) -> bool {
    { c >= u8(48) && c <= u8(57) } || { c >= u8(65) && c <= u8(70) } || { c >= u8(97) && c <= u8(102) }
}
fn is_escape(c: u8) -> bool {
    c == u8(34) || c == u8(47) || c == u8(92) || c == u8(98) || c == u8(102) || c == u8(114) || c == u8(110) || c == u8(116)
}
// The four digits after \u. False at a character that is not a digit.
fn skip_hex(parser: usize, js: usize, len: usize) -> bool {
    loop (i = u8(0)) {
        if (i < u8(4)) {
            if (more(parser, js, len)) {
                if (is_hex(char_at(js, rd32(parser)))) { step(parser); continue(i + u8(1)); } else { return false; }
            } else { return true; }
        } else { return true; }
    }
}
fn jsmn_parse_string(parser: usize, js: usize, len: usize, tokens: usize, num_tokens: usize) -> i32 {
    let start = rd32(parser);
    step(parser);
    loop (n = u8(0)) {
        if (more(parser, js, len)) {
            let c = char_at(js, rd32(parser));
            if (c == u8(34)) {
                if (tokens == usize(0)) { return i32(0); } else { unit };
                let token = jsmn_alloc_token(parser, tokens, num_tokens);
                if (token == usize(0)) { wr32(parser, start); return i32(-1); } else { unit };
                jsmn_fill_token(token, u32(4), int(up(start)), int(rd32(parser)));
                return i32(0);
            } else { unit };
            if (c == u8(92)) {
                if (usize(up(rd32(parser))) < len) {
                    step(parser);
                    let e = char_at(js, rd32(parser));
                    if (is_escape(e)) { unit } else {
                        if (e == u8(117)) {
                            step(parser);
                            if (skip_hex(parser, js, len)) { unit } else { wr32(parser, start); return i32(-2); };
                            wr32(parser, down(rd32(parser)))
                        } else { wr32(parser, start); return i32(-2); }
                    }
                } else { unit }
            } else { unit };
            step(parser);
            continue(n);
        } else { wr32(parser, start); return i32(-3); }
    }
}

// The last token that is open, looking down from i. -1 if there is none.
fn find_open(tokens: usize, from: i32) -> i32 {
    loop (i = from) {
        if (i >= i32(0)) {
            let t = tok(tokens, i);
            if (rds32(at(t, usize(4))) != i32(-1) && rds32(at(t, usize(8))) == i32(-1)) { return i; } else { unit };
            continue(i - i32(1));
        } else { return i32(-1); }
    }
}
fn open(parser: usize, tokens: usize, num_tokens: usize, kind: u32) -> i32 {
    let token = jsmn_alloc_token(parser, tokens, num_tokens);
    if (token == usize(0)) { return i32(-1); } else { unit };
    let super_ = rds32(at(parser, usize(8)));
    if (super_ != i32(-1)) {
        if (strict()) { if (rd32(tok(tokens, super_)) == u32(1)) { return i32(-2); } else { unit } } else { unit };
        add_size(tokens, super_)
    } else { unit };
    wr32(token, kind);
    wrs32(at(token, usize(4)), int(rd32(parser)));
    wrs32(at(parser, usize(8)), last(parser));
    i32(0)
}
fn close(parser: usize, tokens: usize, kind: u32) -> i32 {
    let i = find_open(tokens, last(parser));
    if (i == i32(-1)) { return i32(-2); } else { unit };
    let t = tok(tokens, i);
    if (rd32(t) != kind) { return i32(-2); } else { unit };
    wrs32(at(parser, usize(8)), i32(-1));
    wrs32(at(t, usize(8)), int(up(rd32(parser))));
    let above = find_open(tokens, i);
    if (above != i32(-1)) { wrs32(at(parser, usize(8)), above) } else { unit };
    i32(0)
}
fn is_container(kind: u32) -> bool { kind == u32(1) || kind == u32(2) }
// The first open container, looking down from i.
fn comma(parser: usize, tokens: usize) -> unit {
    loop (i = last(parser)) {
        if (i >= i32(0)) {
            let t = tok(tokens, i);
            if (is_container(rd32(t))) {
                if (rds32(at(t, usize(4))) != i32(-1) && rds32(at(t, usize(8))) == i32(-1)) {
                    wrs32(at(parser, usize(8)), i);
                    return unit;
                } else { unit }
            } else { unit };
            continue(i - i32(1));
        } else { return unit; }
    }
}
fn may_start_primitive(c: u8) -> bool {
    c == u8(45) || { c >= u8(48) && c <= u8(57) } || c == u8(116) || c == u8(102) || c == u8(110)
}
// Strict mode: a primitive must not be a key.
fn is_key_place(tokens: usize, super_: i32) -> bool {
    if (tokens != usize(0) && super_ != i32(-1)) {
        let t = tok(tokens, super_);
        let kind = rd32(t);
        if (kind == u32(1)) { true } else { if (kind == u32(4)) { rds32(at(t, usize(12))) != i32(0) } else { false } }
    } else { false }
}
fn value_done(parser: usize, tokens: usize) -> unit {
    let super_ = rds32(at(parser, usize(8)));
    if (super_ != i32(-1) && tokens != usize(0)) { add_size(tokens, super_) } else { unit }
}
fn next_count(n: i32) -> i32 { assert(n < i32(2147483647)); n + i32(1) }

export(c) fn jsmn_parse_pk(parser: usize, js: usize, len: usize, tokens: usize, num_tokens: usize) -> i32 {
    loop (count = int(rd32(at(parser, usize(4))))) {
        if (more(parser, js, len)) {
            let c = char_at(js, rd32(parser));
            if (c == u8(123) || c == u8(91)) {
                if (tokens != usize(0)) {
                    let r = open(parser, tokens, num_tokens, if (c == u8(123)) { u32(1) } else { u32(2) });
                    if (r < i32(0)) { return r; } else { unit }
                } else { unit };
                step(parser);
                continue(next_count(count));
            } else { unit };
            if (c == u8(125) || c == u8(93)) {
                if (tokens != usize(0)) {
                    let r = close(parser, tokens, if (c == u8(125)) { u32(1) } else { u32(2) });
                    if (r < i32(0)) { return r; } else { unit }
                } else { unit };
                step(parser);
                continue(count);
            } else { unit };
            if (c == u8(34)) {
                let r = jsmn_parse_string(parser, js, len, tokens, num_tokens);
                if (r < i32(0)) { return r; } else { unit };
                value_done(parser, tokens);
                step(parser);
                continue(next_count(count));
            } else { unit };
            if (c == u8(9) || c == u8(13) || c == u8(10) || c == u8(32)) { step(parser); continue(count); } else { unit };
            if (c == u8(58)) { wrs32(at(parser, usize(8)), last(parser)); step(parser); continue(count); } else { unit };
            if (c == u8(44)) {
                let super_ = rds32(at(parser, usize(8)));
                if (tokens != usize(0) && super_ != i32(-1)) {
                    if (is_container(rd32(tok(tokens, super_)))) { unit } else { comma(parser, tokens) }
                } else { unit };
                step(parser);
                continue(count);
            } else { unit };
            if (strict()) {
                if (may_start_primitive(c)) { unit } else { return i32(-2); };
                if (is_key_place(tokens, rds32(at(parser, usize(8))))) { return i32(-2); } else { unit }
            } else { unit };
            let r = jsmn_parse_primitive(parser, js, len, tokens, num_tokens);
            if (r < i32(0)) { return r; } else { unit };
            value_done(parser, tokens);
            step(parser);
            continue(next_count(count));
        } else {
            if (tokens != usize(0)) { if (find_open(tokens, last(parser)) != i32(-1)) { return i32(-3); } else { unit } } else { unit };
            return count;
        }
    }
}
export(c) fn jsmn_init_pk(parser: usize) -> unit {
    wr32(parser, u32(0));
    wr32(at(parser, usize(4)), u32(0));
    wrs32(at(parser, usize(8)), i32(-1))
}
