struct Step_0 { at: usize, ret: i32 }
struct Token_0 { at: usize, ret: i32, start: usize, size: usize }
struct Line_0 {
    method_set: bool, method: usize, method_len: usize,
    path_set: bool, path: usize, path_len: usize,
    minor: i32, status: i32,
    msg_set: bool, msg: usize, msg_len: usize
}
extern(c, struct phr_out_0) type Headers_0;
unchecked extern(c) fn phr_put_name_0(to: ref<write,Headers_0>, i: usize, set: bool, at: usize, size: usize) -> unit;
unchecked extern(c) fn phr_put_value_0(to: ref<write,Headers_0>, i: usize, at: usize, size: usize) -> unit;
fn ok_at_0(at: usize) -> Step_0 { Step_0 { at: at, ret: i32(0) } }
fn fail_0(ret: i32) -> Step_0 { Step_0 { at: usize(0), ret: ret } }
fn no_token_0(ret: i32) -> Token_0 { Token_0 { at: usize(0), ret: ret, start: usize(0), size: usize(0) } }
fn char_at_0(b: span<read,u8>, at: usize) -> u8 { let n = len(b); assert(at < n); read(element(b, at)) }
fn next_0(at: usize) -> usize { assert(at < usize(18446744073709551615)); at + usize(1) }
fn is_printable_0(c: u8) -> bool { c >= u8(32) && c <= u8(126) }
fn is_ctl_0(c: u8) -> bool { { c < u8(32) && c != u8(9) } || c == u8(127) }
fn is_token_char_0(c: u8) -> bool {
    { c >= u8(97) && c <= u8(122) } || { c >= u8(65) && c <= u8(90) } || { c >= u8(48) && c <= u8(57) }
        || c == u8(45) || c == u8(33) || { c >= u8(35) && c <= u8(39) } || c == u8(42) || c == u8(43) || c == u8(46)
        || { c >= u8(94) && c <= u8(96) } || c == u8(124) || c == u8(126)
}
fn expect_char_0(b: span<read,u8>, at: usize, c: u8) -> Step_0 {
    if (at < len(b)) { if (read(element(b, at)) == c) { ok_at_0(at + usize(1)) } else { fail_0(i32(-1)) } } else { fail_0(i32(-2)) }
}
fn line_end_0(b: span<read,u8>, at: usize) -> Step_0 {
    let c = char_at_0(b, at);
    if (c == u8(13)) { return expect_char_0(b, next_0(at), u8(10)); } else { unit };
    if (c == u8(10)) { ok_at_0(next_0(at)) } else { ok_at_0(at) }
}
fn skip_spaces_0(b: span<read,u8>, from: usize) -> Step_0 {
    loop (at = next_0(from)) {
        if (at < len(b)) {
            if (read(element(b, at)) == u8(32)) { continue(at + usize(1)); } else { return ok_at_0(at); }
        } else { return fail_0(i32(-2)); }
    }
}
fn advance_token_0(b: span<read,u8>, from: usize) -> Token_0 {
    loop (at = from) {
        if (at < len(b)) {
            let c = read(element(b, at));
            if (c == u8(32)) { assert(at >= from); return Token_0 { at: at, ret: i32(0), start: from, size: at - from }; } else { unit };
            if (is_printable_0(c)) { continue(at + usize(1)); } else { unit };
            if (c < u8(32) || c == u8(127)) { return no_token_0(i32(-1)); } else { continue(at + usize(1)); }
        } else { return no_token_0(i32(-2)); }
    }
}
fn find_ctl_0(b: span<read,u8>, from: usize) -> usize {
    loop (at = from) {
        if (at < len(b)) {
            let c = read(element(b, at));
            if (is_printable_0(c)) { continue(at + usize(1)); } else { unit };
            if (is_ctl_0(c)) { return at; } else { continue(at + usize(1)); }
        } else { return at; }
    }
}
fn get_token_to_eol_0(b: span<read,u8>, from: usize) -> Token_0 {
    let at = find_ctl_0(b, from);
    if (at >= len(b)) { return no_token_0(i32(-2)); } else { unit };
    let c = char_at_0(b, at);
    assert(at >= from);
    let size = at - from;
    if (c == u8(13)) {
        let e = expect_char_0(b, next_0(at), u8(10));
        if (e@ret != i32(0)) { return no_token_0(e@ret); } else { unit };
        return Token_0 { at: e@at, ret: i32(0), start: from, size: size };
    } else { unit };
    if (c == u8(10)) { Token_0 { at: next_0(at), ret: i32(0), start: from, size: size } } else { no_token_0(i32(-1)) }
}
fn is_complete_0(b: span<read,u8>, last_len: usize) -> i32 {
    loop (at = if (last_len < usize(3)) { usize(0) } else { last_len - usize(3) }, ret_cnt = u8(0)) {
        if (at < len(b)) {
            let c = read(element(b, at));
            let e = if (c == u8(13)) { expect_char_0(b, at + usize(1), u8(10)) } else { ok_at_0(at + usize(1)) };
            if (e@ret != i32(0)) { return e@ret; } else { unit };
            if (c == u8(13) || c == u8(10)) {
                if (ret_cnt == u8(1)) { return i32(0); } else { continue(e@at, u8(1)); }
            } else { continue(e@at, u8(0)); }
        } else { return i32(-2); }
    }
}
fn digit_0(c: u8) -> i32 { if (c < u8(48) || c > u8(57)) { i32(-1) } else { i32(c) - i32(48) } }
fn parse_token_0(b: span<read,u8>, from: usize, next_char: u8) -> Token_0 {
    loop (at = from) {
        if (at < len(b)) {
            let c = read(element(b, at));
            if (c == next_char) { assert(at >= from); return Token_0 { at: at, ret: i32(0), start: from, size: at - from }; } else { unit };
            if (is_token_char_0(c)) { continue(at + usize(1)); } else { return no_token_0(i32(-1)); }
        } else { return no_token_0(i32(-2)); }
    }
}
fn expect_no_check_0(b: span<read,u8>, s: Step_0, c: u8) -> Step_0 {
    if (s@ret != i32(0)) { return s; } else { unit };
    if (char_at_0(b, s@at) == c) { ok_at_0(next_0(s@at)) } else { fail_0(i32(-1)) }
}
fn parse_http_version_0(b: span<read,u8>, from: usize, line: ref<write,Line_0>) -> Step_0 {
    let n = len(b);
    assert(from <= n);
    if ({ n - from } < usize(9)) { return fail_0(i32(-2)); } else { unit };
    let h = expect_no_check_0(b, ok_at_0(from), u8(72));
    let ht = expect_no_check_0(b, h, u8(84));
    let htt = expect_no_check_0(b, ht, u8(84));
    let http = expect_no_check_0(b, htt, u8(80));
    let slash = expect_no_check_0(b, http, u8(47));
    let one = expect_no_check_0(b, slash, u8(49));
    let dot = expect_no_check_0(b, one, u8(46));
    if (dot@ret != i32(0)) { return dot; } else { unit };
    let d = digit_0(char_at_0(b, dot@at));
    if (d < i32(0)) { return fail_0(i32(-1)); } else { unit };
    store(line@minor, d);
    ok_at_0(next_0(dot@at))
}
fn is_blank_0(c: u8) -> bool { c == u8(32) || c == u8(9) }
fn skip_blanks_0(b: span<read,u8>, from: usize) -> Step_0 {
    loop (at = from) {
        if (at < len(b)) {
            if (is_blank_0(read(element(b, at)))) { continue(at + usize(1)); } else { return ok_at_0(at); }
        } else { return fail_0(i32(-2)); }
    }
}
fn trim_end_0(b: span<read,u8>, start: usize, size: usize) -> usize {
    loop (n = size) {
        if (n > usize(0)) {
            let i = n - usize(1);
            let l = len(b);
            assert(start < l);
            let room = l - start;
            assert(i < room);
            if (is_blank_0(read(element(b, start + i)))) { continue(i); } else { return n; }
        } else { return n; }
    }
}
fn parse_headers_0(b: span<read,u8>, from: usize, headers: ref<write,Headers_0>, num_headers: ref<write,usize>, max_headers: usize) -> Step_0 {
    loop (at = from, i = read(num_headers)) {
        if (at >= len(b)) { return fail_0(i32(-2)); } else { unit };
        let c = char_at_0(b, at);
        if (c == u8(13) || c == u8(10)) { return line_end_0(b, at); } else { unit };
        if (i >= max_headers) { return fail_0(i32(-1)); } else { unit };
        let value_at = if (i != usize(0) && is_blank_0(c)) {
            phr_put_name_0(headers, i, false, usize(0), usize(0));
            ok_at_0(at)
        } else {
            let name = parse_token_0(b, at, u8(58));
            if (name@ret != i32(0)) { return fail_0(name@ret); } else { unit };
            phr_put_name_0(headers, i, true, name@start, name@size);
            if (name@size == usize(0)) { return fail_0(i32(-1)); } else { unit };
            skip_blanks_0(b, next_0(name@at))
        };
        if (value_at@ret != i32(0)) { return value_at; } else { unit };
        let value = get_token_to_eol_0(b, value_at@at);
        if (value@ret != i32(0)) { return fail_0(value@ret); } else { unit };
        phr_put_value_0(headers, i, value@start, trim_end_0(b, value@start, value@size));
        store(num_headers, i + usize(1));
        continue(value@at, i + usize(1));
    }
}
fn parse_request_0(b: span<read,u8>, line: ref<write,Line_0>, headers: ref<write,Headers_0>, num_headers: ref<write,usize>, max_headers: usize) -> Step_0 {
    if (len(b) == usize(0)) { return fail_0(i32(-2)); } else { unit };
    let first = line_end_0(b, usize(0));
    if (first@ret != i32(0)) { return first; } else { unit };
    let method = parse_token_0(b, first@at, u8(32));
    if (method@ret != i32(0)) { return fail_0(method@ret); } else { unit };
    store(line@method_set, true);
    store(line@method, method@start);
    store(line@method_len, method@size);
    let path_at = skip_spaces_0(b, method@at);
    if (path_at@ret != i32(0)) { return path_at; } else { unit };
    let path = advance_token_0(b, path_at@at);
    if (path@ret != i32(0)) { return fail_0(path@ret); } else { unit };
    store(line@path_set, true);
    store(line@path, path@start);
    store(line@path_len, path@size);
    let version_at = skip_spaces_0(b, path@at);
    if (version_at@ret != i32(0)) { return version_at; } else { unit };
    if (method@size == usize(0) || path@size == usize(0)) { return fail_0(i32(-1)); } else { unit };
    let v = parse_http_version_0(b, version_at@at, line);
    if (v@ret != i32(0)) { return v; } else { unit };
    let end = line_end_0(b, v@at);
    if (end@ret != i32(0)) { return end; } else { unit };
    if (end@at == v@at) { return fail_0(i32(-1)); } else { unit };
    parse_headers_0(b, end@at, headers, num_headers, max_headers)
}
fn parse_status_0(b: span<read,u8>, from: usize, line: ref<write,Line_0>) -> Step_0 {
    loop (i = usize(0), mul = i32(100), sum = i32(0)) {
        if (i < usize(3)) {
            assert(from < usize(18446744073709551612));
            let d = digit_0(char_at_0(b, from + i));
            if (d < i32(0)) { return fail_0(i32(-1)); } else { unit };
            assert(mul >= i32(0)); assert(mul <= i32(100)); assert(d <= i32(9));
            assert(sum >= i32(0)); assert(sum <= i32(1000));
            let s = sum + { d * mul };
            store(line@status, s);
            continue(i + usize(1), mul / i32(10), s);
        } else {
            assert(from < usize(18446744073709551612));
            return ok_at_0(from + usize(3));
        }
    }
}
fn trim_start_0(b: span<read,u8>, line: ref<write,Line_0>) -> unit {
    loop (at = read(line@msg), n = read(line@msg_len)) {
        if (n > usize(0) && char_at_0(b, at) == u8(32)) { continue(next_0(at), n - usize(1)); } else {
            store(line@msg, at);
            store(line@msg_len, n);
            return unit;
        }
    }
}
fn parse_response_0(b: span<read,u8>, line: ref<write,Line_0>, headers: ref<write,Headers_0>, num_headers: ref<write,usize>, max_headers: usize) -> Step_0 {
    let v = parse_http_version_0(b, usize(0), line);
    if (v@ret != i32(0)) { return v; } else { unit };
    if (char_at_0(b, v@at) != u8(32)) { return fail_0(i32(-1)); } else { unit };
    let status_at = skip_spaces_0(b, v@at);
    if (status_at@ret != i32(0)) { return status_at; } else { unit };
    let n = len(b);
    let at = status_at@at;
    assert(at <= n);
    if ({ n - at } < usize(4)) { return fail_0(i32(-2)); } else { unit };
    let status = parse_status_0(b, at, line);
    if (status@ret != i32(0)) { return status; } else { unit };
    let msg = get_token_to_eol_0(b, status@at);
    if (msg@ret != i32(0)) { return fail_0(msg@ret); } else { unit };
    store(line@msg_set, true);
    store(line@msg, msg@start);
    store(line@msg_len, msg@size);
    if (msg@size != usize(0)) {
        if (char_at_0(b, msg@start) == u8(32)) { trim_start_0(b, line) } else { return fail_0(i32(-1)); }
    } else { unit };
    parse_headers_0(b, msg@at, headers, num_headers, max_headers)
}
fn check_complete_0(b: span<read,u8>, last_len: usize) -> i32 { if (last_len == usize(0)) { i32(0) } else { is_complete_0(b, last_len) } }
export(c) fn phr_parse_request_pk_0(nonnull b: span<read,u8>, last_len: usize, max_headers: usize, nonnull headers: ref<write,Headers_0>, nonnull num_headers: ref<write,usize>, nonnull at: ref<write,usize>, nonnull method_set: ref<write,bool>, nonnull method: ref<write,usize>, nonnull method_len: ref<write,usize>, nonnull path_set: ref<write,bool>, nonnull path: ref<write,usize>, nonnull path_len: ref<write,usize>, nonnull minor_version: ref<write,i32>) -> i32 {
    store(num_headers, usize(0));
    let line = no_line_0();
    let r = check_complete_0(b, last_len);
    let s = if (r != i32(0)) { fail_0(r) } else { loan_write(line) { |w| parse_request_0(b, w, headers, num_headers, max_headers) } };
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
export(c) fn phr_parse_response_pk_0(nonnull b: span<read,u8>, last_len: usize, max_headers: usize, nonnull headers: ref<write,Headers_0>, nonnull num_headers: ref<write,usize>, nonnull at: ref<write,usize>, nonnull minor_version: ref<write,i32>, nonnull status: ref<write,i32>, nonnull msg_set: ref<write,bool>, nonnull msg: ref<write,usize>, nonnull msg_len: ref<write,usize>) -> i32 {
    store(num_headers, usize(0));
    let line = no_line_0();
    let r = check_complete_0(b, last_len);
    let s = if (r != i32(0)) { fail_0(r) } else { loan_write(line) { |w| parse_response_0(b, w, headers, num_headers, max_headers) } };
    store(at, s@at);
    store(minor_version, line@minor);
    store(status, line@status);
    store(msg_set, line@msg_set);
    store(msg, line@msg);
    store(msg_len, line@msg_len);
    s@ret
}
export(c) fn phr_parse_headers_pk_0(nonnull b: span<read,u8>, last_len: usize, max_headers: usize, nonnull headers: ref<write,Headers_0>, nonnull num_headers: ref<write,usize>, nonnull at: ref<write,usize>) -> i32 {
    store(num_headers, usize(0));
    let r = check_complete_0(b, last_len);
    let s = if (r != i32(0)) { fail_0(r) } else { parse_headers_0(b, usize(0), headers, num_headers, max_headers) };
    store(at, s@at);
    s@ret
}
fn no_line_0() -> Line_0 {
    Line_0 { method_set: false, method: usize(0), method_len: usize(0), path_set: false, path: usize(0), path_len: usize(0), minor: i32(-1), status: i32(0), msg_set: false, msg: usize(0), msg_len: usize(0) }
}
fn decode_hex_0(c: u8) -> i32 {
    if (c >= u8(48) && c <= u8(57)) { return i32(c) - i32(48); } else { unit };
    if (c >= u8(65) && c <= u8(70)) { return i32(c) - i32(55); } else { unit };
    if (c >= u8(97) && c <= u8(102)) { i32(c) - i32(87) } else { i32(-1) }
}
fn find_lf_0(b: span<read,u8>, from: usize) -> usize {
    loop (src = from) {
        if (src < len(b)) { if (read(element(b, src)) == u8(10)) { return src; } else { continue(src + usize(1)); } } else { return src; }
    }
}
fn skip_cr_0(b: span<read,u8>, from: usize) -> usize {
    loop (src = from) {
        if (src < len(b)) { if (read(element(b, src)) == u8(13)) { continue(src + usize(1)); } else { return src; } } else { return src; }
    }
}
fn chunk_size_0(b: span<read,u8>, from: usize, left: ref<write,usize>, hex_count: ref<write,u8>) -> Step_0 {
    loop (src = from) {
        if (src >= len(b)) { return Step_0 { at: src, ret: i32(-2) }; } else { unit };
        let v = decode_hex_0(char_at_0(b, src));
        let count = read(hex_count);
        if (v < i32(0)) { return Step_0 { at: src, ret: if (count == u8(0)) { i32(-1) } else { i32(0) } }; } else { unit };
        if (count >= u8(16)) { return Step_0 { at: src, ret: i32(-1) }; } else { unit };
        let l = read(left);
        assert(l < usize(1152921504606846976));
        let d = usize(v);
        assert(d < usize(16));
        let more = { l * usize(16) } + d;
        store(left, more);
        store(hex_count, count + u8(1));
        continue(next_0(src));
    }
}
fn move_down_0(b: span<write,u8>, dst: usize, src: usize, n: usize) -> unit {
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
fn finish_0(b: span<write,u8>, dst: usize, src: usize, bufsz: ref<write,usize>, ret: i32) -> i32 {
    let n = len(b);
    assert(src <= n);
    move_down_0(b, dst, src, n - src);
    store(bufsz, dst);
    ret
}
export(c) fn phr_decode_chunked_pk_0(nonnull b: span<write,u8>, nonnull left: ref<write,usize>, consume_trailer: bool, nonnull hex_count: ref<write,u8>, nonnull state: ref<write,u8>, nonnull bufsz: ref<write,usize>, nonnull rest: ref<write,usize>) -> i32 {
    let n = len(b);
    loop (dst = usize(0), src = usize(0)) {
        let st = read(state);
        if (st == u8(0)) {
            let s = chunk_size_0(b, src, left, hex_count);
            if (s@ret != i32(0)) { return finish_0(b, dst, s@at, bufsz, s@ret); } else { unit };
            store(hex_count, u8(0));
            store(state, u8(1));
            continue(dst, s@at);
        } else { unit };
        if (st == u8(1)) {
            let lf = find_lf_0(b, src);
            if (lf >= n) { return finish_0(b, dst, lf, bufsz, i32(-2)); } else { unit };
            if (read(left) == usize(0)) {
                if (consume_trailer) { store(state, u8(4)); continue(dst, lf + usize(1)); } else {
                    store(rest, n - { lf + usize(1) });
                    return finish_0(b, dst, lf + usize(1), bufsz, i32(0));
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
            move_down_0(b, dst, src, size);
            assert(dst <= src);
            assert(size <= avail);
            store(left, l - size);
            if (avail < l) { return finish_0(b, dst + size, n, bufsz, i32(-2)); } else { unit };
            store(state, u8(3));
            continue(dst + size, src + size);
        } else { unit };
        if (st == u8(3)) {
            let at = skip_cr_0(b, src);
            if (at >= n) { return finish_0(b, dst, at, bufsz, i32(-2)); } else { unit };
            if (read(element(b, at)) != u8(10)) { return finish_0(b, dst, at, bufsz, i32(-1)); } else { unit };
            store(state, u8(0));
            continue(dst, at + usize(1));
        } else { unit };
        if (st == u8(4)) {
            let at = skip_cr_0(b, src);
            if (at >= n) { return finish_0(b, dst, at, bufsz, i32(-2)); } else { unit };
            if (read(element(b, at)) == u8(10)) {
                store(rest, n - { at + usize(1) });
                return finish_0(b, dst, at + usize(1), bufsz, i32(0));
            } else { unit };
            store(state, u8(5));
            continue(dst, at + usize(1));
        } else { unit };
        assert(st == u8(5));
        let lf = find_lf_0(b, src);
        if (lf >= n) { return finish_0(b, dst, lf, bufsz, i32(-2)); } else { unit };
        store(state, u8(4));
        continue(dst, lf + usize(1));
    }
}
export(c) fn phr_decode_chunked_is_in_data_pk_0(state: u8) -> bool { state == u8(2) }
struct Inflate_1 { mode: u32, whave: u32, wnext: u32, window: HeapArray<u8> }
fn copy_into_1(from: span<read,u8>, to: span<write,u8>) -> unit {
    loop (i = usize(0)) {
        if (i < len(from)) {
            if (i < len(to)) {
                store(element(to, i), read(element(from, i)));
                continue(i + usize(1));
            } else { return unit; }
        } else { return unit; }
    }
}
fn state_ok_1(st: ref<read,Inflate_1>) -> bool {
    let mode = read(st@mode);
    if (mode < u32(16180)) { false } else { mode <= u32(16211) }
}
fn get_dictionary_1(st: ref<read,Inflate_1>, dictionary: Option<span<write,u8>>, length: Option<span<write,u32>>) -> i32 {
    if (state_ok_1(st)) { unit } else { return i32(-2); };
    let window = array_span(st@window);
    let have = usize(read(st@whave));
    let next = usize(read(st@wnext));
    if (have > len(window)) { return i32(-2); } else { unit };
    if (next > have) { return i32(-2); } else { unit };
    match dictionary {
        None => { unit },
        Some(d) => {
            if (have > len(d)) { return i32(-5); } else { unit };
            let tail = have - next;
            copy_into_1(subspan(window, next, tail), subspan(d, usize(0), tail));
            copy_into_1(subspan(window, usize(0), next), subspan(d, tail, next));
        },
    };
    match length {
        None => { unit },
        Some(n) => { if (len(n) > usize(0)) { store(element(n, usize(0)), read(st@whave)) } else { unit } },
    };
    i32(0)
}
fn fill_1(to: span<write,u8>) -> unit {
    loop (i = usize(0), x = u32(3)) {
        if (i < len(to)) {
            let y = x % u32(251);
            store(element(to, i), u8(y));
            continue(i + usize(1), y + u32(7));
        } else { return unit; }
    }
}
fn t0_1() -> unit {
    let d = Array<u8,8>{u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0)};
    let l = Array<u32,1>{u32(99)};
    match try_heap_array<u8>(usize(8)) {
        None => { unit },
        Some(w) => {
    loan_write(w) { |p| fill_1(array_span(p)) };
    let st = Inflate_1 { mode: u32(16191), whave: u32(8), wnext: u32(3), window: w };
    let r = loan_read(st) { |p| loan_write(d) { |q| loan_write(l) { |z| get_dictionary_1(p, Option<span<write,u8>>::Some(subspan(array_span(q), usize(0), usize(8))), Option<span<write,u32>>::Some(array_span(z))) } } };
    assert(r == i32(0));
    let told = loan_read(l) { |z| read(element(array_span(z), usize(0))) };
    assert(told == u32(8));
    let g0 = loan_read(d) { |q| read(element(array_span(q), usize(0))) };
    assert(g0 == u8(24));
    let g1 = loan_read(d) { |q| read(element(array_span(q), usize(1))) };
    assert(g1 == u8(31));
    let g2 = loan_read(d) { |q| read(element(array_span(q), usize(2))) };
    assert(g2 == u8(38));
    let g3 = loan_read(d) { |q| read(element(array_span(q), usize(3))) };
    assert(g3 == u8(45));
    let g4 = loan_read(d) { |q| read(element(array_span(q), usize(4))) };
    assert(g4 == u8(52));
    let g5 = loan_read(d) { |q| read(element(array_span(q), usize(5))) };
    assert(g5 == u8(3));
    let g6 = loan_read(d) { |q| read(element(array_span(q), usize(6))) };
    assert(g6 == u8(10));
    let g7 = loan_read(d) { |q| read(element(array_span(q), usize(7))) };
    assert(g7 == u8(17));
    let Inflate_1 { mode, whave, wnext, window } = st;
    release_heap(window);
        },
    }
}
fn t1_1() -> unit {
    let d = Array<u8,8>{u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0)};
    let l = Array<u32,1>{u32(99)};
    match try_heap_array<u8>(usize(8)) {
        None => { unit },
        Some(w) => {
    loan_write(w) { |p| fill_1(array_span(p)) };
    let st = Inflate_1 { mode: u32(16191), whave: u32(8), wnext: u32(0), window: w };
    let r = loan_read(st) { |p| loan_write(d) { |q| loan_write(l) { |z| get_dictionary_1(p, Option<span<write,u8>>::Some(subspan(array_span(q), usize(0), usize(8))), Option<span<write,u32>>::Some(array_span(z))) } } };
    assert(r == i32(0));
    let told = loan_read(l) { |z| read(element(array_span(z), usize(0))) };
    assert(told == u32(8));
    let g0 = loan_read(d) { |q| read(element(array_span(q), usize(0))) };
    assert(g0 == u8(3));
    let g1 = loan_read(d) { |q| read(element(array_span(q), usize(1))) };
    assert(g1 == u8(10));
    let g2 = loan_read(d) { |q| read(element(array_span(q), usize(2))) };
    assert(g2 == u8(17));
    let g3 = loan_read(d) { |q| read(element(array_span(q), usize(3))) };
    assert(g3 == u8(24));
    let g4 = loan_read(d) { |q| read(element(array_span(q), usize(4))) };
    assert(g4 == u8(31));
    let g5 = loan_read(d) { |q| read(element(array_span(q), usize(5))) };
    assert(g5 == u8(38));
    let g6 = loan_read(d) { |q| read(element(array_span(q), usize(6))) };
    assert(g6 == u8(45));
    let g7 = loan_read(d) { |q| read(element(array_span(q), usize(7))) };
    assert(g7 == u8(52));
    let Inflate_1 { mode, whave, wnext, window } = st;
    release_heap(window);
        },
    }
}
fn t2_1() -> unit {
    let d = Array<u8,8>{u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0)};
    let l = Array<u32,1>{u32(99)};
    match try_heap_array<u8>(usize(8)) {
        None => { unit },
        Some(w) => {
    loan_write(w) { |p| fill_1(array_span(p)) };
    let st = Inflate_1 { mode: u32(16191), whave: u32(5), wnext: u32(5), window: w };
    let r = loan_read(st) { |p| loan_write(d) { |q| loan_write(l) { |z| get_dictionary_1(p, Option<span<write,u8>>::Some(subspan(array_span(q), usize(0), usize(8))), Option<span<write,u32>>::Some(array_span(z))) } } };
    assert(r == i32(0));
    let told = loan_read(l) { |z| read(element(array_span(z), usize(0))) };
    assert(told == u32(5));
    let g0 = loan_read(d) { |q| read(element(array_span(q), usize(0))) };
    assert(g0 == u8(3));
    let g1 = loan_read(d) { |q| read(element(array_span(q), usize(1))) };
    assert(g1 == u8(10));
    let g2 = loan_read(d) { |q| read(element(array_span(q), usize(2))) };
    assert(g2 == u8(17));
    let g3 = loan_read(d) { |q| read(element(array_span(q), usize(3))) };
    assert(g3 == u8(24));
    let g4 = loan_read(d) { |q| read(element(array_span(q), usize(4))) };
    assert(g4 == u8(31));
    let g5 = loan_read(d) { |q| read(element(array_span(q), usize(5))) };
    assert(g5 == u8(0));
    let g6 = loan_read(d) { |q| read(element(array_span(q), usize(6))) };
    assert(g6 == u8(0));
    let g7 = loan_read(d) { |q| read(element(array_span(q), usize(7))) };
    assert(g7 == u8(0));
    let Inflate_1 { mode, whave, wnext, window } = st;
    release_heap(window);
        },
    }
}
fn t3_1() -> unit {
    let d = Array<u8,12>{u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0)};
    let l = Array<u32,1>{u32(99)};
    match try_heap_array<u8>(usize(8)) {
        None => { unit },
        Some(w) => {
    loan_write(w) { |p| fill_1(array_span(p)) };
    let st = Inflate_1 { mode: u32(16191), whave: u32(8), wnext: u32(3), window: w };
    let r = loan_read(st) { |p| loan_write(d) { |q| loan_write(l) { |z| get_dictionary_1(p, Option<span<write,u8>>::Some(subspan(array_span(q), usize(0), usize(12))), Option<span<write,u32>>::None) } } };
    assert(r == i32(0));
    let told = loan_read(l) { |z| read(element(array_span(z), usize(0))) };
    assert(told == u32(99));
    let g0 = loan_read(d) { |q| read(element(array_span(q), usize(0))) };
    assert(g0 == u8(24));
    let g1 = loan_read(d) { |q| read(element(array_span(q), usize(1))) };
    assert(g1 == u8(31));
    let g2 = loan_read(d) { |q| read(element(array_span(q), usize(2))) };
    assert(g2 == u8(38));
    let g3 = loan_read(d) { |q| read(element(array_span(q), usize(3))) };
    assert(g3 == u8(45));
    let g4 = loan_read(d) { |q| read(element(array_span(q), usize(4))) };
    assert(g4 == u8(52));
    let g5 = loan_read(d) { |q| read(element(array_span(q), usize(5))) };
    assert(g5 == u8(3));
    let g6 = loan_read(d) { |q| read(element(array_span(q), usize(6))) };
    assert(g6 == u8(10));
    let g7 = loan_read(d) { |q| read(element(array_span(q), usize(7))) };
    assert(g7 == u8(17));
    let g8 = loan_read(d) { |q| read(element(array_span(q), usize(8))) };
    assert(g8 == u8(0));
    let g9 = loan_read(d) { |q| read(element(array_span(q), usize(9))) };
    assert(g9 == u8(0));
    let g10 = loan_read(d) { |q| read(element(array_span(q), usize(10))) };
    assert(g10 == u8(0));
    let g11 = loan_read(d) { |q| read(element(array_span(q), usize(11))) };
    assert(g11 == u8(0));
    let Inflate_1 { mode, whave, wnext, window } = st;
    release_heap(window);
        },
    }
}
fn t4_1() -> unit {
    let d = Array<u8,2>{u8(0), u8(0)};
    let l = Array<u32,1>{u32(99)};
    match try_heap_array<u8>(usize(0)) {
        None => { unit },
        Some(w) => {
    loan_write(w) { |p| fill_1(array_span(p)) };
    let st = Inflate_1 { mode: u32(16191), whave: u32(0), wnext: u32(0), window: w };
    let r = loan_read(st) { |p| loan_write(d) { |q| loan_write(l) { |z| get_dictionary_1(p, Option<span<write,u8>>::Some(subspan(array_span(q), usize(0), usize(0))), Option<span<write,u32>>::Some(array_span(z))) } } };
    assert(r == i32(0));
    let told = loan_read(l) { |z| read(element(array_span(z), usize(0))) };
    assert(told == u32(0));
    let Inflate_1 { mode, whave, wnext, window } = st;
    release_heap(window);
        },
    }
}
fn t5_1() -> unit {
    let d = Array<u8,4>{u8(0), u8(0), u8(0), u8(0)};
    let l = Array<u32,1>{u32(99)};
    match try_heap_array<u8>(usize(0)) {
        None => { unit },
        Some(w) => {
    loan_write(w) { |p| fill_1(array_span(p)) };
    let st = Inflate_1 { mode: u32(16191), whave: u32(0), wnext: u32(0), window: w };
    let r = loan_read(st) { |p| loan_write(d) { |q| loan_write(l) { |z| get_dictionary_1(p, Option<span<write,u8>>::Some(subspan(array_span(q), usize(0), usize(4))), Option<span<write,u32>>::Some(array_span(z))) } } };
    assert(r == i32(0));
    let told = loan_read(l) { |z| read(element(array_span(z), usize(0))) };
    assert(told == u32(0));
    let g0 = loan_read(d) { |q| read(element(array_span(q), usize(0))) };
    assert(g0 == u8(0));
    let g1 = loan_read(d) { |q| read(element(array_span(q), usize(1))) };
    assert(g1 == u8(0));
    let g2 = loan_read(d) { |q| read(element(array_span(q), usize(2))) };
    assert(g2 == u8(0));
    let g3 = loan_read(d) { |q| read(element(array_span(q), usize(3))) };
    assert(g3 == u8(0));
    let Inflate_1 { mode, whave, wnext, window } = st;
    release_heap(window);
        },
    }
}
fn t6_1() -> unit {
    let d = Array<u8,8>{u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0)};
    let l = Array<u32,1>{u32(99)};
    match try_heap_array<u8>(usize(8)) {
        None => { unit },
        Some(w) => {
    loan_write(w) { |p| fill_1(array_span(p)) };
    let st = Inflate_1 { mode: u32(16191), whave: u32(8), wnext: u32(7), window: w };
    let r = loan_read(st) { |p| loan_write(d) { |q| loan_write(l) { |z| get_dictionary_1(p, Option<span<write,u8>>::None, Option<span<write,u32>>::Some(array_span(z))) } } };
    assert(r == i32(0));
    let told = loan_read(l) { |z| read(element(array_span(z), usize(0))) };
    assert(told == u32(8));
    let g0 = loan_read(d) { |q| read(element(array_span(q), usize(0))) };
    assert(g0 == u8(0));
    let g1 = loan_read(d) { |q| read(element(array_span(q), usize(1))) };
    assert(g1 == u8(0));
    let g2 = loan_read(d) { |q| read(element(array_span(q), usize(2))) };
    assert(g2 == u8(0));
    let g3 = loan_read(d) { |q| read(element(array_span(q), usize(3))) };
    assert(g3 == u8(0));
    let g4 = loan_read(d) { |q| read(element(array_span(q), usize(4))) };
    assert(g4 == u8(0));
    let g5 = loan_read(d) { |q| read(element(array_span(q), usize(5))) };
    assert(g5 == u8(0));
    let g6 = loan_read(d) { |q| read(element(array_span(q), usize(6))) };
    assert(g6 == u8(0));
    let g7 = loan_read(d) { |q| read(element(array_span(q), usize(7))) };
    assert(g7 == u8(0));
    let Inflate_1 { mode, whave, wnext, window } = st;
    release_heap(window);
        },
    }
}
fn t7_1() -> unit {
    let d = Array<u8,8>{u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0)};
    let l = Array<u32,1>{u32(99)};
    match try_heap_array<u8>(usize(8)) {
        None => { unit },
        Some(w) => {
    loan_write(w) { |p| fill_1(array_span(p)) };
    let st = Inflate_1 { mode: u32(16191), whave: u32(8), wnext: u32(7), window: w };
    let r = loan_read(st) { |p| loan_write(d) { |q| loan_write(l) { |z| get_dictionary_1(p, Option<span<write,u8>>::None, Option<span<write,u32>>::None) } } };
    assert(r == i32(0));
    let told = loan_read(l) { |z| read(element(array_span(z), usize(0))) };
    assert(told == u32(99));
    let g0 = loan_read(d) { |q| read(element(array_span(q), usize(0))) };
    assert(g0 == u8(0));
    let g1 = loan_read(d) { |q| read(element(array_span(q), usize(1))) };
    assert(g1 == u8(0));
    let g2 = loan_read(d) { |q| read(element(array_span(q), usize(2))) };
    assert(g2 == u8(0));
    let g3 = loan_read(d) { |q| read(element(array_span(q), usize(3))) };
    assert(g3 == u8(0));
    let g4 = loan_read(d) { |q| read(element(array_span(q), usize(4))) };
    assert(g4 == u8(0));
    let g5 = loan_read(d) { |q| read(element(array_span(q), usize(5))) };
    assert(g5 == u8(0));
    let g6 = loan_read(d) { |q| read(element(array_span(q), usize(6))) };
    assert(g6 == u8(0));
    let g7 = loan_read(d) { |q| read(element(array_span(q), usize(7))) };
    assert(g7 == u8(0));
    let Inflate_1 { mode, whave, wnext, window } = st;
    release_heap(window);
        },
    }
}
fn t8_1() -> unit {
    let d = Array<u8,7>{u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0)};
    let l = Array<u32,1>{u32(99)};
    match try_heap_array<u8>(usize(8)) {
        None => { unit },
        Some(w) => {
    loan_write(w) { |p| fill_1(array_span(p)) };
    let st = Inflate_1 { mode: u32(16191), whave: u32(8), wnext: u32(3), window: w };
    let r = loan_read(st) { |p| loan_write(d) { |q| loan_write(l) { |z| get_dictionary_1(p, Option<span<write,u8>>::Some(subspan(array_span(q), usize(0), usize(7))), Option<span<write,u32>>::Some(array_span(z))) } } };
    assert(r == i32(-5));
    let told = loan_read(l) { |z| read(element(array_span(z), usize(0))) };
    assert(told == u32(99));
    let g0 = loan_read(d) { |q| read(element(array_span(q), usize(0))) };
    assert(g0 == u8(0));
    let g1 = loan_read(d) { |q| read(element(array_span(q), usize(1))) };
    assert(g1 == u8(0));
    let g2 = loan_read(d) { |q| read(element(array_span(q), usize(2))) };
    assert(g2 == u8(0));
    let g3 = loan_read(d) { |q| read(element(array_span(q), usize(3))) };
    assert(g3 == u8(0));
    let g4 = loan_read(d) { |q| read(element(array_span(q), usize(4))) };
    assert(g4 == u8(0));
    let g5 = loan_read(d) { |q| read(element(array_span(q), usize(5))) };
    assert(g5 == u8(0));
    let g6 = loan_read(d) { |q| read(element(array_span(q), usize(6))) };
    assert(g6 == u8(0));
    let Inflate_1 { mode, whave, wnext, window } = st;
    release_heap(window);
        },
    }
}
fn t9_1() -> unit {
    let d = Array<u8,8>{u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0)};
    let l = Array<u32,1>{u32(99)};
    match try_heap_array<u8>(usize(8)) {
        None => { unit },
        Some(w) => {
    loan_write(w) { |p| fill_1(array_span(p)) };
    let st = Inflate_1 { mode: u32(16100), whave: u32(8), wnext: u32(3), window: w };
    let r = loan_read(st) { |p| loan_write(d) { |q| loan_write(l) { |z| get_dictionary_1(p, Option<span<write,u8>>::Some(subspan(array_span(q), usize(0), usize(8))), Option<span<write,u32>>::Some(array_span(z))) } } };
    assert(r == i32(-2));
    let told = loan_read(l) { |z| read(element(array_span(z), usize(0))) };
    assert(told == u32(99));
    let g0 = loan_read(d) { |q| read(element(array_span(q), usize(0))) };
    assert(g0 == u8(0));
    let g1 = loan_read(d) { |q| read(element(array_span(q), usize(1))) };
    assert(g1 == u8(0));
    let g2 = loan_read(d) { |q| read(element(array_span(q), usize(2))) };
    assert(g2 == u8(0));
    let g3 = loan_read(d) { |q| read(element(array_span(q), usize(3))) };
    assert(g3 == u8(0));
    let g4 = loan_read(d) { |q| read(element(array_span(q), usize(4))) };
    assert(g4 == u8(0));
    let g5 = loan_read(d) { |q| read(element(array_span(q), usize(5))) };
    assert(g5 == u8(0));
    let g6 = loan_read(d) { |q| read(element(array_span(q), usize(6))) };
    assert(g6 == u8(0));
    let g7 = loan_read(d) { |q| read(element(array_span(q), usize(7))) };
    assert(g7 == u8(0));
    let Inflate_1 { mode, whave, wnext, window } = st;
    release_heap(window);
        },
    }
}
fn t10_1() -> unit {
    let d = Array<u8,8>{u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0)};
    let l = Array<u32,1>{u32(99)};
    match try_heap_array<u8>(usize(8)) {
        None => { unit },
        Some(w) => {
    loan_write(w) { |p| fill_1(array_span(p)) };
    let st = Inflate_1 { mode: u32(16300), whave: u32(8), wnext: u32(3), window: w };
    let r = loan_read(st) { |p| loan_write(d) { |q| loan_write(l) { |z| get_dictionary_1(p, Option<span<write,u8>>::Some(subspan(array_span(q), usize(0), usize(8))), Option<span<write,u32>>::Some(array_span(z))) } } };
    assert(r == i32(-2));
    let told = loan_read(l) { |z| read(element(array_span(z), usize(0))) };
    assert(told == u32(99));
    let g0 = loan_read(d) { |q| read(element(array_span(q), usize(0))) };
    assert(g0 == u8(0));
    let g1 = loan_read(d) { |q| read(element(array_span(q), usize(1))) };
    assert(g1 == u8(0));
    let g2 = loan_read(d) { |q| read(element(array_span(q), usize(2))) };
    assert(g2 == u8(0));
    let g3 = loan_read(d) { |q| read(element(array_span(q), usize(3))) };
    assert(g3 == u8(0));
    let g4 = loan_read(d) { |q| read(element(array_span(q), usize(4))) };
    assert(g4 == u8(0));
    let g5 = loan_read(d) { |q| read(element(array_span(q), usize(5))) };
    assert(g5 == u8(0));
    let g6 = loan_read(d) { |q| read(element(array_span(q), usize(6))) };
    assert(g6 == u8(0));
    let g7 = loan_read(d) { |q| read(element(array_span(q), usize(7))) };
    assert(g7 == u8(0));
    let Inflate_1 { mode, whave, wnext, window } = st;
    release_heap(window);
        },
    }
}
fn t11_1() -> unit {
    let d = Array<u8,12>{u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0)};
    let l = Array<u32,1>{u32(99)};
    match try_heap_array<u8>(usize(8)) {
        None => { unit },
        Some(w) => {
    loan_write(w) { |p| fill_1(array_span(p)) };
    let st = Inflate_1 { mode: u32(16191), whave: u32(9), wnext: u32(3), window: w };
    let r = loan_read(st) { |p| loan_write(d) { |q| loan_write(l) { |z| get_dictionary_1(p, Option<span<write,u8>>::Some(subspan(array_span(q), usize(0), usize(12))), Option<span<write,u32>>::Some(array_span(z))) } } };
    assert(r == i32(-2));
    let told = loan_read(l) { |z| read(element(array_span(z), usize(0))) };
    assert(told == u32(99));
    let g0 = loan_read(d) { |q| read(element(array_span(q), usize(0))) };
    assert(g0 == u8(0));
    let g1 = loan_read(d) { |q| read(element(array_span(q), usize(1))) };
    assert(g1 == u8(0));
    let g2 = loan_read(d) { |q| read(element(array_span(q), usize(2))) };
    assert(g2 == u8(0));
    let g3 = loan_read(d) { |q| read(element(array_span(q), usize(3))) };
    assert(g3 == u8(0));
    let g4 = loan_read(d) { |q| read(element(array_span(q), usize(4))) };
    assert(g4 == u8(0));
    let g5 = loan_read(d) { |q| read(element(array_span(q), usize(5))) };
    assert(g5 == u8(0));
    let g6 = loan_read(d) { |q| read(element(array_span(q), usize(6))) };
    assert(g6 == u8(0));
    let g7 = loan_read(d) { |q| read(element(array_span(q), usize(7))) };
    assert(g7 == u8(0));
    let g8 = loan_read(d) { |q| read(element(array_span(q), usize(8))) };
    assert(g8 == u8(0));
    let g9 = loan_read(d) { |q| read(element(array_span(q), usize(9))) };
    assert(g9 == u8(0));
    let g10 = loan_read(d) { |q| read(element(array_span(q), usize(10))) };
    assert(g10 == u8(0));
    let g11 = loan_read(d) { |q| read(element(array_span(q), usize(11))) };
    assert(g11 == u8(0));
    let Inflate_1 { mode, whave, wnext, window } = st;
    release_heap(window);
        },
    }
}
fn t12_1() -> unit {
    let d = Array<u8,8>{u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0)};
    let l = Array<u32,1>{u32(99)};
    match try_heap_array<u8>(usize(8)) {
        None => { unit },
        Some(w) => {
    loan_write(w) { |p| fill_1(array_span(p)) };
    let st = Inflate_1 { mode: u32(16191), whave: u32(5), wnext: u32(6), window: w };
    let r = loan_read(st) { |p| loan_write(d) { |q| loan_write(l) { |z| get_dictionary_1(p, Option<span<write,u8>>::Some(subspan(array_span(q), usize(0), usize(8))), Option<span<write,u32>>::Some(array_span(z))) } } };
    assert(r == i32(-2));
    let told = loan_read(l) { |z| read(element(array_span(z), usize(0))) };
    assert(told == u32(99));
    let g0 = loan_read(d) { |q| read(element(array_span(q), usize(0))) };
    assert(g0 == u8(0));
    let g1 = loan_read(d) { |q| read(element(array_span(q), usize(1))) };
    assert(g1 == u8(0));
    let g2 = loan_read(d) { |q| read(element(array_span(q), usize(2))) };
    assert(g2 == u8(0));
    let g3 = loan_read(d) { |q| read(element(array_span(q), usize(3))) };
    assert(g3 == u8(0));
    let g4 = loan_read(d) { |q| read(element(array_span(q), usize(4))) };
    assert(g4 == u8(0));
    let g5 = loan_read(d) { |q| read(element(array_span(q), usize(5))) };
    assert(g5 == u8(0));
    let g6 = loan_read(d) { |q| read(element(array_span(q), usize(6))) };
    assert(g6 == u8(0));
    let g7 = loan_read(d) { |q| read(element(array_span(q), usize(7))) };
    assert(g7 == u8(0));
    let Inflate_1 { mode, whave, wnext, window } = st;
    release_heap(window);
        },
    }
}
fn main_1() -> unit {
    t0_1();
    t1_1();
    t2_1();
    t3_1();
    t4_1();
    t5_1();
    t6_1();
    t7_1();
    t8_1();
    t9_1();
    t10_1();
    t11_1();
    t12_1();
    unit
}
fn adler_join_2(a: u64, b: u64) -> u64 {
    let lo = a % u64(65521);
    let hi = b % u64(65521);
    let up = hi * u64(65536);
    lo + up
}
fn adler_tail_2(s: span<read,u8>, from: usize, a: u64, b: u64) -> u64 {
    loop (i = from, pa = a, pb = b) {
        if (i < len(s)) {
            let a0 = if (pa > u64(4294967295)) { pa % u64(65521) } else { pa };
            let b0 = if (pb > u64(4294967295)) { pb % u64(65521) } else { pb };
            let x = u64(read(element(s, i)));
            let a1 = a0 + x;
            let b1 = b0 + a1;
            continue(i + usize(1), a1, b1);
        } else {
            return adler_join_2(pa, pb);
        }
    }
}
fn adler_blocks_2(s: span<read,u8>, a: u64, b: u64) -> u64 {
    loop (i = usize(0), pa = a, pb = b) {
        if (i > len(s)) { return u64(0); } else { unit };
        let left = len(s) - i;
        if (left >= usize(16)) {
            let a0 = if (pa > u64(4294967295)) { pa % u64(65521) } else { pa };
            let b0 = if (pb > u64(4294967295)) { pb % u64(65521) } else { pb };
            let x0 = u64(read(element(s, i)));
            let a1 = a0 + x0;
            let b1 = b0 + a1;
            let at1 = i + usize(1);
            let x1 = u64(read(element(s, at1)));
            let a2 = a1 + x1;
            let b2 = b1 + a2;
            let at2 = i + usize(2);
            let x2 = u64(read(element(s, at2)));
            let a3 = a2 + x2;
            let b3 = b2 + a3;
            let at3 = i + usize(3);
            let x3 = u64(read(element(s, at3)));
            let a4 = a3 + x3;
            let b4 = b3 + a4;
            let at4 = i + usize(4);
            let x4 = u64(read(element(s, at4)));
            let a5 = a4 + x4;
            let b5 = b4 + a5;
            let at5 = i + usize(5);
            let x5 = u64(read(element(s, at5)));
            let a6 = a5 + x5;
            let b6 = b5 + a6;
            let at6 = i + usize(6);
            let x6 = u64(read(element(s, at6)));
            let a7 = a6 + x6;
            let b7 = b6 + a7;
            let at7 = i + usize(7);
            let x7 = u64(read(element(s, at7)));
            let a8 = a7 + x7;
            let b8 = b7 + a8;
            let at8 = i + usize(8);
            let x8 = u64(read(element(s, at8)));
            let a9 = a8 + x8;
            let b9 = b8 + a9;
            let at9 = i + usize(9);
            let x9 = u64(read(element(s, at9)));
            let a10 = a9 + x9;
            let b10 = b9 + a10;
            let at10 = i + usize(10);
            let x10 = u64(read(element(s, at10)));
            let a11 = a10 + x10;
            let b11 = b10 + a11;
            let at11 = i + usize(11);
            let x11 = u64(read(element(s, at11)));
            let a12 = a11 + x11;
            let b12 = b11 + a12;
            let at12 = i + usize(12);
            let x12 = u64(read(element(s, at12)));
            let a13 = a12 + x12;
            let b13 = b12 + a13;
            let at13 = i + usize(13);
            let x13 = u64(read(element(s, at13)));
            let a14 = a13 + x13;
            let b14 = b13 + a14;
            let at14 = i + usize(14);
            let x14 = u64(read(element(s, at14)));
            let a15 = a14 + x14;
            let b15 = b14 + a15;
            let at15 = i + usize(15);
            let x15 = u64(read(element(s, at15)));
            let a16 = a15 + x15;
            let b16 = b15 + a16;
            let j = i + usize(16);
            continue(j, a16, b16);
        } else { return adler_tail_2(s, i, pa, pb); }
    }
}
fn adler_some_2(s: span<read,u8>, adler: u64) -> u64 {
    let a = adler % u64(65536);
    let hi = adler >> usize(16);
    let b = hi % u64(65536);
    if (len(s) == usize(1)) {
        let x = u64(read(element(s, usize(0))));
        let a1 = a + x;
        let a2 = if (a1 >= u64(65521)) { a1 - u64(65521) } else { a1 };
        let b1 = b + a2;
        let b2 = if (b1 >= u64(65521)) { b1 - u64(65521) } else { b1 };
        let up = b2 * u64(65536);
        return a2 + up;
    } else { unit };
    if (len(s) < usize(16)) { return adler_tail_2(s, usize(0), a, b); } else { unit };
    adler_blocks_2(s, a, b)
}
fn adler32_z_2(adler: u64, buf: Option<span<read,u8>>) -> u64 {
    match buf {
        None => { u64(1) },
        Some(s) => { adler_some_2(s, adler) },
    }
}
fn adler32_2(adler: u64, buf: Option<span<read,u8>>) -> u64 {
    adler32_z_2(adler, buf)
}
fn main_2() -> unit {
    let t = Array<u8,40>{u8(3), u8(10), u8(17), u8(24), u8(31), u8(38), u8(45), u8(52), u8(59), u8(66), u8(73), u8(80), u8(87), u8(94), u8(101), u8(108), u8(115), u8(122), u8(129), u8(136), u8(143), u8(150), u8(157), u8(164), u8(171), u8(178), u8(185), u8(192), u8(199), u8(206), u8(213), u8(220), u8(227), u8(234), u8(241), u8(248), u8(255), u8(6), u8(13), u8(20)};
    let r0 = adler32_2(u64(300286872), Option<span<read,u8>>::None);
    assert(r0 == u64(1));
    let r1 = loan_read(t) { |p| adler32_2(u64(1), Option<span<read,u8>>::Some(subspan(array_span(p), usize(0), usize(40)))) };
    assert(r1 == u64(659493581));
    let r2 = loan_read(t) { |p| adler32_2(u64(1), Option<span<read,u8>>::Some(subspan(array_span(p), usize(0), usize(16)))) };
    assert(r2 == u64(339739513));
    let r3 = loan_read(t) { |p| adler32_2(u64(1), Option<span<read,u8>>::Some(subspan(array_span(p), usize(3), usize(15)))) };
    assert(r3 == u64(446628936));
    let r4 = loan_read(t) { |p| adler32_2(u64(1), Option<span<read,u8>>::Some(subspan(array_span(p), usize(3), usize(17)))) };
    assert(r4 == u64(616105297));
    let r5 = loan_read(t) { |p| adler32_2(u64(1), Option<span<read,u8>>::Some(subspan(array_span(p), usize(5), usize(1)))) };
    assert(r5 == u64(2555943));
    let r6 = loan_read(t) { |p| adler32_2(u64(300286872), Option<span<read,u8>>::Some(subspan(array_span(p), usize(2), usize(5)))) };
    assert(r6 == u64(627639347));
    let r7 = loan_read(t) { |p| adler32_2(u64(300286872), Option<span<read,u8>>::Some(subspan(array_span(p), usize(0), usize(0)))) };
    assert(r7 == u64(300286872));
    let r8 = loan_read(t) { |p| adler32_2(u64(300286872), Option<span<read,u8>>::Some(subspan(array_span(p), usize(40), usize(0)))) };
    assert(r8 == u64(300286872));
    let r9 = loan_read(t) { |p| adler32_2(u64(4294967295), Option<span<read,u8>>::Some(subspan(array_span(p), usize(0), usize(0)))) };
    assert(r9 == u64(917518));
    unit
}
fn main() -> unit { main_1(); main_2(); unit }
