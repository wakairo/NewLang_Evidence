// picohttpparser (Copyright (c) 2009-2014 Kazuho Oku, Tokuhiro Matsuno, Daisuke
// Murase, Shigeo Mitsunari; MIT), 066d2b1e, in Pank (P3): p2.nl with the parser in
// the style "cut, and pass the piece". The decoder of the chunked encoding is as in P2.
//
// - A function that looks at text gets only that text, and says how many characters it
//   took. It never gets the whole input with a position.
// - The caller cuts where the original asks "has the input ended?" anyway. That test
//   is the proof for the cut.
// - A position (at, *_at) is only for C, which wants places in the whole input. Nothing
//   is read through it, but at the top of header_lines, which cuts there.
sum Step { At(usize), Partial, Wrong }
// What was found so far. It goes to the caller also at Partial and Wrong.
struct Message {
    num_headers: usize,
    method_set: bool, method: usize, method_len: usize,
    path_set: bool, path: usize, path_len: usize,
    msg_set: bool, msg: usize, msg_len: usize,
    minor: i32, status: i32
}

// The array of the caller of C. It has max_headers places.

extern(c, struct phr_out) type Headers;
unchecked extern(c) fn phr_put_header(to: ref<write,Headers>, i: usize, named: bool, name: usize, name_len: usize, value: usize, value_len: usize) -> unit;

fn is_blank(c: u8) -> bool { c == u8(32) || c == u8(9) }

// ---- How many characters at the start of s are of a kind. len(s) if all are.
fn spaces(s: span<read,u8>) -> usize {
    loop (n = usize(0)) {
        if (n >= len(s)) { return n; } else { unit };
        if (read(element(s, n)) == u8(32)) { continue(n + usize(1)); } else { return n; }
    }
}
fn blanks(s: span<read,u8>) -> usize {
    loop (n = usize(0)) {
        if (n >= len(s)) { return n; } else { unit };
        if (is_blank(read(element(s, n)))) { continue(n + usize(1)); } else { return n; }
    }
}
fn token(s: span<read,u8>, token_chars: ref<read,Array<u8,256>>) -> usize {
    loop (n = usize(0)) {
        if (n >= len(s)) { return n; } else { unit };
        if (read(element(array_span(token_chars), usize(read(element(s, n))))) != u8(0)) { continue(n + usize(1)); } else { return n; }
    }
}
// No control characters and no space.
fn target(s: span<read,u8>) -> usize {
    loop (n = usize(0)) {
        if (n >= len(s)) { return n; } else { unit };
        let c = read(element(s, n));
        if (c > u8(32) && c != u8(127)) { continue(n + usize(1)); } else { return n; }
    }
}
// What most of a line is made of: ASCII, and no control character.
fn is_plain(c: u8) -> bool { c >= u8(32) && c <= u8(126) }
fn eight_plain(w: span<read,u8>) -> bool {
    if (len(w) < usize(8)) { return false; } else { unit };
    is_plain(read(element(w, usize(0)))) && is_plain(read(element(w, usize(1)))) && is_plain(read(element(w, usize(2)))) && is_plain(read(element(w, usize(3))))
        && is_plain(read(element(w, usize(4)))) && is_plain(read(element(w, usize(5)))) && is_plain(read(element(w, usize(6)))) && is_plain(read(element(w, usize(7))))
}
// Anything but control characters; a tab may stand in it too. It looks at eight
// characters at once, but not again at those where that has just failed (before slow).
fn text(s: span<read,u8>) -> usize {
    loop (n = usize(0), slow = usize(0)) {
        if (n >= len(s)) { return n; } else { unit };
        let left = len(s) - n;
        if (left >= usize(8) && n >= slow) {
            if (eight_plain(subspan(s, n, usize(8)))) { continue(n + usize(8), slow); } else { unit }
        } else { unit };
        let c = read(element(s, n));
        if (is_plain(c) || c == u8(9) || c >= u8(128)) { unit } else { return n; };
        continue(n + usize(1), if (n >= slow && left >= usize(8)) { n + usize(8) } else { slow });
    }
}
// How long s is without the blanks at its end.
fn trimmed(s: span<read,u8>) -> usize {
    loop (n = len(s)) {
        if (n == usize(0)) { return n; } else { unit };
        if (is_blank(read(element(s, n - usize(1))))) { continue(n - usize(1)); } else { return n; }
    }
}
// CR LF or LF at the start of s.
fn newline(s: span<read,u8>) -> Step {
    if (len(s) == usize(0)) { return Step::Partial; } else { unit };
    let c = read(element(s, usize(0)));
    if (c == u8(10)) { return Step::At(usize(1)); } else { unit };
    if (c != u8(13)) { return Step::Wrong; } else { unit };
    if (len(s) < usize(2)) { return Step::Partial; } else { unit };
    if (read(element(s, usize(1))) == u8(10)) { Step::At(usize(2)) } else { Step::Wrong }
}

// ---- Has the end of the headers come? Go on from what was there at the last call.
fn is_complete(b: span<read,u8>, last_len: usize) -> Step {
    loop (at = if (last_len < usize(3)) { usize(0) } else { last_len - usize(3) }, after_line = false) {
        if (at >= len(b)) { return Step::Partial; } else { unit };
        let rest = subspan(b, at, len(b) - at);
        let c = read(element(rest, usize(0)));
        if (c != u8(13) && c != u8(10)) { continue(at + usize(1), false); } else { unit };
        if (after_line) { return newline(rest); } else { unit };
        let n = match newline(rest) { At(n) => { n }, Partial => { return Step::Partial; }, Wrong => { return Step::Wrong; }, };
        if (n >= len(rest)) { return Step::Partial; } else { unit };
        continue(at + n, true);
    }
}

// ---- The parts of a message.
// The x of HTTP/1.x, or -1 if v is something else.
fn minor_version(v: span<read,u8>) -> i32 {
    if (len(v) != usize(8)) { return i32(-1); } else { unit };
    let http = read(element(v, usize(0))) == u8(72) && read(element(v, usize(1))) == u8(84)
        && read(element(v, usize(2))) == u8(84) && read(element(v, usize(3))) == u8(80);
    let one = read(element(v, usize(4))) == u8(47) && read(element(v, usize(5))) == u8(49) && read(element(v, usize(6))) == u8(46);
    let x = read(element(v, usize(7)));
    if (http && one && x >= u8(48) && x <= u8(57)) { i32(x) - i32(48) } else { i32(-1) }
}
// Three digits. status gets each digit when it is read. False if v is something else.
fn status_code(v: span<read,u8>, m: ref<write,Message>) -> bool {
    if (len(v) != usize(3)) { return false; } else { unit };
    let x = read(element(v, usize(0)));
    if (x < u8(48) || x > u8(57)) { return false; } else { unit };
    let hundreds = { i32(x) - i32(48) } * i32(100);
    store(m@status, hundreds);
    let y = read(element(v, usize(1)));
    if (y < u8(48) || y > u8(57)) { return false; } else { unit };
    let tens = hundreds + { { i32(y) - i32(48) } * i32(10) };
    store(m@status, tens);
    let z = read(element(v, usize(2)));
    if (z < u8(48) || z > u8(57)) { return false; } else { unit };
    store(m@status, tens + { i32(z) - i32(48) });
    true
}
// A line that starts with a blank goes on with the value of the header before it, and
// has no name.
fn header_lines(b: span<read,u8>, from: usize, token_chars: ref<read,Array<u8,256>>, m: ref<write,Message>, headers: ref<write,Headers>, max_headers: usize) -> Step {
    loop (at = from, i = usize(0)) {
        if (at >= len(b)) { return Step::Partial; } else { unit };
        let rest = subspan(b, at, len(b) - at);
        let c = read(element(rest, usize(0)));
        if (c == u8(13) || c == u8(10)) {
            return match newline(rest) { At(n) => { if (n <= len(rest)) { Step::At(at + n) } else { Step::Wrong } }, Partial => { Step::Partial }, Wrong => { Step::Wrong }, };
        } else { unit };
        if (i >= max_headers) { return Step::Wrong; } else { unit };
        let named = i == usize(0) || { c != u8(32) && c != u8(9) };
        let name_len = if (named) { token(rest, token_chars) } else { usize(0) };
        let skip = if (named) {
            if (name_len >= len(rest)) { return Step::Partial; } else { unit };
            if (read(element(rest, name_len)) != u8(58) || name_len == usize(0)) { return Step::Wrong; } else { unit };
            let colon = name_len + usize(1);
            let after = subspan(rest, colon, len(rest) - colon);
            let k = blanks(after);
            if (k >= len(after)) { return Step::Partial; } else { unit };
            colon + k
        } else { usize(0) };
        let value = subspan(rest, skip, len(rest) - skip);
        let n = text(value);
        if (n >= len(value)) { return Step::Partial; } else { unit };
        let line_end = subspan(value, n, len(value) - n);
        let end = match newline(line_end) { At(k) => { k }, Partial => { return Step::Partial; }, Wrong => { return Step::Wrong; }, };
        let value_at = at + skip;
        phr_put_header(headers, i, named, at, name_len, value_at, trimmed(subspan(value, usize(0), n)));
        store(m@num_headers, i + usize(1));
        if (end >= len(line_end)) { return Step::Partial; } else { unit };
        continue({ value_at + n } + end, i + usize(1));
    }
}

// ---- The messages.
fn request(b: span<read,u8>, token_chars: ref<read,Array<u8,256>>, m: ref<write,Message>, headers: ref<write,Headers>, max_headers: usize) -> Step {
    if (len(b) == usize(0)) { return Step::Partial; } else { unit };
    // Some clients send an empty line after the body of a POST.
    let c = read(element(b, usize(0)));
    let method_at = if (c == u8(13) || c == u8(10)) {
        match newline(b) { At(n) => { n }, Partial => { return Step::Partial; }, Wrong => { return Step::Wrong; }, }
    } else { usize(0) };
    if (method_at >= len(b)) { return Step::Partial; } else { unit };
    let s = subspan(b, method_at, len(b) - method_at);
    let method_len = token(s, token_chars);
    if (method_len >= len(s)) { return Step::Partial; } else { unit };
    if (read(element(s, method_len)) != u8(32)) { return Step::Wrong; } else { unit };
    store(m@method_set, true);
    store(m@method, method_at);
    store(m@method_len, method_len);
    let gap = subspan(s, method_len, len(s) - method_len);
    let g = spaces(gap);
    if (g >= len(gap)) { return Step::Partial; } else { unit };
    let p = subspan(gap, g, len(gap) - g);
    let path_at = { method_at + method_len } + g;
    let path_len = target(p);
    if (path_len >= len(p)) { return Step::Partial; } else { unit };
    if (read(element(p, path_len)) != u8(32)) { return Step::Wrong; } else { unit };
    store(m@path_set, true);
    store(m@path, path_at);
    store(m@path_len, path_len);
    let gap2 = subspan(p, path_len, len(p) - path_len);
    let g2 = spaces(gap2);
    if (g2 >= len(gap2)) { return Step::Partial; } else { unit };
    if (method_len == usize(0) || path_len == usize(0)) { return Step::Wrong; } else { unit };
    let v = subspan(gap2, g2, len(gap2) - g2);
    let version_at = { path_at + path_len } + g2;
    // One character more than the version must be there.
    if (len(v) < usize(9)) { return Step::Partial; } else { unit };
    let minor = minor_version(subspan(v, usize(0), usize(8)));
    if (minor < i32(0)) { return Step::Wrong; } else { unit };
    store(m@minor, minor);
    let line_end = subspan(v, usize(8), len(v) - usize(8));
    let end = match newline(line_end) { At(n) => { n }, Partial => { return Step::Partial; }, Wrong => { return Step::Wrong; }, };
    if (end >= len(line_end)) { return Step::Partial; } else { unit };
    header_lines(b, { version_at + usize(8) } + end, token_chars, m, headers, max_headers)
}
fn response(b: span<read,u8>, token_chars: ref<read,Array<u8,256>>, m: ref<write,Message>, headers: ref<write,Headers>, max_headers: usize) -> Step {
    // One character more than the version must be there.
    if (len(b) < usize(9)) { return Step::Partial; } else { unit };
    let minor = minor_version(subspan(b, usize(0), usize(8)));
    if (minor < i32(0)) { return Step::Wrong; } else { unit };
    store(m@minor, minor);
    if (read(element(b, usize(8))) != u8(32)) { return Step::Wrong; } else { unit };
    let gap = subspan(b, usize(8), len(b) - usize(8));
    let g = spaces(gap);
    if (g >= len(gap)) { return Step::Partial; } else { unit };
    let s = subspan(gap, g, len(gap) - g);
    // One character more than the digits must be there.
    if (len(s) < usize(4)) { return Step::Partial; } else { unit };
    if (status_code(subspan(s, usize(0), usize(3)), m)) { unit } else { return Step::Wrong; };
    let after = subspan(s, usize(3), len(s) - usize(3));
    let after_at = { usize(8) + g } + usize(3);
    let n = text(after);
    if (n >= len(after)) { return Step::Partial; } else { unit };
    let line_end = subspan(after, n, len(after) - n);
    let end = match newline(line_end) { At(k) => { k }, Partial => { return Step::Partial; }, Wrong => { return Step::Wrong; }, };
    // The message has a space before it, or is empty.
    let msg = subspan(after, usize(0), n);
    let k = spaces(msg);
    store(m@msg_set, true);
    if (k < n) {
        store(m@msg, after_at + k);
        store(m@msg_len, n - k);
        if (k == usize(0)) { return Step::Wrong; } else { unit }
    } else {
        store(m@msg, after_at + n);
        store(m@msg_len, usize(0))
    };
    if (end >= len(line_end)) { return Step::Partial; } else { unit };
    header_lines(b, { after_at + n } + end, token_chars, m, headers, max_headers)
}

// ---- From C.
fn no_message() -> Message {
    Message { num_headers: usize(0), method_set: false, method: usize(0), method_len: usize(0), path_set: false, path: usize(0), path_len: usize(0),
        msg_set: false, msg: usize(0), msg_len: usize(0), minor: i32(-1), status: i32(0) }
}
fn flag(x: bool) -> usize { if (x) { usize(1) } else { usize(0) } }
// The result for C, and the places of phr_places in entry_p2.c.
fn give(s: Step, m: Message, places: ref<write,Array<usize,11>>, numbers: ref<write,Array<i32,2>>) -> i32 {
    let p = array_span(places);
    store(element(p, usize(1)), m@num_headers);
    store(element(p, usize(2)), flag(m@method_set));
    store(element(p, usize(3)), m@method);
    store(element(p, usize(4)), m@method_len);
    store(element(p, usize(5)), flag(m@path_set));
    store(element(p, usize(6)), m@path);
    store(element(p, usize(7)), m@path_len);
    store(element(p, usize(8)), flag(m@msg_set));
    store(element(p, usize(9)), m@msg);
    store(element(p, usize(10)), m@msg_len);
    store(element(array_span(numbers), usize(0)), m@minor);
    store(element(array_span(numbers), usize(1)), m@status);
    match s {
        At(at) => { store(element(p, usize(0)), at); i32(0) },
        Partial => { i32(-2) },
        Wrong => { i32(-1) },
    }
}
// kind: 0 a request, 1 a response, 2 only headers.
fn parse(kind: u8, b: span<read,u8>, token_chars: ref<read,Array<u8,256>>, m: ref<write,Message>, headers: ref<write,Headers>, max_headers: usize) -> Step {
    if (kind == u8(0)) { return request(b, token_chars, m, headers, max_headers); } else { unit };
    if (kind == u8(1)) { return response(b, token_chars, m, headers, max_headers); } else { unit };
    header_lines(b, usize(0), token_chars, m, headers, max_headers)
}
export(c) fn phr_parse_pk(kind: u8, nonnull b: span<read,u8>, last_len: usize, nonnull token_chars: ref<read,Array<u8,256>>, nonnull headers: ref<write,Headers>, max_headers: usize, nonnull places: ref<write,Array<usize,11>>, nonnull numbers: ref<write,Array<i32,2>>) -> i32 {
    let m = no_message();
    let complete = if (last_len == usize(0)) { Step::At(usize(0)) } else { is_complete(b, last_len) };
    let s = match complete {
        At(n) => {
            loan_write(m) { |w| parse(kind, b, token_chars, w, headers, max_headers) }
        },
        Partial => { Step::Partial },
        Wrong => { Step::Wrong },
    };
    give(s, m, places, numbers)
}

// ---- The decoder of the chunked encoding. It makes b shorter in place: what was
// decoded is b[0 .. dst], and b[src ..] is still to be read. The states have the
// numbers of the original, because C keeps them between the calls.
sum State { Size, Extension, Data, DataEnd, TrailerStart, TrailerRest }
fn state_of(n: u8) -> State {
    if (n == u8(0)) { return State::Size; } else { unit };
    if (n == u8(1)) { return State::Extension; } else { unit };
    if (n == u8(2)) { return State::Data; } else { unit };
    if (n == u8(3)) { return State::DataEnd; } else { unit };
    if (n == u8(4)) { return State::TrailerStart; } else { unit };
    assert(n == u8(5));
    State::TrailerRest
}
// The value of a digit, or 16.
fn hex_digit(c: u8) -> usize {
    if (c >= u8(48) && c <= u8(57)) { return usize(c - u8(48)); } else { unit };
    if (c >= u8(65) && c <= u8(70)) { return usize(c - u8(55)); } else { unit };
    if (c >= u8(97) && c <= u8(102)) { usize(c - u8(87)) } else { usize(16) }
}
sum Digits { End(usize), Partial, WrongAt(usize) }
fn chunk_size(b: span<read,u8>, from: usize, left: ref<write,usize>, digits: ref<write,u8>) -> Digits {
    loop (at = from) {
        if (at >= len(b)) { return Digits::Partial; } else { unit };
        let d = hex_digit(read(element(b, at)));
        let n = read(digits);
        if (d >= usize(16)) { if (n == u8(0)) { return Digits::WrongAt(at); } else { return Digits::End(at); } } else { unit };
        // 16 digits fill a usize; before that, 16 times the value fits.
        let l = read(left);
        if (n >= u8(16) || l >= usize(1152921504606846976)) { return Digits::WrongAt(at); } else { unit };
        store(left, { l * usize(16) } + d);
        store(digits, n + u8(1));
        continue(at + usize(1));
    }
}
fn expect(b: span<read,u8>, at: usize, c: u8) -> Step {
    if (at < len(b)) { if (read(element(b, at)) == c) { Step::At(at + usize(1)) } else { Step::Wrong } } else { Step::Partial }
}
fn after_lf(b: span<read,u8>, from: usize) -> Step {
    loop (at = from) {
        if (at >= len(b)) { return Step::Partial; } else { unit };
        if (read(element(b, at)) == u8(10)) { return Step::At(at + usize(1)); } else { continue(at + usize(1)); }
    }
}
fn skip_cr(b: span<read,u8>, from: usize) -> Step {
    loop (at = from) {
        if (at >= len(b)) { return Step::Partial; } else { unit };
        if (read(element(b, at)) == u8(13)) { continue(at + usize(1)); } else { return Step::At(at); }
    }
}
// Moves b[src .. src + n] down to dst. dst is never after src, and src + n never after
// the end; if they were, less or nothing would move.
fn move_down(b: span<write,u8>, dst: usize, src: usize, n: usize) -> unit {
    if (dst >= src || src > len(b)) { return unit; } else { unit };
    let room = len(b) - src;
    let k = if (n < room) { n } else { room };
    copy_elements(subspan(b, dst, k), subspan(b, src, k))
}
// What the caller gets: size is how much was decoded, rest how much was not read.
fn stop(b: span<write,u8>, dst: usize, src: usize, size: ref<write,usize>, rest: ref<write,usize>) -> unit {
    let left_over = if (src < len(b)) { len(b) - src } else { usize(0) };
    move_down(b, dst, src, left_over);
    store(size, dst);
    store(rest, left_over)
}
// 0 at the end of the text, -1 if it is wrong, -2 to go on.
export(c) fn phr_decode_pk(nonnull b: span<write,u8>, nonnull left: ref<write,usize>, trailer: bool, nonnull digits: ref<write,u8>, nonnull state: ref<write,u8>, nonnull size: ref<write,usize>, nonnull rest: ref<write,usize>) -> i32 {
    loop (dst = usize(0), src = usize(0), now = state_of(read(state))) {
        if (src >= len(b)) { stop(b, dst, src, size, rest); return i32(-2); } else { unit };
        // What was decoded is never longer than what was read.
        if (dst > src) { return i32(-1); } else { unit };
        match now {
            Size => {
                let at = match chunk_size(b, src, left, digits) {
                    End(n) => { n },
                    Partial => { stop(b, dst, len(b), size, rest); return i32(-2); },
                    WrongAt(n) => { stop(b, dst, n, size, rest); return i32(-1); },
                };
                store(digits, u8(0));
                store(state, u8(1));
                continue(dst, at, State::Extension);
            },
            Extension => {
                let at = match after_lf(b, src) { At(n) => { n }, Partial => { stop(b, dst, len(b), size, rest); return i32(-2); }, Wrong => { return i32(-1); }, };
                if (read(left) != usize(0)) { store(state, u8(2)); continue(dst, at, State::Data); } else { unit };
                if (trailer) { store(state, u8(4)); continue(dst, at, State::TrailerStart); } else { unit };
                stop(b, dst, at, size, rest);
                return i32(0);
            },
            Data => {
                let avail = len(b) - src;
                let l = read(left);
                let n = if (avail < l) { avail } else { l };
                move_down(b, dst, src, n);
                store(left, l - n);
                if (avail >= l) { store(state, u8(3)); continue(dst + n, src + n, State::DataEnd); } else { continue(dst + n, src + n, State::Data); }
            },
            DataEnd => {
                let at = match skip_cr(b, src) { At(n) => { n }, Partial => { stop(b, dst, len(b), size, rest); return i32(-2); }, Wrong => { return i32(-1); }, };
                match expect(b, at, u8(10)) {
                    At(n) => { store(state, u8(0)); continue(dst, n, State::Size); },
                    Partial => { return i32(-2); },
                    Wrong => { stop(b, dst, at, size, rest); return i32(-1); },
                }
            },
            TrailerStart => {
                let at = match skip_cr(b, src) { At(n) => { n }, Partial => { stop(b, dst, len(b), size, rest); return i32(-2); }, Wrong => { return i32(-1); }, };
                match expect(b, at, u8(10)) {
                    At(n) => { stop(b, dst, n, size, rest); return i32(0); },
                    Partial => { return i32(-2); },
                    Wrong => { store(state, u8(5)); continue(dst, at + usize(1), State::TrailerRest); },
                }
            },
            TrailerRest => {
                let at = match after_lf(b, src) { At(n) => { n }, Partial => { stop(b, dst, len(b), size, rest); return i32(-2); }, Wrong => { return i32(-1); }, };
                store(state, u8(4));
                continue(dst, at, State::TrailerStart);
            },
        }
    }
}
export(c) fn phr_is_in_data_pk(state: u8) -> bool { state == u8(2) }
