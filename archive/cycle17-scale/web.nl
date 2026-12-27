// picohttpparser (Copyright (c) 2009-2014 Kazuho Oku, Tokuhiro Matsuno, Daisuke
// Murase, Shigeo Mitsunari; MIT), 066d2b1e, in Pank (P2). What is read in what
// order, what is kept where, and when it ends are as in the original.
//
// - A place in the input is a position in b. Only b gives it a meaning, so a position
//   goes back to C beside the same input (entry_p2.c).
// - Every read stands behind a test of its own function that the input goes on, so no
//   read needs an assert. Where the caller already knows that it goes on, the test
//   can not fail, and it says Partial.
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

// ---- Pieces. All start at from and stop at the end of b.
fn expect(b: span<read,u8>, at: usize, c: u8) -> Step {
    if (at < len(b)) { if (read(element(b, at)) == c) { Step::At(at + usize(1)) } else { Step::Wrong } } else { Step::Partial }
}
// CR LF or LF.
fn line_end(b: span<read,u8>, at: usize) -> Step {
    if (at >= len(b)) { return Step::Partial; } else { unit };
    if (read(element(b, at)) == u8(13)) { expect(b, at + usize(1), u8(10)) } else { expect(b, at, u8(10)) }
}
fn skip_spaces(b: span<read,u8>, from: usize) -> Step {
    loop (at = from) {
        if (at >= len(b)) { return Step::Partial; } else { unit };
        if (read(element(b, at)) == u8(32)) { continue(at + usize(1)); } else { return Step::At(at); }
    }
}
fn skip_blanks(b: span<read,u8>, from: usize) -> Step {
    loop (at = from) {
        if (at >= len(b)) { return Step::Partial; } else { unit };
        if (is_blank(read(element(b, at)))) { continue(at + usize(1)); } else { return Step::At(at); }
    }
}
// The *_end functions give the first place from from on that does not belong to the
// text, or the end of b. The caller then looks for what must stand there.
fn token_end(b: span<read,u8>, from: usize, token_chars: ref<read,Array<u8,256>>) -> usize {
    loop (at = from) {
        if (at >= len(b)) { return at; } else { unit };
        if (read(element(array_span(token_chars), usize(read(element(b, at))))) != u8(0)) { continue(at + usize(1)); } else { return at; }
    }
}
// No control characters and no space.
fn target_end(b: span<read,u8>, from: usize) -> usize {
    loop (at = from) {
        if (at >= len(b)) { return at; } else { unit };
        let c = read(element(b, at));
        if (c > u8(32) && c != u8(127)) { continue(at + usize(1)); } else { return at; }
    }
}
// What most of a line is made of: ASCII, and no control character.
fn is_plain(c: u8) -> bool { c >= u8(32) && c <= u8(126) }
// How many of the first eight characters are plain, up to the first that is not.
fn plain_run(b: span<read,u8>, at: usize) -> usize {
    if (at >= len(b)) { return usize(0); } else { unit };
    if ({ len(b) - at } < usize(8)) { return usize(0); } else { unit };
    let w = subspan(b, at, usize(8));
    if (is_plain(read(element(w, usize(0))))) { unit } else { return usize(0); };
    if (is_plain(read(element(w, usize(1))))) { unit } else { return usize(1); };
    if (is_plain(read(element(w, usize(2))))) { unit } else { return usize(2); };
    if (is_plain(read(element(w, usize(3))))) { unit } else { return usize(3); };
    if (is_plain(read(element(w, usize(4))))) { unit } else { return usize(4); };
    if (is_plain(read(element(w, usize(5))))) { unit } else { return usize(5); };
    if (is_plain(read(element(w, usize(6))))) { unit } else { return usize(6); };
    if (is_plain(read(element(w, usize(7))))) { unit } else { return usize(7); };
    usize(8)
}
// Anything but control characters; a tab may stand in it too. Most characters are plain,
// so this looks at eight of them behind one test of the length.
fn text_end(b: span<read,u8>, from: usize) -> usize {
    loop (start = from) {
        if (start > len(b)) { return start; } else { unit };
        let run = plain_run(b, start);
        if (run > { len(b) - start }) { return start; } else { unit };
        let at = start + run;
        if (run == usize(8)) { continue(at); } else { unit };
        if (at >= len(b)) { return at; } else { unit };
        let c = read(element(b, at));
        if (is_plain(c) || c == u8(9) || c >= u8(128)) { continue(at + usize(1)); } else { return at; }
    }
}
// The end of b[start .. end] without the blanks at its end.
fn trim_end(b: span<read,u8>, start: usize, end: usize) -> usize {
    if (end > len(b)) { return end; } else { unit };
    loop (e = end) {
        if (e <= start) { return e; } else { unit };
        if (is_blank(read(element(b, e - usize(1))))) { continue(e - usize(1)); } else { return e; }
    }
}

// ---- Has the end of the headers come? Go on from what was there at the last call.
fn is_complete(b: span<read,u8>, last_len: usize) -> Step {
    loop (at = if (last_len < usize(3)) { usize(0) } else { last_len - usize(3) }, after_line = false) {
        if (at >= len(b)) { return Step::Partial; } else { unit };
        let c = read(element(b, at));
        if (c != u8(13) && c != u8(10)) { continue(at + usize(1), false); } else { unit };
        let next = match line_end(b, at) { At(n) => { n }, Partial => { return Step::Partial; }, Wrong => { return Step::Wrong; }, };
        if (after_line) { return Step::At(next); } else { continue(next, true); }
    }
}

// ---- The parts of a message.
// HTTP/1.x
fn version(b: span<read,u8>, at: usize, m: ref<write,Message>) -> Step {
    let n = len(b);
    if (at >= n) { return Step::Partial; } else { unit };
    // One character more than the version must be there.
    if ({ n - at } < usize(9)) { return Step::Partial; } else { unit };
    let v = subspan(b, at, usize(9));
    let http = read(element(v, usize(0))) == u8(72) && read(element(v, usize(1))) == u8(84)
        && read(element(v, usize(2))) == u8(84) && read(element(v, usize(3))) == u8(80);
    let one = read(element(v, usize(4))) == u8(47) && read(element(v, usize(5))) == u8(49) && read(element(v, usize(6))) == u8(46);
    let x = read(element(v, usize(7)));
    if (http && one) { unit } else { return Step::Wrong; };
    if (x < u8(48) || x > u8(57)) { return Step::Wrong; } else { unit };
    store(m@minor, i32(x) - i32(48));
    Step::At(at + usize(8))
}
// Three digits, from 100 to 599. status gets each digit when it is read.
fn status_code(b: span<read,u8>, at: usize, m: ref<write,Message>) -> Step {
    let n = len(b);
    if (at >= n) { return Step::Partial; } else { unit };
    // One character more than the digits must be there.
    if ({ n - at } < usize(4)) { return Step::Partial; } else { unit };
    let v = subspan(b, at, usize(4));
    let x = read(element(v, usize(0)));
    if (x < u8(49) || x > u8(53)) { return Step::Wrong; } else { unit };
    let hundreds = { i32(x) - i32(48) } * i32(100);
    store(m@status, hundreds);
    let y = read(element(v, usize(1)));
    if (y < u8(48) || y > u8(57)) { return Step::Wrong; } else { unit };
    let tens = hundreds + { { i32(y) - i32(48) } * i32(10) };
    store(m@status, tens);
    let z = read(element(v, usize(2)));
    if (z < u8(48) || z > u8(57)) { return Step::Wrong; } else { unit };
    store(m@status, tens + { i32(z) - i32(48) });
    Step::At(at + usize(3))
}
// A line that starts with a blank goes on with the value of the header before it, and
// has no name.
fn header_lines(b: span<read,u8>, from: usize, token_chars: ref<read,Array<u8,256>>, m: ref<write,Message>, headers: ref<write,Headers>, max_headers: usize) -> Step {
    loop (at = from, i = usize(0)) {
        if (at >= len(b)) { return Step::Partial; } else { unit };
        let c = read(element(b, at));
        if (c == u8(13) || c == u8(10)) { return line_end(b, at); } else { unit };
        if (i >= max_headers) { return Step::Wrong; } else { unit };
        let named = i == usize(0) || { c != u8(32) && c != u8(9) };
        let name_end = if (named) { token_end(b, at, token_chars) } else { at };
        let value = if (named) {
            let colon = match expect(b, name_end, u8(58)) { At(n) => { n }, Partial => { return Step::Partial; }, Wrong => { return Step::Wrong; }, };
            if (name_end == at) { return Step::Wrong; } else { unit };
            match skip_blanks(b, colon) { At(n) => { n }, Partial => { return Step::Partial; }, Wrong => { return Step::Wrong; }, }
        } else { at };
        let value_end = text_end(b, value);
        let next = match line_end(b, value_end) { At(n) => { n }, Partial => { return Step::Partial; }, Wrong => { return Step::Wrong; }, };
        phr_put_header(headers, i, named, at, size(at, name_end), value, size(value, trim_end(b, value, value_end)));
        store(m@num_headers, i + usize(1));
        continue(next, i + usize(1));
    }
}
fn size(start: usize, end: usize) -> usize { if (start <= end) { end - start } else { usize(0) } }

// ---- The messages.
fn request(b: span<read,u8>, token_chars: ref<read,Array<u8,256>>, m: ref<write,Message>, headers: ref<write,Headers>, max_headers: usize) -> Step {
    if (len(b) == usize(0)) { return Step::Partial; } else { unit };
    // Some clients send an empty line after the body of a POST.
    let c = read(element(b, usize(0)));
    let method = if (c == u8(13) || c == u8(10)) {
        match line_end(b, usize(0)) { At(n) => { n }, Partial => { return Step::Partial; }, Wrong => { return Step::Wrong; }, }
    } else { usize(0) };
    let method_end = token_end(b, method, token_chars);
    let method_next = match expect(b, method_end, u8(32)) { At(n) => { n }, Partial => { return Step::Partial; }, Wrong => { return Step::Wrong; }, };
    store(m@method_set, true);
    store(m@method, method);
    store(m@method_len, size(method, method_end));
    let path = match skip_spaces(b, method_next) { At(n) => { n }, Partial => { return Step::Partial; }, Wrong => { return Step::Wrong; }, };
    let path_end = target_end(b, path);
    let path_next = match expect(b, path_end, u8(32)) { At(n) => { n }, Partial => { return Step::Partial; }, Wrong => { return Step::Wrong; }, };
    store(m@path_set, true);
    store(m@path, path);
    store(m@path_len, size(path, path_end));
    let version_at = match skip_spaces(b, path_next) { At(n) => { n }, Partial => { return Step::Partial; }, Wrong => { return Step::Wrong; }, };
    if (method == method_end || path == path_end) { return Step::Wrong; } else { unit };
    let end = match version(b, version_at, m) { At(n) => { n }, Partial => { return Step::Partial; }, Wrong => { return Step::Wrong; }, };
    match line_end(b, end) {
        At(n) => { header_lines(b, n, token_chars, m, headers, max_headers) },
        Partial => { Step::Partial },
        Wrong => { Step::Wrong },
    }
}
fn response(b: span<read,u8>, token_chars: ref<read,Array<u8,256>>, m: ref<write,Message>, headers: ref<write,Headers>, max_headers: usize) -> Step {
    let version_end = match version(b, usize(0), m) { At(n) => { n }, Partial => { return Step::Partial; }, Wrong => { return Step::Wrong; }, };
    let space = match expect(b, version_end, u8(32)) { At(n) => { n }, Partial => { return Step::Partial; }, Wrong => { return Step::Wrong; }, };
    let status_at = match skip_spaces(b, space) { At(n) => { n }, Partial => { return Step::Partial; }, Wrong => { return Step::Wrong; }, };
    let status_end = match status_code(b, status_at, m) { At(n) => { n }, Partial => { return Step::Partial; }, Wrong => { return Step::Wrong; }, };
    let text_stop = text_end(b, status_end);
    let next = match line_end(b, text_stop) { At(n) => { n }, Partial => { return Step::Partial; }, Wrong => { return Step::Wrong; }, };
    // The message has a space before it, or is empty.
    let msg = match skip_spaces(b, status_end) { At(n) => { n }, Partial => { return Step::Partial; }, Wrong => { return Step::Wrong; }, };
    store(m@msg_set, true);
    store(m@msg, msg);
    store(m@msg_len, size(msg, text_stop));
    if (msg == status_end && status_end != text_stop) { return Step::Wrong; } else { unit };
    header_lines(b, next, token_chars, m, headers, max_headers)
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
sum State { Size, Extension, SizeLf, Data, DataCr, DataLf, TrailerStart, TrailerRest }
fn state_of(n: u8) -> State {
    if (n == u8(0)) { return State::Size; } else { unit };
    if (n == u8(1)) { return State::Extension; } else { unit };
    if (n == u8(2)) { return State::SizeLf; } else { unit };
    if (n == u8(3)) { return State::Data; } else { unit };
    if (n == u8(4)) { return State::DataCr; } else { unit };
    if (n == u8(5)) { return State::DataLf; } else { unit };
    if (n == u8(6)) { return State::TrailerStart; } else { unit };
    assert(n == u8(7));
    State::TrailerRest
}
// The value of a digit, or 16.
fn hex_digit(c: u8) -> usize {
    if (c >= u8(48) && c <= u8(57)) { return usize(c - u8(48)); } else { unit };
    if (c >= u8(65) && c <= u8(70)) { return usize(c - u8(55)); } else { unit };
    if (c >= u8(97) && c <= u8(102)) { usize(c - u8(87)) } else { usize(16) }
}
sum Digits { End(usize), Partial, WrongAt(usize) }
// The size may be followed by blanks, a semicolon or the end of the line.
fn may_follow_size(c: u8) -> bool { is_blank(c) || c == u8(59) || c == u8(13) || c == u8(10) }
fn chunk_size(b: span<read,u8>, from: usize, left: ref<write,usize>, digits: ref<write,u8>) -> Digits {
    loop (at = from) {
        if (at >= len(b)) { return Digits::Partial; } else { unit };
        let c = read(element(b, at));
        let d = hex_digit(c);
        let n = read(digits);
        if (d >= usize(16)) {
            if (n != u8(0) && may_follow_size(c)) { return Digits::End(at); } else { return Digits::WrongAt(at); }
        } else { unit };
        // 16 digits fill a usize; before that, 16 times the value fits.
        let l = read(left);
        if (n >= u8(16) || l >= usize(1152921504606846976)) { return Digits::WrongAt(at); } else { unit };
        store(left, { l * usize(16) } + d);
        store(digits, n + u8(1));
        continue(at + usize(1));
    }
}
// The CR at the end of the line of a size, or the LF that must not be there without it.
fn line_break(b: span<read,u8>, from: usize) -> usize {
    loop (at = from) {
        if (at >= len(b)) { return at; } else { unit };
        let c = read(element(b, at));
        if (c == u8(13) || c == u8(10)) { return at; } else { continue(at + usize(1)); }
    }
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
fn decode(b: span<write,u8>, left: ref<write,usize>, trailer: bool, digits: ref<write,u8>, state: ref<write,u8>, size: ref<write,usize>, rest: ref<write,usize>) -> i32 {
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
                let at = line_break(b, src);
                match expect(b, at, u8(13)) {
                    At(n) => { store(state, u8(2)); continue(dst, n, State::SizeLf); },
                    Partial => { stop(b, dst, at, size, rest); return i32(-2); },
                    Wrong => { stop(b, dst, at, size, rest); return i32(-1); },
                }
            },
            SizeLf => {
                let at = match expect(b, src, u8(10)) { At(n) => { n }, Partial => { stop(b, dst, src, size, rest); return i32(-2); }, Wrong => { stop(b, dst, src, size, rest); return i32(-1); }, };
                if (read(left) != usize(0)) { store(state, u8(3)); continue(dst, at, State::Data); } else { unit };
                if (trailer) { store(state, u8(6)); continue(dst, at, State::TrailerStart); } else { unit };
                stop(b, dst, at, size, rest);
                return i32(0);
            },
            Data => {
                let avail = len(b) - src;
                let l = read(left);
                let n = if (avail < l) { avail } else { l };
                move_down(b, dst, src, n);
                store(left, l - n);
                if (avail >= l) { store(state, u8(4)); continue(dst + n, src + n, State::DataCr); } else { continue(dst + n, src + n, State::Data); }
            },
            DataCr => {
                match expect(b, src, u8(13)) {
                    At(n) => { store(state, u8(5)); continue(dst, n, State::DataLf); },
                    Partial => { stop(b, dst, src, size, rest); return i32(-2); },
                    Wrong => { stop(b, dst, src, size, rest); return i32(-1); },
                }
            },
            DataLf => {
                match expect(b, src, u8(10)) {
                    At(n) => { store(state, u8(0)); continue(dst, n, State::Size); },
                    Partial => { stop(b, dst, src, size, rest); return i32(-2); },
                    Wrong => { stop(b, dst, src, size, rest); return i32(-1); },
                }
            },
            TrailerStart => {
                let at = match skip_cr(b, src) { At(n) => { n }, Partial => { stop(b, dst, len(b), size, rest); return i32(-2); }, Wrong => { return i32(-1); }, };
                match expect(b, at, u8(10)) {
                    At(n) => { stop(b, dst, n, size, rest); return i32(0); },
                    Partial => { return i32(-2); },
                    Wrong => { store(state, u8(7)); continue(dst, at + usize(1), State::TrailerRest); },
                }
            },
            TrailerRest => {
                let at = match after_lf(b, src) { At(n) => { n }, Partial => { stop(b, dst, len(b), size, rest); return i32(-2); }, Wrong => { return i32(-1); }, };
                store(state, u8(6));
                continue(dst, at, State::TrailerStart);
            },
        }
    }
}
// Is most of what came so far not text? At least 100 KB of it, and more than 3/4.
fn too_much_overhead(total: u64, overhead: u64) -> bool {
    assert(overhead <= total);
    overhead >= u64(102400) && { total - overhead } < { total / u64(4) }
}
export(c) fn phr_decode_pk(nonnull b: span<write,u8>, nonnull left: ref<write,usize>, trailer: bool, nonnull digits: ref<write,u8>, nonnull state: ref<write,u8>, nonnull total: ref<write,u64>, nonnull overhead: ref<write,u64>, nonnull size: ref<write,usize>, nonnull rest: ref<write,usize>) -> i32 {
    let n = u64(len(b));
    let t = read(total);
    let t_room = u64(18446744073709551615) - n;
    assert(t <= t_room);
    store(total, t + n);
    let r = decode(b, left, trailer, digits, state, size, rest);
    if (r != i32(-2)) { return r; } else { unit };
    let text = u64(read(size));
    assert(text <= n);
    let more = n - text;
    let o = read(overhead);
    let o_room = u64(18446744073709551615) - more;
    assert(o <= o_room);
    store(overhead, o + more);
    if (too_much_overhead(t + n, o + more)) { i32(-1) } else { i32(-2) }
}
export(c) fn phr_is_in_data_pk(state: u8) -> bool { state == u8(3) }

// ==== A small web server around the parser, without the sockets. ====
// What a request asks for, and the head of the answer. Positions are positions in the
// request b, as above; decoded text goes to a buffer of its own.

// ---- Characters and small numbers
fn lower(c: u8) -> u8 { if (c >= u8(65) && c <= u8(90)) { c + u8(32) } else { c } }
fn is_digit(c: u8) -> bool { c >= u8(48) && c <= u8(57) }
fn hex_character(x: u8) -> u8 { if (x < u8(10)) { u8(48) + x } else { if (x < u8(16)) { u8(87) + x } else { u8(63) } } }
// Letters, digits and - . _ ~ stand for themselves in an address.
fn is_unreserved(c: u8) -> bool {
    let l = lower(c);
    { l >= u8(97) && l <= u8(122) } || is_digit(c) || c == u8(45) || c == u8(46) || c == u8(95) || c == u8(126)
}
fn smaller(a: usize, b: usize) -> usize { if (a < b) { a } else { b } }
// A decimal number that fills b[from .. end]. None if there is something else or it does
// not fit.
fn decimal(b: span<read,u8>, from: usize, end: usize) -> Option<u64> {
    if (from >= end || end > len(b)) { return Option<u64>::None; } else { unit };
    loop (at = from, x = u64(0)) {
        if (at >= end || at >= len(b)) { return Option<u64>::Some(x); } else { unit };
        let c = read(element(b, at));
        if (c < u8(48) || c > u8(57)) { return Option<u64>::None; } else { unit };
        if (x > u64(1844674407370955160)) { return Option<u64>::None; } else { unit };
        continue(at + usize(1), { x * u64(10) } + u64(c - u8(48)));
    }
}

// ---- Writing. used never gets larger than the buffer; full says that something is missing.
struct Written { used: usize, full: bool }
fn write_byte(to: span<write,u8>, w: ref<write,Written>, c: u8) -> unit {
    let n = read(w@used);
    if (n < len(to)) { store(element(to, n), c); store(w@used, n + usize(1)) } else { store(w@full, true) }
}
fn write_part(to: span<write,u8>, w: ref<write,Written>, s: span<read,u8>, from: usize, end: usize) -> unit {
    loop (at = from) {
        if (at >= end || at >= len(s)) { return unit; } else { unit };
        write_byte(to, w, read(element(s, at)));
        continue(at + usize(1));
    }
}
fn write_all(to: span<write,u8>, w: ref<write,Written>, s: span<read,u8>) -> unit {
    let n = read(w@used);
    if (n > len(to)) { store(w@full, true); return unit; } else { unit };
    if (len(s) > { len(to) - n }) { store(w@full, true); return unit; } else { unit };
    copy_elements(subspan(to, n, len(s)), s);
    store(w@used, n + len(s))
}
fn write_number(to: span<write,u8>, w: ref<write,Written>, x: u64) -> unit {
    let highest = loop (p = u64(1)) { if (p > { x / u64(10) }) { break p; } else { if (p > u64(1000000000000000000)) { break p; } else { continue(p * u64(10)); } } };
    loop (p = highest, rest = x) {
        if (p == u64(0)) { return unit; } else { unit };
        let d = u8({ rest / p } % u64(10));
        write_byte(to, w, u8(48) + d);
        continue(p / u64(10), rest % p);
    }
}
fn write_two(to: span<write,u8>, w: ref<write,Written>, x: u64) -> unit {
    let tens = u8({ x / u64(10) } % u64(10));
    let ones = u8(x % u64(10));
    write_byte(to, w, u8(48) + tens);
    write_byte(to, w, u8(48) + ones)
}
fn write_line_end(to: span<write,u8>, w: ref<write,Written>) -> unit { write_byte(to, w, u8(13)); write_byte(to, w, u8(10)) }
fn write_hex(to: span<write,u8>, w: ref<write,Written>, x: u64) -> unit {
    loop (p = u64(1152921504606846976)) {
        if (p == u64(0)) { return unit; } else { unit };
        write_byte(to, w, hex_character(u8({ x / p } % u64(16))));
        continue(p / u64(16));
    }
}

// ---- Addresses
// The first c in b[from .. end], or end.
fn find_byte(b: span<read,u8>, from: usize, end: usize, c: u8) -> usize {
    loop (at = from) {
        if (at >= end || at >= len(b)) { return at; } else { unit };
        if (read(element(b, at)) == c) { return at; } else { continue(at + usize(1)); }
    }
}
sum Decoded { Byte(u8), Escape(u8), Broken }
fn decode_at(b: span<read,u8>, at: usize, end: usize) -> Decoded {
    if (at >= end || at >= len(b)) { return Decoded::Broken; } else { unit };
    let c = read(element(b, at));
    if (c != u8(37)) { return Decoded::Byte(c); } else { unit };
    if ({ end - at } < usize(3) || { len(b) - at } < usize(3)) { return Decoded::Broken; } else { unit };
    let high = hex_digit(read(element(b, at + usize(1))));
    let low = hex_digit(read(element(b, at + usize(2))));
    if (high >= usize(16) || low >= usize(16)) { return Decoded::Broken; } else { unit };
    let x = { high * usize(16) } + low;
    Decoded::Escape(u8(x))
}
// Decodes b[from .. end]. In a form a plus is a blank. False if an escape is broken or
// stands for the byte 0.
fn decode_text(b: span<read,u8>, from: usize, end: usize, form: bool, to: span<write,u8>, w: ref<write,Written>) -> bool {
    loop (at = from) {
        if (at >= end || at >= len(b)) { return true; } else { unit };
        match decode_at(b, at, end) {
            Broken => { return false; },
            Byte(c) => { write_byte(to, w, if (form && c == u8(43)) { u8(32) } else { c }); continue(at + usize(1)); },
            Escape(c) => {
                if (c == u8(0) || { len(b) - at } < usize(3)) { return false; } else { unit };
                write_byte(to, w, c);
                continue(at + usize(3));
            },
        }
    }
}
fn encode_text(s: span<read,u8>, to: span<write,u8>, w: ref<write,Written>) -> unit {
    loop (at = usize(0)) {
        if (at >= len(s)) { return unit; } else { unit };
        let c = read(element(s, at));
        if (is_unreserved(c)) { write_byte(to, w, c); continue(at + usize(1)); } else { unit };
        write_byte(to, w, u8(37));
        write_byte(to, w, hex_character(c / u8(16)));
        write_byte(to, w, hex_character(c % u8(16)));
        continue(at + usize(1));
    }
}
// Removes empty parts, . and .. from the path p[0 .. n] in place and gives the new length,
// or None if .. leads out of the root. The path starts with a slash.
fn clean_path(p: span<write,u8>, n: usize) -> Option<usize> {
    if (n == usize(0) || n > len(p)) { return Option<usize>::None; } else { unit };
    if (read(element(p, usize(0))) != u8(47)) { return Option<usize>::None; } else { unit };
    loop (at = usize(1), used = usize(1)) {
        if (at > n || used > at) { return Option<usize>::Some(used); } else { unit };
        let end = find_byte(p, at, n, u8(47));
        if (end < at || end > n) { return Option<usize>::None; } else { unit };
        let size = end - at;
        let dots = dots_at(p, at, end);
        if (dots == usize(2) && used == usize(1)) { return Option<usize>::None; } else { unit };
        let now = if (dots == usize(2)) { parent(p, used) } else {
            if (size == usize(0) || dots == usize(1)) { used } else { keep_part(p, used, at, size) }
        };
        if (end >= n) { return Option<usize>::Some(now); } else { unit };
        let slash = if (now > usize(1) && now < len(p) && now > used) { store(element(p, now), u8(47)); now + usize(1) } else { now };
        continue(end + usize(1), slash);
    }
}
// 1 for the part . and 2 for the part .., otherwise 0.
fn dots_at(p: span<read,u8>, from: usize, end: usize) -> usize {
    loop (at = from, n = usize(0)) {
        if (at >= end || at >= len(p)) { return n; } else { unit };
        if (read(element(p, at)) != u8(46) || n >= usize(2)) { return usize(0); } else { continue(at + usize(1), n + usize(1)); }
    }
}
// The length without the last part: p[0 .. used] ends in a slash.
fn parent(p: span<read,u8>, used: usize) -> usize {
    if (used < usize(2) || used > len(p)) { return usize(1); } else { unit };
    loop (at = used - usize(1)) {
        if (at < usize(2) || at > len(p)) { return usize(1); } else { unit };
        if (read(element(p, at - usize(1))) == u8(47)) { return at; } else { continue(at - usize(1)); }
    }
}
fn keep_part(p: span<write,u8>, used: usize, at: usize, size: usize) -> usize {
    move_down(p, used, at, size);
    if (used <= len(p) && size <= { len(p) - used }) { used + size } else { used }
}
// Is the name of the pair b[from .. end] this one? The name ends at the first =.
fn is_named(b: span<read,u8>, from: usize, end: usize, name: span<read,u8>) -> bool {
    loop (at = from, i = usize(0)) {
        let c = if (at < end && at < len(b)) { read(element(b, at)) } else { u8(61) };
        if (i >= len(name)) { return c == u8(61); } else { unit };
        if (c == u8(61) || c != read(element(name, i))) { return false; } else { unit };
        if (at < len(b)) { continue(at + usize(1), i + usize(1)); } else { return false; }
    }
}
// Where the value of a name in a=1&b=2 or a=1; b=2 starts and ends. mark is & or ;
struct Part { start: usize, end: usize }
fn value_of(b: span<read,u8>, from: usize, end: usize, mark: u8, name: span<read,u8>) -> Option<Part> {
    loop (at = from) {
        if (at >= end || at >= len(b)) { return Option<Part>::None; } else { unit };
        if (read(element(b, at)) == u8(32)) { continue(at + usize(1)); } else { unit };
        let stop = find_byte(b, at, end, mark);
        if (is_named(b, at, stop, name)) {
            let equal = find_byte(b, at, stop, u8(61));
            return Option<Part>::Some(Part { start: if (equal < stop) { equal + usize(1) } else { stop }, end: stop });
        } else { unit };
        if (stop < len(b)) { continue(stop + usize(1)); } else { return Option<Part>::None; }
    }
}

// ---- Headers
// Is b[from .. end] this text, whether its letters are large or small? text has small ones.
fn is_text(b: span<read,u8>, from: usize, end: usize, text: span<read,u8>) -> bool {
    if (from > end || end > len(b)) { return false; } else { unit };
    let size = end - from;
    if (size != len(text)) { return false; } else { unit };
    let part = subspan(b, from, size);
    loop (i = usize(0)) {
        if (i >= len(part) || i >= len(text)) { return true; } else { unit };
        if (lower(read(element(part, i))) != read(element(text, i))) { return false; } else { continue(i + usize(1)); }
    }
}
// Does a list such as "gzip, Close" have this word? Weights behind a ; do not count.
fn has_word(b: span<read,u8>, from: usize, end: usize, word: span<read,u8>) -> bool {
    loop (at = from) {
        if (at >= end || at >= len(b)) { return false; } else { unit };
        if (is_blank(read(element(b, at)))) { continue(at + usize(1)); } else { unit };
        let stop = find_byte(b, at, end, u8(44));
        let weight = find_byte(b, at, stop, u8(59));
        if (is_text(b, at, trim_end(b, at, weight), word)) { return true; } else { unit };
        if (stop < len(b)) { continue(stop + usize(1)); } else { return false; }
    }
}
// Range: bytes=a-b, bytes=a- or bytes=-n for something with total bytes. first is the
// first byte and count the number of bytes. All says to send everything, None that the
// range is outside.
sum Range { All, Outside, From(u64), Wrong }
fn range_first(b: span<read,u8>, from: usize, end: usize, total: u64, count: ref<write,u64>) -> Range {
    let equal = find_byte(b, from, end, u8(61));
    if (equal >= end || equal >= len(b)) { return Range::Wrong; } else { unit };
    let start = equal + usize(1);
    let dash = find_byte(b, start, end, u8(45));
    if (dash >= end || dash >= len(b)) { return Range::Wrong; } else { unit };
    let last_at = dash + usize(1);
    if (find_byte(b, start, end, u8(44)) < end) { return Range::All; } else { unit };
    if (dash == start) {
        let n = match decimal(b, last_at, end) { None => { return Range::Wrong; }, Some(n) => { n }, };
        if (n == u64(0) || total == u64(0)) { return Range::Outside; } else { unit };
        let k = if (n < total) { n } else { total };
        store(count, k);
        return Range::From(total - k);
    } else { unit };
    let first = match decimal(b, start, dash) { None => { return Range::Wrong; }, Some(n) => { n }, };
    if (first >= total) { return Range::Outside; } else { unit };
    let left = total - first;
    if (last_at >= end) { store(count, left); return Range::From(first); } else { unit };
    let last = match decimal(b, last_at, end) { None => { return Range::Wrong; }, Some(n) => { n }, };
    if (last < first) { return Range::Wrong; } else { unit };
    let wanted = last - first;
    store(count, if (wanted < left) { wanted + u64(1) } else { left });
    Range::From(first)
}

// ---- Dates, such as Sun, 06 Nov 1994 08:49:37 GMT
struct Day { year: u64, month: u64, day: u64 }
// The date of a number of days after 1 January 1970, by eras of 400 years that start in March.
fn civil(days: u64) -> Day {
    let z = { days % u64(100000000) } + u64(719468);
    let era = z / u64(146097);
    let doe = z % u64(146097);
    let a = doe / u64(1460);
    let c = doe / u64(36524);
    let e = doe / u64(146096);
    let up = { doe + c } - e;
    let yoe = if (up >= a) { { up - a } / u64(365) } else { u64(0) };
    let year = yoe + { era * u64(400) };
    let before = { { yoe * u64(365) } + { yoe / u64(4) } } - { yoe / u64(100) };
    let doy = if (doe >= before) { doe - before } else { u64(0) };
    let mp = { { { doy % u64(366) } * u64(5) } + u64(2) } / u64(153);
    let gone = { { mp * u64(153) } + u64(2) } / u64(5);
    let day = if (doy >= gone) { { doy - gone } + u64(1) } else { u64(1) };
    let month = if (mp < u64(10)) { mp + u64(3) } else { mp - u64(9) };
    Day { year: if (month <= u64(2)) { year + u64(1) } else { year }, month: month, day: day }
}
fn write_name_of(to: span<write,u8>, w: ref<write,Written>, names: span<read,u8>, i: u64) -> unit {
    let at = usize({ i % u64(12) } * u64(3));
    write_part(to, w, names, at, at + usize(3))
}
fn write_date(to: span<write,u8>, w: ref<write,Written>, seconds: u64) -> unit {
    let week = Array<u8,21>{u8(84), u8(104), u8(117), u8(70), u8(114), u8(105), u8(83), u8(97), u8(116), u8(83), u8(117), u8(110), u8(77), u8(111), u8(110), u8(84), u8(117), u8(101), u8(87), u8(101), u8(100)};
    let year = Array<u8,36>{u8(74), u8(97), u8(110), u8(70), u8(101), u8(98), u8(77), u8(97), u8(114), u8(65), u8(112), u8(114), u8(77), u8(97), u8(121), u8(74), u8(117), u8(110), u8(74), u8(117), u8(108), u8(65), u8(117), u8(103), u8(83), u8(101), u8(112), u8(79), u8(99), u8(116), u8(78), u8(111), u8(118), u8(68), u8(101), u8(99)};
    let days = seconds / u64(86400);
    let second = seconds % u64(86400);
    let d = civil(days);
    loan_read(week) { |r| write_name_of(to, w, array_span(r), days % u64(7)) };
    write_byte(to, w, u8(44));
    write_byte(to, w, u8(32));
    write_two(to, w, d@day);
    write_byte(to, w, u8(32));
    let m = d@month;
    loan_read(year) { |r| write_name_of(to, w, array_span(r), if (m > u64(0)) { m - u64(1) } else { u64(0) }) };
    write_byte(to, w, u8(32));
    write_number(to, w, d@year);
    write_byte(to, w, u8(32));
    write_two(to, w, second / u64(3600));
    write_byte(to, w, u8(58));
    write_two(to, w, { second / u64(60) } % u64(60));
    write_byte(to, w, u8(58));
    write_two(to, w, second % u64(60));
    write_byte(to, w, u8(32));
    write_byte(to, w, u8(71));
    write_byte(to, w, u8(77));
    write_byte(to, w, u8(84))
}

// The number of a month from its three letters, or 0.
fn month_of(b: span<read,u8>, from: usize, names: span<read,u8>) -> u64 {
    loop (i = u64(0), at = usize(0)) {
        if (i >= u64(12) || at > usize(33)) { return u64(0); } else { unit };
        if (same_three(b, from, names, at)) { return i + u64(1); } else { continue(i + u64(1), at + usize(3)); }
    }
}
fn same_three(b: span<read,u8>, from: usize, names: span<read,u8>, at: usize) -> bool {
    if (from > len(b) || at > len(names)) { return false; } else { unit };
    if ({ len(b) - from } < usize(3) || { len(names) - at } < usize(3)) { return false; } else { unit };
    let x = subspan(b, from, usize(3));
    let y = subspan(names, at, usize(3));
    read(element(x, usize(0))) == read(element(y, usize(0))) && read(element(x, usize(1))) == read(element(y, usize(1)))
        && read(element(x, usize(2))) == read(element(y, usize(2)))
}
// Days from 1 January 1970 to a date from then on.
fn days_until(year: u64, month: u64, day: u64) -> Option<u64> {
    if (year < u64(1970) || year > u64(9999) || month == u64(0) || month > u64(12) || day == u64(0) || day > u64(31)) { return Option<u64>::None; } else { unit };
    let y = if (month <= u64(2)) { year - u64(1) } else { year };
    let m = if (month > u64(2)) { month - u64(3) } else { month + u64(9) };
    let era = y / u64(400);
    let yoe = y % u64(400);
    let doy = { { { m * u64(153) } + u64(2) } / u64(5) } + { day - u64(1) };
    let doe = { { { yoe * u64(365) } + { yoe / u64(4) } } - { yoe / u64(100) } } + doy;
    let all = { era * u64(146097) } + doe;
    if (all >= u64(719468)) { Option<u64>::Some(all - u64(719468)) } else { Option<u64>::None }
}
// Reads the form that write_date writes. All 29 characters must be there.
fn read_date(b: span<read,u8>, from: usize, end: usize) -> Option<u64> {
    if (from > end || end > len(b)) { return Option<u64>::None; } else { unit };
    if ({ end - from } != usize(29)) { return Option<u64>::None; } else { unit };
    let d = subspan(b, from, usize(29));
    let year = Array<u8,36>{u8(74), u8(97), u8(110), u8(70), u8(101), u8(98), u8(77), u8(97), u8(114), u8(65), u8(112), u8(114), u8(77), u8(97), u8(121), u8(74), u8(117), u8(110), u8(74), u8(117), u8(108), u8(65), u8(117), u8(103), u8(83), u8(101), u8(112), u8(79), u8(99), u8(116), u8(78), u8(111), u8(118), u8(68), u8(101), u8(99)};
    let month = loan_read(year) { |r| month_of(d, usize(8), array_span(r)) };
    let day = match decimal(d, usize(5), usize(7)) { None => { return Option<u64>::None; }, Some(x) => { x }, };
    let y = match decimal(d, usize(12), usize(16)) { None => { return Option<u64>::None; }, Some(x) => { x }, };
    let hour = match decimal(d, usize(17), usize(19)) { None => { return Option<u64>::None; }, Some(x) => { x }, };
    let minute = match decimal(d, usize(20), usize(22)) { None => { return Option<u64>::None; }, Some(x) => { x }, };
    let second = match decimal(d, usize(23), usize(25)) { None => { return Option<u64>::None; }, Some(x) => { x }, };
    if (hour > u64(23) || minute > u64(59) || second > u64(60)) { return Option<u64>::None; } else { unit };
    let days = match days_until(y, month, day) { None => { return Option<u64>::None; }, Some(x) => { x }, };
    if (days > u64(4000000)) { return Option<u64>::None; } else { unit };
    let hours = { days * u64(24) } + hour;
    Option<u64>::Some({ { { hours * u64(60) } + minute } * u64(60) } + second)
}

// ---- Which part of the server answers. The table has one pattern in a line, such as
// /user/:id/file/*; :x is one part of the path and * at the end is all the rest.
fn matches(table: span<read,u8>, from: usize, end: usize, p: span<read,u8>) -> bool {
    loop (i = from, j = usize(0)) {
        let c = if (i < end && i < len(table)) { read(element(table, i)) } else { u8(10) };
        if (c == u8(42)) { return true; } else { unit };
        if (j >= len(p)) { return c == u8(10); } else { unit };
        if (c == u8(10)) { return false; } else { unit };
        if (c == u8(58)) {
            let stop = find_byte(p, j, len(p), u8(47));
            if (stop == j) { return false; } else { unit };
            continue(find_byte(table, i, end, u8(47)), stop);
        } else { unit };
        if (c != read(element(p, j)) || i >= len(table)) { return false; } else { continue(i + usize(1), j + usize(1)); }
    }
}
// The number of the first line that fits, from 0 on.
fn route(table: span<read,u8>, p: span<read,u8>) -> Option<usize> {
    loop (at = usize(0), n = usize(0)) {
        if (at >= len(table) || n >= usize(65536)) { return Option<usize>::None; } else { unit };
        let end = find_byte(table, at, len(table), u8(10));
        if (matches(table, at, end, p)) { return Option<usize>::Some(n); } else { unit };
        if (end < len(table)) { continue(end + usize(1), n + usize(1)); } else { return Option<usize>::None; }
    }
}

// ---- The answer
// A mark for a content, so that a client can ask whether it has changed.
fn etag(s: span<read,u8>) -> u64 {
    loop (at = usize(0), low = u64(2166136261), high = u64(16777619)) {
        if (at >= len(s)) { return { { high % u64(4294967296) } * u64(4294967296) } + { low % u64(4294967296) }; } else { unit };
        let c = u64(read(element(s, at)));
        let a = { { low % u64(4294967296) } * u64(16777619) } + c;
        continue(at + usize(1), a, { { high % u64(4294967296) } * u64(31) } + { a % u64(65521) });
    }
}
fn write_status(to: span<write,u8>, w: ref<write,Written>, status: u64, close: bool) -> unit {
    let start = Array<u8,9>{u8(72), u8(84), u8(84), u8(80), u8(47), u8(49), u8(46), u8(49), u8(32)};
    loan_read(start) { |r| write_all(to, w, array_span(r)) };
    write_number(to, w, status % u64(1000));
    write_byte(to, w, u8(32));
    write_line_end(to, w);
    if (close) {
        let line = Array<u8,19>{u8(67), u8(111), u8(110), u8(110), u8(101), u8(99), u8(116), u8(105), u8(111), u8(110), u8(58), u8(32), u8(99), u8(108), u8(111), u8(115), u8(101), u8(13), u8(10)};
        loan_read(line) { |r| write_all(to, w, array_span(r)) }
    } else { unit }
}
fn write_length(to: span<write,u8>, w: ref<write,Written>, n: u64) -> unit {
    let name = Array<u8,16>{u8(67), u8(111), u8(110), u8(116), u8(101), u8(110), u8(116), u8(45), u8(76), u8(101), u8(110), u8(103), u8(116), u8(104), u8(58), u8(32)};
    loan_read(name) { |r| write_all(to, w, array_span(r)) };
    write_number(to, w, n);
    write_line_end(to, w)
}
fn write_etag(to: span<write,u8>, w: ref<write,Written>, tag: u64) -> unit {
    let name = Array<u8,6>{u8(69), u8(84), u8(97), u8(103), u8(58), u8(32)};
    loan_read(name) { |r| write_all(to, w, array_span(r)) };
    write_byte(to, w, u8(34));
    write_hex(to, w, tag);
    write_byte(to, w, u8(34));
    write_line_end(to, w)
}
fn write_date_line(to: span<write,u8>, w: ref<write,Written>, seconds: u64) -> unit {
    let name = Array<u8,6>{u8(68), u8(97), u8(116), u8(101), u8(58), u8(32)};
    loan_read(name) { |r| write_all(to, w, array_span(r)) };
    write_date(to, w, seconds);
    write_line_end(to, w)
}
// "Content-Range: bytes first-last/total"
fn write_range(to: span<write,u8>, w: ref<write,Written>, first: u64, count: u64, total: u64) -> unit {
    let name = Array<u8,21>{u8(67), u8(111), u8(110), u8(116), u8(101), u8(110), u8(116), u8(45), u8(82), u8(97), u8(110), u8(103), u8(101), u8(58), u8(32), u8(98), u8(121), u8(116), u8(101), u8(115), u8(32)};
    loan_read(name) { |r| write_all(to, w, array_span(r)) };
    write_number(to, w, first);
    write_byte(to, w, u8(45));
    let gone = if (count > u64(0)) { count - u64(1) } else { u64(0) };
    write_number(to, w, if (first <= { u64(18446744073709551615) - gone }) { first + gone } else { first });
    write_byte(to, w, u8(47));
    write_number(to, w, total);
    write_line_end(to, w)
}
// One chunk of the chunked encoding; an empty one ends the text.
fn write_chunk(to: span<write,u8>, w: ref<write,Written>, s: span<read,u8>) -> unit {
    let n = u64(len(s));
    let highest = loop (p = u64(1)) { if (p > { n / u64(16) } || p > u64(1152921504606846975)) { break p; } else { continue(p * u64(16)); } };
    loop (p = highest) {
        if (p == u64(0)) { break unit; } else { unit };
        write_byte(to, w, hex_character(u8({ n / p } % u64(16))));
        continue(p / u64(16));
    };
    write_line_end(to, w);
    write_all(to, w, s);
    write_line_end(to, w)
}

// Text for a page: the characters with a meaning in HTML become their names.
fn write_escaped(to: span<write,u8>, w: ref<write,Written>, s: span<read,u8>) -> unit {
    loop (at = usize(0)) {
        if (at >= len(s)) { return unit; } else { unit };
        let c = read(element(s, at));
        let fits = write_entity(to, w, c);
        if (fits) { unit } else { write_byte(to, w, c) };
        continue(at + usize(1));
    }
}
fn next_semicolon(s: span<read,u8>, from: usize) -> usize {
    let at = find_byte(s, from, len(s), u8(59));
    if (at < len(s)) { at + usize(1) } else { at }
}
// &amp; &lt; &gt; &quot; and &#39; - false for any other character.
fn write_entity(to: span<write,u8>, w: ref<write,Written>, c: u8) -> bool {
    let names = Array<u8,24>{u8(38), u8(97), u8(109), u8(112), u8(59), u8(38), u8(108), u8(116), u8(59), u8(38), u8(103), u8(116), u8(59), u8(38), u8(113), u8(117), u8(111), u8(116), u8(59), u8(38), u8(35), u8(51), u8(57), u8(59)};
    let from = if (c == u8(38)) { usize(0) } else { if (c == u8(60)) { usize(5) } else { if (c == u8(62)) { usize(9) } else {
        if (c == u8(34)) { usize(13) } else { if (c == u8(39)) { usize(19) } else { return false; } } } } };
    loan_read(names) { |r| let text = array_span(r); write_part(to, w, text, from, next_semicolon(text, from)) };
    true
}

// ---- From C. Every function gives what it wrote, or -1.
fn total_written(w: Written) -> i64 {
    let n = w@used;
    if (w@full || n > usize(9223372036854775807)) { i64(-1) } else { i64(n) }
}
export(c) fn web_path(nonnull b: span<read,u8>, start: usize, size_of_path: usize, nonnull to: span<write,u8>) -> i64 {
    if (start > len(b)) { return i64(-1); } else { unit };
    if (size_of_path > { len(b) - start }) { return i64(-1); } else { unit };
    let end = find_byte(b, start, start + size_of_path, u8(63));
    let w = Written { used: usize(0), full: false };
    let fine = loan_write(w) { |r| decode_text(b, start, end, false, to, r) };
    if (fine) { unit } else { return i64(-1); };
    match clean_path(to, w@used) { None => { i64(-1) }, Some(n) => { total_written(Written { used: n, full: w@full }) }, }
}
export(c) fn web_value(nonnull b: span<read,u8>, start: usize, end: usize, mark: u8, nonnull name: span<read,u8>, nonnull to: span<write,u8>) -> i64 {
    let v = match value_of(b, start, end, mark, name) { None => { return i64(-2); }, Some(v) => { v }, };
    let w = Written { used: usize(0), full: false };
    let fine = loan_write(w) { |r| decode_text(b, v@start, v@end, mark == u8(38), to, r) };
    if (fine) { total_written(w) } else { i64(-1) }
}
export(c) fn web_encode(nonnull s: span<read,u8>, nonnull to: span<write,u8>) -> i64 {
    let w = Written { used: usize(0), full: false };
    loan_write(w) { |r| encode_text(s, to, r) };
    total_written(w)
}
export(c) fn web_route(nonnull table: span<read,u8>, nonnull p: span<read,u8>) -> i64 {
    match route(table, p) { None => { i64(-1) }, Some(n) => { if (n < usize(65536)) { i64(n) } else { i64(-1) } }, }
}
export(c) fn web_has(nonnull b: span<read,u8>, start: usize, end: usize, nonnull word: span<read,u8>) -> bool { has_word(b, start, end, word) }
export(c) fn web_is(nonnull b: span<read,u8>, start: usize, end: usize, nonnull name: span<read,u8>) -> bool { is_text(b, start, end, name) }
// The head of the answer for a content. range is a part of b, or empty; places gets the
// first byte to send and their number.
export(c) fn web_head(nonnull b: span<read,u8>, range_start: usize, range_end: usize, nonnull content: span<read,u8>, seconds: u64, close: bool, nonnull places: ref<write,Array<u64,2>>, nonnull to: span<write,u8>) -> i64 {
    let total = u64(len(content));
    let count = total;
    let asked = if (range_start < range_end) { loan_write(count) { |c| range_first(b, range_start, range_end, total, c) } } else { Range::All };
    let first = match asked { From(n) => { n }, All => { u64(0) }, Outside => { u64(0) }, Wrong => { u64(0) }, };
    let status = match asked { From(n) => { u64(206) }, All => { u64(200) }, Outside => { u64(416) }, Wrong => { u64(200) }, };
    let size = if (status == u64(416)) { u64(0) } else { count };
    let w = Written { used: usize(0), full: false };
    loan_write(w) { |r|
        write_status(to, r, status, close);
        write_date_line(to, r, seconds);
        write_etag(to, r, etag(content));
        if (status == u64(206)) { write_range(to, r, first, size, total) } else { unit };
        write_length(to, r, size);
        write_line_end(to, r)
    };
    let p = array_span(places);
    store(element(p, usize(0)), first);
    store(element(p, usize(1)), size);
    total_written(w)
}
export(c) fn web_chunk(nonnull s: span<read,u8>, nonnull to: span<write,u8>) -> i64 {
    let w = Written { used: usize(0), full: false };
    loan_write(w) { |r| write_chunk(to, r, s) };
    total_written(w)
}
export(c) fn web_escape(nonnull s: span<read,u8>, nonnull to: span<write,u8>) -> i64 {
    let w = Written { used: usize(0), full: false };
    loan_write(w) { |r| write_escaped(to, r, s) };
    total_written(w)
}
// Has the content changed since the date b[start .. end]? A date that can not be read counts
// as a change.
export(c) fn web_changed_since(nonnull b: span<read,u8>, start: usize, end: usize, changed: u64) -> bool {
    match read_date(b, start, end) { None => { true }, Some(t) => { changed > t }, }
}
