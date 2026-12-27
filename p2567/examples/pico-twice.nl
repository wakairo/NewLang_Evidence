// picohttpparser (Copyright (c) 2009-2014 Kazuho Oku, Tokuhiro Matsuno, Daisuke
// Murase, Shigeo Mitsunari; MIT), 066d2b1e, copied to Pank (P1): the functions, the
// order of the checks and the states are those of the original. A pointer into the
// input is a position in b. A result of NULL with *ret is a Step whose ret is not 0.
// The path for SSE4.2 is not here.
struct Step { at: usize, ret: i32 }
struct Token { at: usize, ret: i32, start: usize, size: usize }
// What the caller of C gets. A name that was not set (NULL) has set = false.
struct Line {
    method_set: bool, method: usize, method_len: usize,
    path_set: bool, path: usize, path_len: usize,
    minor: i32, status: i32,
    msg_set: bool, msg: usize, msg_len: usize
}

// The headers stay in the array of the caller of C, which Pank cannot take.
extern(c, struct phr_out) type Headers;
unchecked extern(c) fn phr_put_name(to: ref<write,Headers>, i: usize, set: bool, at: usize, size: usize) -> unit;
unchecked extern(c) fn phr_put_value(to: ref<write,Headers>, i: usize, at: usize, size: usize) -> unit;

fn ok_at(at: usize) -> Step { Step { at: at, ret: i32(0) } }
fn fail(ret: i32) -> Step { Step { at: usize(0), ret: ret } }
fn no_token(ret: i32) -> Token { Token { at: usize(0), ret: ret, start: usize(0), size: usize(0) } }
// The character at a place that the original reads without a test.
fn char_at(b: span<read,u8>, at: usize) -> u8 { let n = len(b); assert(at < n); read(element(b, at)) }
fn next(at: usize) -> usize { assert(at < usize(18446744073709551615)); at + usize(1) }

// IS_PRINTABLE_ASCII
fn is_printable(c: u8) -> bool { c >= u8(32) && c <= u8(126) }
fn is_ctl(c: u8) -> bool { { c < u8(32) && c != u8(9) } || c == u8(127) }
// token_char_map
fn is_token_char(c: u8) -> bool {
    { c >= u8(97) && c <= u8(122) } || { c >= u8(65) && c <= u8(90) } || { c >= u8(48) && c <= u8(57) }
        || c == u8(45) || c == u8(33) || { c >= u8(35) && c <= u8(39) } || c == u8(42) || c == u8(43) || c == u8(46)
        || { c >= u8(94) && c <= u8(96) } || c == u8(124) || c == u8(126)
}

// EXPECT_CHAR
fn expect_char(b: span<read,u8>, at: usize, c: u8) -> Step {
    if (at < len(b)) { if (read(element(b, at)) == c) { ok_at(at + usize(1)) } else { fail(i32(-1)) } } else { fail(i32(-2)) }
}
// One line end: CR LF or LF. If there is none, at does not move.
fn line_end(b: span<read,u8>, at: usize) -> Step {
    let c = char_at(b, at);
    if (c == u8(13)) { return expect_char(b, next(at), u8(10)); } else { unit };
    if (c == u8(10)) { ok_at(next(at)) } else { ok_at(at) }
}
// do { ++buf; CHECK_EOF(); } while (*buf == ' ')
fn skip_spaces(b: span<read,u8>, from: usize) -> Step {
    loop (at = next(from)) {
        if (at < len(b)) {
            if (read(element(b, at)) == u8(32)) { continue(at + usize(1)); } else { return ok_at(at); }
        } else { return fail(i32(-2)); }
    }
}
// ADVANCE_TOKEN
fn advance_token(b: span<read,u8>, from: usize) -> Token {
    loop (at = from) {
        if (at < len(b)) {
            let c = read(element(b, at));
            if (c == u8(32)) { assert(at >= from); return Token { at: at, ret: i32(0), start: from, size: at - from }; } else { unit };
            if (is_printable(c)) { continue(at + usize(1)); } else { unit };
            if (c < u8(32) || c == u8(127)) { return no_token(i32(-1)); } else { continue(at + usize(1)); }
        } else { return no_token(i32(-2)); }
    }
}
fn find_ctl(b: span<read,u8>, from: usize) -> usize {
    loop (at = from) {
        if (at < len(b)) {
            let c = read(element(b, at));
            if (is_printable(c)) { continue(at + usize(1)); } else { unit };
            if (is_ctl(c)) { return at; } else { continue(at + usize(1)); }
        } else { return at; }
    }
}
fn get_token_to_eol(b: span<read,u8>, from: usize) -> Token {
    let at = find_ctl(b, from);
    if (at >= len(b)) { return no_token(i32(-2)); } else { unit };
    let c = char_at(b, at);
    assert(at >= from);
    let size = at - from;
    if (c == u8(13)) {
        let e = expect_char(b, next(at), u8(10));
        if (e@ret != i32(0)) { return no_token(e@ret); } else { unit };
        return Token { at: e@at, ret: i32(0), start: from, size: size };
    } else { unit };
    if (c == u8(10)) { Token { at: next(at), ret: i32(0), start: from, size: size } } else { no_token(i32(-1)) }
}

// Go on from last_len: has the end of the headers come?
fn is_complete(b: span<read,u8>, last_len: usize) -> i32 {
    loop (at = if (last_len < usize(3)) { usize(0) } else { last_len - usize(3) }, ret_cnt = u8(0)) {
        if (at < len(b)) {
            let c = read(element(b, at));
            let e = if (c == u8(13)) { expect_char(b, at + usize(1), u8(10)) } else { ok_at(at + usize(1)) };
            if (e@ret != i32(0)) { return e@ret; } else { unit };
            if (c == u8(13) || c == u8(10)) {
                if (ret_cnt == u8(1)) { return i32(0); } else { continue(e@at, u8(1)); }
            } else { continue(e@at, u8(0)); }
        } else { return i32(-2); }
    }
}

// PARSE_INT: the digit, or -1.
fn digit(c: u8) -> i32 { if (c < u8(48) || c > u8(57)) { i32(-1) } else { i32(c) - i32(48) } }

fn parse_token(b: span<read,u8>, from: usize, next_char: u8) -> Token {
    loop (at = from) {
        if (at < len(b)) {
            let c = read(element(b, at));
            if (c == next_char) { assert(at >= from); return Token { at: at, ret: i32(0), start: from, size: at - from }; } else { unit };
            if (is_token_char(c)) { continue(at + usize(1)); } else { return no_token(i32(-1)); }
        } else { return no_token(i32(-2)); }
    }
}
fn expect_no_check(b: span<read,u8>, s: Step, c: u8) -> Step {
    if (s@ret != i32(0)) { return s; } else { unit };
    if (char_at(b, s@at) == c) { ok_at(next(s@at)) } else { fail(i32(-1)) }
}
fn parse_http_version(b: span<read,u8>, from: usize, line: ref<write,Line>) -> Step {
    let n = len(b);
    assert(from <= n);
    if ({ n - from } < usize(9)) { return fail(i32(-2)); } else { unit };
    let h = expect_no_check(b, ok_at(from), u8(72));
    let ht = expect_no_check(b, h, u8(84));
    let htt = expect_no_check(b, ht, u8(84));
    let http = expect_no_check(b, htt, u8(80));
    let slash = expect_no_check(b, http, u8(47));
    let one = expect_no_check(b, slash, u8(49));
    let dot = expect_no_check(b, one, u8(46));
    if (dot@ret != i32(0)) { return dot; } else { unit };
    let d = digit(char_at(b, dot@at));
    if (d < i32(0)) { return fail(i32(-1)); } else { unit };
    store(line@minor, d);
    ok_at(next(dot@at))
}

fn is_blank(c: u8) -> bool { c == u8(32) || c == u8(9) }
fn skip_blanks(b: span<read,u8>, from: usize) -> Step {
    loop (at = from) {
        if (at < len(b)) {
            if (is_blank(read(element(b, at)))) { continue(at + usize(1)); } else { return ok_at(at); }
        } else { return fail(i32(-2)); }
    }
}
// The size of a value without the spaces and tabs at its end.
fn trim_end(b: span<read,u8>, start: usize, size: usize) -> usize {
    loop (n = size) {
        if (n > usize(0)) {
            let i = n - usize(1);
            let l = len(b);
            assert(start < l);
            let room = l - start;
            assert(i < room);
            if (is_blank(read(element(b, start + i)))) { continue(i); } else { return n; }
        } else { return n; }
    }
}
fn parse_headers(b: span<read,u8>, from: usize, headers: ref<write,Headers>, num_headers: ref<write,usize>, max_headers: usize) -> Step {
    loop (at = from, i = read(num_headers)) {
        if (at >= len(b)) { return fail(i32(-2)); } else { unit };
        let c = char_at(b, at);
        if (c == u8(13) || c == u8(10)) { return line_end(b, at); } else { unit };
        if (i >= max_headers) { return fail(i32(-1)); } else { unit };
        let value_at = if (i != usize(0) && is_blank(c)) {
            phr_put_name(headers, i, false, usize(0), usize(0));
            ok_at(at)
        } else {
            let name = parse_token(b, at, u8(58));
            if (name@ret != i32(0)) { return fail(name@ret); } else { unit };
            phr_put_name(headers, i, true, name@start, name@size);
            if (name@size == usize(0)) { return fail(i32(-1)); } else { unit };
            skip_blanks(b, next(name@at))
        };
        if (value_at@ret != i32(0)) { return value_at; } else { unit };
        let value = get_token_to_eol(b, value_at@at);
        if (value@ret != i32(0)) { return fail(value@ret); } else { unit };
        phr_put_value(headers, i, value@start, trim_end(b, value@start, value@size));
        store(num_headers, i + usize(1));
        continue(value@at, i + usize(1));
    }
}

fn parse_request(b: span<read,u8>, line: ref<write,Line>, headers: ref<write,Headers>, num_headers: ref<write,usize>, max_headers: usize) -> Step {
    if (len(b) == usize(0)) { return fail(i32(-2)); } else { unit };
    let first = line_end(b, usize(0));
    if (first@ret != i32(0)) { return first; } else { unit };
    let method = parse_token(b, first@at, u8(32));
    if (method@ret != i32(0)) { return fail(method@ret); } else { unit };
    store(line@method_set, true);
    store(line@method, method@start);
    store(line@method_len, method@size);
    let path_at = skip_spaces(b, method@at);
    if (path_at@ret != i32(0)) { return path_at; } else { unit };
    let path = advance_token(b, path_at@at);
    if (path@ret != i32(0)) { return fail(path@ret); } else { unit };
    store(line@path_set, true);
    store(line@path, path@start);
    store(line@path_len, path@size);
    let version_at = skip_spaces(b, path@at);
    if (version_at@ret != i32(0)) { return version_at; } else { unit };
    if (method@size == usize(0) || path@size == usize(0)) { return fail(i32(-1)); } else { unit };
    let v = parse_http_version(b, version_at@at, line);
    if (v@ret != i32(0)) { return v; } else { unit };
    let end = line_end(b, v@at);
    if (end@ret != i32(0)) { return end; } else { unit };
    if (end@at == v@at) { return fail(i32(-1)); } else { unit };
    parse_headers(b, end@at, headers, num_headers, max_headers)
}

// PARSE_INT_3: status has the digits that were read, also at a failure.
fn parse_status(b: span<read,u8>, from: usize, line: ref<write,Line>) -> Step {
    loop (i = usize(0), mul = i32(100), sum = i32(0)) {
        if (i < usize(3)) {
            assert(from < usize(18446744073709551612));
            let d = digit(char_at(b, from + i));
            if (d < i32(0)) { return fail(i32(-1)); } else { unit };
            assert(mul >= i32(0)); assert(mul <= i32(100)); assert(d <= i32(9));
            assert(sum >= i32(0)); assert(sum <= i32(1000));
            let s = sum + { d * mul };
            store(line@status, s);
            continue(i + usize(1), mul / i32(10), s);
        } else {
            assert(from < usize(18446744073709551612));
            return ok_at(from + usize(3));
        }
    }
}
// The message without the spaces before it.
fn trim_start(b: span<read,u8>, line: ref<write,Line>) -> unit {
    loop (at = read(line@msg), n = read(line@msg_len)) {
        if (n > usize(0) && char_at(b, at) == u8(32)) { continue(next(at), n - usize(1)); } else {
            store(line@msg, at);
            store(line@msg_len, n);
            return unit;
        }
    }
}
fn parse_response(b: span<read,u8>, line: ref<write,Line>, headers: ref<write,Headers>, num_headers: ref<write,usize>, max_headers: usize) -> Step {
    let v = parse_http_version(b, usize(0), line);
    if (v@ret != i32(0)) { return v; } else { unit };
    if (char_at(b, v@at) != u8(32)) { return fail(i32(-1)); } else { unit };
    let status_at = skip_spaces(b, v@at);
    if (status_at@ret != i32(0)) { return status_at; } else { unit };
    let n = len(b);
    let at = status_at@at;
    assert(at <= n);
    if ({ n - at } < usize(4)) { return fail(i32(-2)); } else { unit };
    let status = parse_status(b, at, line);
    if (status@ret != i32(0)) { return status; } else { unit };
    let msg = get_token_to_eol(b, status@at);
    if (msg@ret != i32(0)) { return fail(msg@ret); } else { unit };
    store(line@msg_set, true);
    store(line@msg, msg@start);
    store(line@msg_len, msg@size);
    if (msg@size != usize(0)) {
        if (char_at(b, msg@start) == u8(32)) { trim_start(b, line) } else { return fail(i32(-1)); }
    } else { unit };
    parse_headers(b, msg@at, headers, num_headers, max_headers)
}

// Did the end come, by the test that goes on from last_len? 0: go on to parse.
fn check_complete(b: span<read,u8>, last_len: usize) -> i32 { if (last_len == usize(0)) { i32(0) } else { is_complete(b, last_len) } }

// The entries give 0 and the place after the headers, or -1 or -2. The caller of C
// gets the place as an int, as the original casts it, in entry_p1.c.
export(c) fn phr_parse_request_pk(nonnull b: span<read,u8>, last_len: usize, max_headers: usize, nonnull headers: ref<write,Headers>, nonnull num_headers: ref<write,usize>, nonnull at: ref<write,usize>, nonnull method_set: ref<write,bool>, nonnull method: ref<write,usize>, nonnull method_len: ref<write,usize>, nonnull path_set: ref<write,bool>, nonnull path: ref<write,usize>, nonnull path_len: ref<write,usize>, nonnull minor_version: ref<write,i32>) -> i32 {
    store(num_headers, usize(0));
    let line = no_line();
    let r = check_complete(b, last_len);
    let s = if (r != i32(0)) { fail(r) } else { loan_write(line) { |w| parse_request(b, w, headers, num_headers, max_headers) } };
    store(at, s@at);
    store(method_set, line@method_set);
    store(method, line@method);
    store(method_len, line@method_len);
    store(path_set, line@path_set);
    store(path, line@path);
    store(path_len, line@path_len);
    store(minor_version, line@minor);
    s@ret
}
export(c) fn phr_parse_response_pk(nonnull b: span<read,u8>, last_len: usize, max_headers: usize, nonnull headers: ref<write,Headers>, nonnull num_headers: ref<write,usize>, nonnull at: ref<write,usize>, nonnull minor_version: ref<write,i32>, nonnull status: ref<write,i32>, nonnull msg_set: ref<write,bool>, nonnull msg: ref<write,usize>, nonnull msg_len: ref<write,usize>) -> i32 {
    store(num_headers, usize(0));
    let line = no_line();
    let r = check_complete(b, last_len);
    let s = if (r != i32(0)) { fail(r) } else { loan_write(line) { |w| parse_response(b, w, headers, num_headers, max_headers) } };
    store(at, s@at);
    store(minor_version, line@minor);
    store(status, line@status);
    store(msg_set, line@msg_set);
    store(msg, line@msg);
    store(msg_len, line@msg_len);
    s@ret
}
export(c) fn phr_parse_headers_pk(nonnull b: span<read,u8>, last_len: usize, max_headers: usize, nonnull headers: ref<write,Headers>, nonnull num_headers: ref<write,usize>, nonnull at: ref<write,usize>) -> i32 {
    store(num_headers, usize(0));
    let r = check_complete(b, last_len);
    let s = if (r != i32(0)) { fail(r) } else { parse_headers(b, usize(0), headers, num_headers, max_headers) };
    store(at, s@at);
    s@ret
}
fn no_line() -> Line {
    Line { method_set: false, method: usize(0), method_len: usize(0), path_set: false, path: usize(0), path_len: usize(0), minor: i32(-1), status: i32(0), msg_set: false, msg: usize(0), msg_len: usize(0) }
}

// ---- The decoder of the chunked encoding. The states have the numbers of the original:
// 0 IN_CHUNK_SIZE, 1 IN_CHUNK_EXT, 2 IN_CHUNK_DATA, 3 IN_CHUNK_CRLF,
// 4 IN_TRAILERS_LINE_HEAD, 5 IN_TRAILERS_LINE_MIDDLE.
fn decode_hex(c: u8) -> i32 {
    if (c >= u8(48) && c <= u8(57)) { return i32(c) - i32(48); } else { unit };
    if (c >= u8(65) && c <= u8(70)) { return i32(c) - i32(55); } else { unit };
    if (c >= u8(97) && c <= u8(102)) { i32(c) - i32(87) } else { i32(-1) }
}
// for (;; ++src) { if (src == bufsz) goto Exit; if (buf[src] == '\012') break; }
fn find_lf(b: span<read,u8>, from: usize) -> usize {
    loop (src = from) {
        if (src < len(b)) { if (read(element(b, src)) == u8(10)) { return src; } else { continue(src + usize(1)); } } else { return src; }
    }
}
fn skip_cr(b: span<read,u8>, from: usize) -> usize {
    loop (src = from) {
        if (src < len(b)) { if (read(element(b, src)) == u8(13)) { continue(src + usize(1)); } else { return src; } } else { return src; }
    }
}
// The digits of a size. ret: 0 the size ends at at, -2 the input ends, -1 wrong.
fn chunk_size(b: span<read,u8>, from: usize, left: ref<write,usize>, hex_count: ref<write,u8>) -> Step {
    loop (src = from) {
        if (src >= len(b)) { return Step { at: src, ret: i32(-2) }; } else { unit };
        let v = decode_hex(char_at(b, src));
        let count = read(hex_count);
        if (v < i32(0)) { return Step { at: src, ret: if (count == u8(0)) { i32(-1) } else { i32(0) } }; } else { unit };
        if (count >= u8(16)) { return Step { at: src, ret: i32(-1) }; } else { unit };
        let l = read(left);
        assert(l < usize(1152921504606846976));
        let d = usize(v);
        assert(d < usize(16));
        let more = { l * usize(16) } + d;
        store(left, more);
        store(hex_count, count + u8(1));
        continue(next(src));
    }
}
// if (dst != src) memmove(buf + dst, buf + src, n)
fn move_down(b: span<write,u8>, dst: usize, src: usize, n: usize) -> unit {
    if (dst == src) { return unit; } else { unit };
    let l = len(b);
    assert(src <= l);
    assert(dst <= l);
    let from_room = l - src;
    let to_room = l - dst;
    assert(n <= from_room);
    assert(n <= to_room);
    copy_elements(subspan(b, dst, n), subspan(b, src, n))
}
fn finish(b: span<write,u8>, dst: usize, src: usize, bufsz: ref<write,usize>, ret: i32) -> i32 {
    let n = len(b);
    assert(src <= n);
    move_down(b, dst, src, n - src);
    store(bufsz, dst);
    ret
}
// 0: the end was found, and rest is how much was not decoded. Else -1 or -2.
export(c) fn phr_decode_chunked_pk(nonnull b: span<write,u8>, nonnull left: ref<write,usize>, consume_trailer: bool, nonnull hex_count: ref<write,u8>, nonnull state: ref<write,u8>, nonnull bufsz: ref<write,usize>, nonnull rest: ref<write,usize>) -> i32 {
    let n = len(b);
    loop (dst = usize(0), src = usize(0)) {
        let st = read(state);
        if (st == u8(0)) {
            let s = chunk_size(b, src, left, hex_count);
            if (s@ret != i32(0)) { return finish(b, dst, s@at, bufsz, s@ret); } else { unit };
            store(hex_count, u8(0));
            store(state, u8(1));
            continue(dst, s@at);
        } else { unit };
        if (st == u8(1)) {
            let lf = find_lf(b, src);
            if (lf >= n) { return finish(b, dst, lf, bufsz, i32(-2)); } else { unit };
            if (read(left) == usize(0)) {
                if (consume_trailer) { store(state, u8(4)); continue(dst, lf + usize(1)); } else {
                    store(rest, n - { lf + usize(1) });
                    return finish(b, dst, lf + usize(1), bufsz, i32(0));
                }
            } else { unit };
            store(state, u8(2));
            continue(dst, lf + usize(1));
        } else { unit };
        if (st == u8(2)) {
            assert(src <= n);
            let avail = n - src;
            let l = read(left);
            let size = if (avail < l) { avail } else { l };
            move_down(b, dst, src, size);
            assert(dst <= src);
            assert(size <= avail);
            store(left, l - size);
            if (avail < l) { return finish(b, dst + size, n, bufsz, i32(-2)); } else { unit };
            store(state, u8(3));
            continue(dst + size, src + size);
        } else { unit };
        if (st == u8(3)) {
            let at = skip_cr(b, src);
            if (at >= n) { return finish(b, dst, at, bufsz, i32(-2)); } else { unit };
            if (read(element(b, at)) != u8(10)) { return finish(b, dst, at, bufsz, i32(-1)); } else { unit };
            store(state, u8(0));
            continue(dst, at + usize(1));
        } else { unit };
        if (st == u8(4)) {
            let at = skip_cr(b, src);
            if (at >= n) { return finish(b, dst, at, bufsz, i32(-2)); } else { unit };
            if (read(element(b, at)) == u8(10)) {
                store(rest, n - { at + usize(1) });
                return finish(b, dst, at + usize(1), bufsz, i32(0));
            } else { unit };
            store(state, u8(5));
            continue(dst, at + usize(1));
        } else { unit };
        assert(st == u8(5));
        let lf = find_lf(b, src);
        if (lf >= n) { return finish(b, dst, lf, bufsz, i32(-2)); } else { unit };
        store(state, u8(4));
        continue(dst, lf + usize(1));
    }
}
export(c) fn phr_decode_chunked_is_in_data_pk(state: u8) -> bool { state == u8(2) }
// picohttpparser (Copyright (c) 2009-2014 Kazuho Oku, Tokuhiro Matsuno, Daisuke
// Murase, Shigeo Mitsunari; MIT), 066d2b1e, copied to Pank (P1): the functions, the
// order of the checks and the states are those of the original. A pointer into the
// input is a position in b. A result of NULL with *ret is a Step_b whose ret is not 0.
// The path for SSE4.2 is not here.
struct Step_b { at: usize, ret: i32 }
struct Token_b { at: usize, ret: i32, start: usize, size: usize }
// What the caller of C gets. A name that was not set (NULL) has set = false.
struct Line_b {
    method_set: bool, method: usize, method_len: usize,
    path_set: bool, path: usize, path_len: usize,
    minor: i32, status: i32,
    msg_set: bool, msg: usize, msg_len: usize
}

// The headers stay in the array of the caller of C, which Pank cannot take.

fn ok_at_b(at: usize) -> Step_b { Step_b { at: at, ret: i32(0) } }
fn fail_b(ret: i32) -> Step_b { Step_b { at: usize(0), ret: ret } }
fn no_token_b(ret: i32) -> Token_b { Token_b { at: usize(0), ret: ret, start: usize(0), size: usize(0) } }
// The character at a place that the original reads without a test.
fn char_at_b(b: span<read,u8>, at: usize) -> u8 { let n = len(b); assert(at < n); read(element(b, at)) }
fn next_b(at: usize) -> usize { assert(at < usize(18446744073709551615)); at + usize(1) }

// IS_PRINTABLE_ASCII
fn is_printable_b(c: u8) -> bool { c >= u8(32) && c <= u8(126) }
fn is_ctl_b(c: u8) -> bool { { c < u8(32) && c != u8(9) } || c == u8(127) }
// token_char_map
fn is_token_char_b(c: u8) -> bool {
    { c >= u8(97) && c <= u8(122) } || { c >= u8(65) && c <= u8(90) } || { c >= u8(48) && c <= u8(57) }
        || c == u8(45) || c == u8(33) || { c >= u8(35) && c <= u8(39) } || c == u8(42) || c == u8(43) || c == u8(46)
        || { c >= u8(94) && c <= u8(96) } || c == u8(124) || c == u8(126)
}

// EXPECT_CHAR
fn expect_char_b(b: span<read,u8>, at: usize, c: u8) -> Step_b {
    if (at < len(b)) { if (read(element(b, at)) == c) { ok_at_b(at + usize(1)) } else { fail_b(i32(-1)) } } else { fail_b(i32(-2)) }
}
// One line end: CR LF or LF. If there is none, at does not move.
fn line_end_b(b: span<read,u8>, at: usize) -> Step_b {
    let c = char_at_b(b, at);
    if (c == u8(13)) { return expect_char_b(b, next_b(at), u8(10)); } else { unit };
    if (c == u8(10)) { ok_at_b(next_b(at)) } else { ok_at_b(at) }
}
// do { ++buf; CHECK_EOF(); } while (*buf == ' ')
fn skip_spaces_b(b: span<read,u8>, from: usize) -> Step_b {
    loop (at = next_b(from)) {
        if (at < len(b)) {
            if (read(element(b, at)) == u8(32)) { continue(at + usize(1)); } else { return ok_at_b(at); }
        } else { return fail_b(i32(-2)); }
    }
}
// ADVANCE_TOKEN
fn advance_token_b(b: span<read,u8>, from: usize) -> Token_b {
    loop (at = from) {
        if (at < len(b)) {
            let c = read(element(b, at));
            if (c == u8(32)) { assert(at >= from); return Token_b { at: at, ret: i32(0), start: from, size: at - from }; } else { unit };
            if (is_printable_b(c)) { continue(at + usize(1)); } else { unit };
            if (c < u8(32) || c == u8(127)) { return no_token_b(i32(-1)); } else { continue(at + usize(1)); }
        } else { return no_token_b(i32(-2)); }
    }
}
fn find_ctl_b(b: span<read,u8>, from: usize) -> usize {
    loop (at = from) {
        if (at < len(b)) {
            let c = read(element(b, at));
            if (is_printable_b(c)) { continue(at + usize(1)); } else { unit };
            if (is_ctl_b(c)) { return at; } else { continue(at + usize(1)); }
        } else { return at; }
    }
}
fn get_token_to_eol_b(b: span<read,u8>, from: usize) -> Token_b {
    let at = find_ctl_b(b, from);
    if (at >= len(b)) { return no_token_b(i32(-2)); } else { unit };
    let c = char_at_b(b, at);
    assert(at >= from);
    let size = at - from;
    if (c == u8(13)) {
        let e = expect_char_b(b, next_b(at), u8(10));
        if (e@ret != i32(0)) { return no_token_b(e@ret); } else { unit };
        return Token_b { at: e@at, ret: i32(0), start: from, size: size };
    } else { unit };
    if (c == u8(10)) { Token_b { at: next_b(at), ret: i32(0), start: from, size: size } } else { no_token_b(i32(-1)) }
}

// Go on from last_len: has the end of the headers come?
fn is_complete_b(b: span<read,u8>, last_len: usize) -> i32 {
    loop (at = if (last_len < usize(3)) { usize(0) } else { last_len - usize(3) }, ret_cnt = u8(0)) {
        if (at < len(b)) {
            let c = read(element(b, at));
            let e = if (c == u8(13)) { expect_char_b(b, at + usize(1), u8(10)) } else { ok_at_b(at + usize(1)) };
            if (e@ret != i32(0)) { return e@ret; } else { unit };
            if (c == u8(13) || c == u8(10)) {
                if (ret_cnt == u8(1)) { return i32(0); } else { continue(e@at, u8(1)); }
            } else { continue(e@at, u8(0)); }
        } else { return i32(-2); }
    }
}

// PARSE_INT: the digit_b, or -1.
fn digit_b(c: u8) -> i32 { if (c < u8(48) || c > u8(57)) { i32(-1) } else { i32(c) - i32(48) } }

fn parse_token_b(b: span<read,u8>, from: usize, next_char: u8) -> Token_b {
    loop (at = from) {
        if (at < len(b)) {
            let c = read(element(b, at));
            if (c == next_char) { assert(at >= from); return Token_b { at: at, ret: i32(0), start: from, size: at - from }; } else { unit };
            if (is_token_char_b(c)) { continue(at + usize(1)); } else { return no_token_b(i32(-1)); }
        } else { return no_token_b(i32(-2)); }
    }
}
fn expect_no_check_b(b: span<read,u8>, s: Step_b, c: u8) -> Step_b {
    if (s@ret != i32(0)) { return s; } else { unit };
    if (char_at_b(b, s@at) == c) { ok_at_b(next_b(s@at)) } else { fail_b(i32(-1)) }
}
fn parse_http_version_b(b: span<read,u8>, from: usize, line: ref<write,Line_b>) -> Step_b {
    let n = len(b);
    assert(from <= n);
    if ({ n - from } < usize(9)) { return fail_b(i32(-2)); } else { unit };
    let h = expect_no_check_b(b, ok_at_b(from), u8(72));
    let ht = expect_no_check_b(b, h, u8(84));
    let htt = expect_no_check_b(b, ht, u8(84));
    let http = expect_no_check_b(b, htt, u8(80));
    let slash = expect_no_check_b(b, http, u8(47));
    let one = expect_no_check_b(b, slash, u8(49));
    let dot = expect_no_check_b(b, one, u8(46));
    if (dot@ret != i32(0)) { return dot; } else { unit };
    let d = digit_b(char_at_b(b, dot@at));
    if (d < i32(0)) { return fail_b(i32(-1)); } else { unit };
    store(line@minor, d);
    ok_at_b(next_b(dot@at))
}

fn is_blank_b(c: u8) -> bool { c == u8(32) || c == u8(9) }
fn skip_blanks_b(b: span<read,u8>, from: usize) -> Step_b {
    loop (at = from) {
        if (at < len(b)) {
            if (is_blank_b(read(element(b, at)))) { continue(at + usize(1)); } else { return ok_at_b(at); }
        } else { return fail_b(i32(-2)); }
    }
}
// The size of a value without the spaces and tabs at its end.
fn trim_end_b(b: span<read,u8>, start: usize, size: usize) -> usize {
    loop (n = size) {
        if (n > usize(0)) {
            let i = n - usize(1);
            let l = len(b);
            assert(start < l);
            let room = l - start;
            assert(i < room);
            if (is_blank_b(read(element(b, start + i)))) { continue(i); } else { return n; }
        } else { return n; }
    }
}
fn parse_headers_b(b: span<read,u8>, from: usize, headers: ref<write,Headers>, num_headers: ref<write,usize>, max_headers: usize) -> Step_b {
    loop (at = from, i = read(num_headers)) {
        if (at >= len(b)) { return fail_b(i32(-2)); } else { unit };
        let c = char_at_b(b, at);
        if (c == u8(13) || c == u8(10)) { return line_end_b(b, at); } else { unit };
        if (i >= max_headers) { return fail_b(i32(-1)); } else { unit };
        let value_at = if (i != usize(0) && is_blank_b(c)) {
            phr_put_name(headers, i, false, usize(0), usize(0));
            ok_at_b(at)
        } else {
            let name = parse_token_b(b, at, u8(58));
            if (name@ret != i32(0)) { return fail_b(name@ret); } else { unit };
            phr_put_name(headers, i, true, name@start, name@size);
            if (name@size == usize(0)) { return fail_b(i32(-1)); } else { unit };
            skip_blanks_b(b, next_b(name@at))
        };
        if (value_at@ret != i32(0)) { return value_at; } else { unit };
        let value = get_token_to_eol_b(b, value_at@at);
        if (value@ret != i32(0)) { return fail_b(value@ret); } else { unit };
        phr_put_value(headers, i, value@start, trim_end_b(b, value@start, value@size));
        store(num_headers, i + usize(1));
        continue(value@at, i + usize(1));
    }
}

fn parse_request_b(b: span<read,u8>, line: ref<write,Line_b>, headers: ref<write,Headers>, num_headers: ref<write,usize>, max_headers: usize) -> Step_b {
    if (len(b) == usize(0)) { return fail_b(i32(-2)); } else { unit };
    let first = line_end_b(b, usize(0));
    if (first@ret != i32(0)) { return first; } else { unit };
    let method = parse_token_b(b, first@at, u8(32));
    if (method@ret != i32(0)) { return fail_b(method@ret); } else { unit };
    store(line@method_set, true);
    store(line@method, method@start);
    store(line@method_len, method@size);
    let path_at = skip_spaces_b(b, method@at);
    if (path_at@ret != i32(0)) { return path_at; } else { unit };
    let path = advance_token_b(b, path_at@at);
    if (path@ret != i32(0)) { return fail_b(path@ret); } else { unit };
    store(line@path_set, true);
    store(line@path, path@start);
    store(line@path_len, path@size);
    let version_at = skip_spaces_b(b, path@at);
    if (version_at@ret != i32(0)) { return version_at; } else { unit };
    if (method@size == usize(0) || path@size == usize(0)) { return fail_b(i32(-1)); } else { unit };
    let v = parse_http_version_b(b, version_at@at, line);
    if (v@ret != i32(0)) { return v; } else { unit };
    let end = line_end_b(b, v@at);
    if (end@ret != i32(0)) { return end; } else { unit };
    if (end@at == v@at) { return fail_b(i32(-1)); } else { unit };
    parse_headers_b(b, end@at, headers, num_headers, max_headers)
}

// PARSE_INT_3: status has the digits that were read, also at a failure.
fn parse_status_b(b: span<read,u8>, from: usize, line: ref<write,Line_b>) -> Step_b {
    loop (i = usize(0), mul = i32(100), sum = i32(0)) {
        if (i < usize(3)) {
            assert(from < usize(18446744073709551612));
            let d = digit_b(char_at_b(b, from + i));
            if (d < i32(0)) { return fail_b(i32(-1)); } else { unit };
            assert(mul >= i32(0)); assert(mul <= i32(100)); assert(d <= i32(9));
            assert(sum >= i32(0)); assert(sum <= i32(1000));
            let s = sum + { d * mul };
            store(line@status, s);
            continue(i + usize(1), mul / i32(10), s);
        } else {
            assert(from < usize(18446744073709551612));
            return ok_at_b(from + usize(3));
        }
    }
}
// The message without the spaces before it.
fn trim_start_b(b: span<read,u8>, line: ref<write,Line_b>) -> unit {
    loop (at = read(line@msg), n = read(line@msg_len)) {
        if (n > usize(0) && char_at_b(b, at) == u8(32)) { continue(next_b(at), n - usize(1)); } else {
            store(line@msg, at);
            store(line@msg_len, n);
            return unit;
        }
    }
}
fn parse_response_b(b: span<read,u8>, line: ref<write,Line_b>, headers: ref<write,Headers>, num_headers: ref<write,usize>, max_headers: usize) -> Step_b {
    let v = parse_http_version_b(b, usize(0), line);
    if (v@ret != i32(0)) { return v; } else { unit };
    if (char_at_b(b, v@at) != u8(32)) { return fail_b(i32(-1)); } else { unit };
    let status_at = skip_spaces_b(b, v@at);
    if (status_at@ret != i32(0)) { return status_at; } else { unit };
    let n = len(b);
    let at = status_at@at;
    assert(at <= n);
    if ({ n - at } < usize(4)) { return fail_b(i32(-2)); } else { unit };
    let status = parse_status_b(b, at, line);
    if (status@ret != i32(0)) { return status; } else { unit };
    let msg = get_token_to_eol_b(b, status@at);
    if (msg@ret != i32(0)) { return fail_b(msg@ret); } else { unit };
    store(line@msg_set, true);
    store(line@msg, msg@start);
    store(line@msg_len, msg@size);
    if (msg@size != usize(0)) {
        if (char_at_b(b, msg@start) == u8(32)) { trim_start_b(b, line) } else { return fail_b(i32(-1)); }
    } else { unit };
    parse_headers_b(b, msg@at, headers, num_headers, max_headers)
}

// Did the end come, by the test that goes on from last_len? 0: go on to parse.
fn check_complete_b(b: span<read,u8>, last_len: usize) -> i32 { if (last_len == usize(0)) { i32(0) } else { is_complete_b(b, last_len) } }

// The entries give 0 and the place after the headers, or -1 or -2. The caller of C
// gets the place as an int, as the original casts it, in entry_p1.c.
export(c) fn phr_parse_request_pk_b(nonnull b: span<read,u8>, last_len: usize, max_headers: usize, nonnull headers: ref<write,Headers>, nonnull num_headers: ref<write,usize>, nonnull at: ref<write,usize>, nonnull method_set: ref<write,bool>, nonnull method: ref<write,usize>, nonnull method_len: ref<write,usize>, nonnull path_set: ref<write,bool>, nonnull path: ref<write,usize>, nonnull path_len: ref<write,usize>, nonnull minor_version: ref<write,i32>) -> i32 {
    store(num_headers, usize(0));
    let line = no_line_b();
    let r = check_complete_b(b, last_len);
    let s = if (r != i32(0)) { fail_b(r) } else { loan_write(line) { |w| parse_request_b(b, w, headers, num_headers, max_headers) } };
    store(at, s@at);
    store(method_set, line@method_set);
    store(method, line@method);
    store(method_len, line@method_len);
    store(path_set, line@path_set);
    store(path, line@path);
    store(path_len, line@path_len);
    store(minor_version, line@minor);
    s@ret
}
export(c) fn phr_parse_response_pk_b(nonnull b: span<read,u8>, last_len: usize, max_headers: usize, nonnull headers: ref<write,Headers>, nonnull num_headers: ref<write,usize>, nonnull at: ref<write,usize>, nonnull minor_version: ref<write,i32>, nonnull status: ref<write,i32>, nonnull msg_set: ref<write,bool>, nonnull msg: ref<write,usize>, nonnull msg_len: ref<write,usize>) -> i32 {
    store(num_headers, usize(0));
    let line = no_line_b();
    let r = check_complete_b(b, last_len);
    let s = if (r != i32(0)) { fail_b(r) } else { loan_write(line) { |w| parse_response_b(b, w, headers, num_headers, max_headers) } };
    store(at, s@at);
    store(minor_version, line@minor);
    store(status, line@status);
    store(msg_set, line@msg_set);
    store(msg, line@msg);
    store(msg_len, line@msg_len);
    s@ret
}
export(c) fn phr_parse_headers_pk_b(nonnull b: span<read,u8>, last_len: usize, max_headers: usize, nonnull headers: ref<write,Headers>, nonnull num_headers: ref<write,usize>, nonnull at: ref<write,usize>) -> i32 {
    store(num_headers, usize(0));
    let r = check_complete_b(b, last_len);
    let s = if (r != i32(0)) { fail_b(r) } else { parse_headers_b(b, usize(0), headers, num_headers, max_headers) };
    store(at, s@at);
    s@ret
}
fn no_line_b() -> Line_b {
    Line_b { method_set: false, method: usize(0), method_len: usize(0), path_set: false, path: usize(0), path_len: usize(0), minor: i32(-1), status: i32(0), msg_set: false, msg: usize(0), msg_len: usize(0) }
}

// ---- The decoder of the chunked encoding. The states have the numbers of the original:
// 0 IN_CHUNK_SIZE, 1 IN_CHUNK_EXT, 2 IN_CHUNK_DATA, 3 IN_CHUNK_CRLF,
// 4 IN_TRAILERS_LINE_HEAD, 5 IN_TRAILERS_LINE_MIDDLE.
fn decode_hex_b(c: u8) -> i32 {
    if (c >= u8(48) && c <= u8(57)) { return i32(c) - i32(48); } else { unit };
    if (c >= u8(65) && c <= u8(70)) { return i32(c) - i32(55); } else { unit };
    if (c >= u8(97) && c <= u8(102)) { i32(c) - i32(87) } else { i32(-1) }
}
// for (;; ++src) { if (src == bufsz) goto Exit; if (buf[src] == '\012') break; }
fn find_lf_b(b: span<read,u8>, from: usize) -> usize {
    loop (src = from) {
        if (src < len(b)) { if (read(element(b, src)) == u8(10)) { return src; } else { continue(src + usize(1)); } } else { return src; }
    }
}
fn skip_cr_b(b: span<read,u8>, from: usize) -> usize {
    loop (src = from) {
        if (src < len(b)) { if (read(element(b, src)) == u8(13)) { continue(src + usize(1)); } else { return src; } } else { return src; }
    }
}
// The digits of a size. ret: 0 the size ends at at, -2 the input ends, -1 wrong.
fn chunk_size_b(b: span<read,u8>, from: usize, left: ref<write,usize>, hex_count: ref<write,u8>) -> Step_b {
    loop (src = from) {
        if (src >= len(b)) { return Step_b { at: src, ret: i32(-2) }; } else { unit };
        let v = decode_hex_b(char_at_b(b, src));
        let count = read(hex_count);
        if (v < i32(0)) { return Step_b { at: src, ret: if (count == u8(0)) { i32(-1) } else { i32(0) } }; } else { unit };
        if (count >= u8(16)) { return Step_b { at: src, ret: i32(-1) }; } else { unit };
        let l = read(left);
        assert(l < usize(1152921504606846976));
        let d = usize(v);
        assert(d < usize(16));
        let more = { l * usize(16) } + d;
        store(left, more);
        store(hex_count, count + u8(1));
        continue(next_b(src));
    }
}
// if (dst != src) memmove(buf + dst, buf + src, n)
fn move_down_b(b: span<write,u8>, dst: usize, src: usize, n: usize) -> unit {
    if (dst == src) { return unit; } else { unit };
    let l = len(b);
    assert(src <= l);
    assert(dst <= l);
    let from_room = l - src;
    let to_room = l - dst;
    assert(n <= from_room);
    assert(n <= to_room);
    copy_elements(subspan(b, dst, n), subspan(b, src, n))
}
fn finish_b(b: span<write,u8>, dst: usize, src: usize, bufsz: ref<write,usize>, ret: i32) -> i32 {
    let n = len(b);
    assert(src <= n);
    move_down_b(b, dst, src, n - src);
    store(bufsz, dst);
    ret
}
// 0: the end was found, and rest is how much was not decoded. Else -1 or -2.
export(c) fn phr_decode_chunked_pk_b(nonnull b: span<write,u8>, nonnull left: ref<write,usize>, consume_trailer: bool, nonnull hex_count: ref<write,u8>, nonnull state: ref<write,u8>, nonnull bufsz: ref<write,usize>, nonnull rest: ref<write,usize>) -> i32 {
    let n = len(b);
    loop (dst = usize(0), src = usize(0)) {
        let st = read(state);
        if (st == u8(0)) {
            let s = chunk_size_b(b, src, left, hex_count);
            if (s@ret != i32(0)) { return finish_b(b, dst, s@at, bufsz, s@ret); } else { unit };
            store(hex_count, u8(0));
            store(state, u8(1));
            continue(dst, s@at);
        } else { unit };
        if (st == u8(1)) {
            let lf = find_lf_b(b, src);
            if (lf >= n) { return finish_b(b, dst, lf, bufsz, i32(-2)); } else { unit };
            if (read(left) == usize(0)) {
                if (consume_trailer) { store(state, u8(4)); continue(dst, lf + usize(1)); } else {
                    store(rest, n - { lf + usize(1) });
                    return finish_b(b, dst, lf + usize(1), bufsz, i32(0));
                }
            } else { unit };
            store(state, u8(2));
            continue(dst, lf + usize(1));
        } else { unit };
        if (st == u8(2)) {
            assert(src <= n);
            let avail = n - src;
            let l = read(left);
            let size = if (avail < l) { avail } else { l };
            move_down_b(b, dst, src, size);
            assert(dst <= src);
            assert(size <= avail);
            store(left, l - size);
            if (avail < l) { return finish_b(b, dst + size, n, bufsz, i32(-2)); } else { unit };
            store(state, u8(3));
            continue(dst + size, src + size);
        } else { unit };
        if (st == u8(3)) {
            let at = skip_cr_b(b, src);
            if (at >= n) { return finish_b(b, dst, at, bufsz, i32(-2)); } else { unit };
            if (read(element(b, at)) != u8(10)) { return finish_b(b, dst, at, bufsz, i32(-1)); } else { unit };
            store(state, u8(0));
            continue(dst, at + usize(1));
        } else { unit };
        if (st == u8(4)) {
            let at = skip_cr_b(b, src);
            if (at >= n) { return finish_b(b, dst, at, bufsz, i32(-2)); } else { unit };
            if (read(element(b, at)) == u8(10)) {
                store(rest, n - { at + usize(1) });
                return finish_b(b, dst, at + usize(1), bufsz, i32(0));
            } else { unit };
            store(state, u8(5));
            continue(dst, at + usize(1));
        } else { unit };
        assert(st == u8(5));
        let lf = find_lf_b(b, src);
        if (lf >= n) { return finish_b(b, dst, lf, bufsz, i32(-2)); } else { unit };
        store(state, u8(4));
        continue(dst, lf + usize(1));
    }
}
export(c) fn phr_decode_chunked_is_in_data_pk_b(state: u8) -> bool { state == u8(2) }
