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
// Three digits. status gets each digit when it is read.
fn status_code(b: span<read,u8>, at: usize, m: ref<write,Message>) -> Step {
    let n = len(b);
    if (at >= n) { return Step::Partial; } else { unit };
    // One character more than the digits must be there.
    if ({ n - at } < usize(4)) { return Step::Partial; } else { unit };
    let v = subspan(b, at, usize(4));
    let x = read(element(v, usize(0)));
    if (x < u8(48) || x > u8(57)) { return Step::Wrong; } else { unit };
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

// ==== The same once more, under other names. ====
// picohttpparser (Copyright (c) 2009-2014 Kazuho Oku, Tokuhiro Matsuno, Daisuke
// Murase, Shigeo Mitsunari; MIT), 066d2b1e, in Pank (P2). What is read in what
// order, what is kept where, and when it ends are as in the original.
//
// - A place in the input is a position in b. Only b gives it a meaning, so a position
//   goes back to C beside the same input (entry_p2.c).
// - Every read stands behind a test of its own function that the input goes on, so no
//   read needs an assert. Where the caller already knows that it goes on, the test
//   can not fail, and it says Partial.
sum Step_2 { At(usize), Partial, Wrong }
// What was found so far. It goes to the caller also at Partial and Wrong.
struct Message_2 {
    num_headers: usize,
    method_set: bool, method: usize, method_len: usize,
    path_set: bool, path: usize, path_len: usize,
    msg_set: bool, msg: usize, msg_len: usize,
    minor: i32, status: i32
}

// The array of the caller of C. It has max_headers places.

fn is_blank_2(c: u8) -> bool { c == u8(32) || c == u8(9) }

// ---- Pieces. All start at from and stop at the end of b.
fn expect_2(b: span<read,u8>, at: usize, c: u8) -> Step_2 {
    if (at < len(b)) { if (read(element(b, at)) == c) { Step_2::At(at + usize(1)) } else { Step_2::Wrong } } else { Step_2::Partial }
}
// CR LF or LF.
fn line_end_2(b: span<read,u8>, at: usize) -> Step_2 {
    if (at >= len(b)) { return Step_2::Partial; } else { unit };
    if (read(element(b, at)) == u8(13)) { expect_2(b, at + usize(1), u8(10)) } else { expect_2(b, at, u8(10)) }
}
fn skip_spaces_2(b: span<read,u8>, from: usize) -> Step_2 {
    loop (at = from) {
        if (at >= len(b)) { return Step_2::Partial; } else { unit };
        if (read(element(b, at)) == u8(32)) { continue(at + usize(1)); } else { return Step_2::At(at); }
    }
}
fn skip_blanks_2(b: span<read,u8>, from: usize) -> Step_2 {
    loop (at = from) {
        if (at >= len(b)) { return Step_2::Partial; } else { unit };
        if (is_blank_2(read(element(b, at)))) { continue(at + usize(1)); } else { return Step_2::At(at); }
    }
}
// The *_end functions give the first place from from on that does not belong to the
// text, or the end of b. The caller then looks for what must stand there.
fn token_end_2(b: span<read,u8>, from: usize, token_chars: ref<read,Array<u8,256>>) -> usize {
    loop (at = from) {
        if (at >= len(b)) { return at; } else { unit };
        if (read(element(array_span(token_chars), usize(read(element(b, at))))) != u8(0)) { continue(at + usize(1)); } else { return at; }
    }
}
// No control characters and no space.
fn target_end_2(b: span<read,u8>, from: usize) -> usize {
    loop (at = from) {
        if (at >= len(b)) { return at; } else { unit };
        let c = read(element(b, at));
        if (c > u8(32) && c != u8(127)) { continue(at + usize(1)); } else { return at; }
    }
}
// What most of a line is made of: ASCII, and no control character.
fn is_plain_2(c: u8) -> bool { c >= u8(32) && c <= u8(126) }
// How many of the first eight characters are plain, up to the first that is not.
fn plain_run_2(b: span<read,u8>, at: usize) -> usize {
    if (at >= len(b)) { return usize(0); } else { unit };
    if ({ len(b) - at } < usize(8)) { return usize(0); } else { unit };
    let w = subspan(b, at, usize(8));
    if (is_plain_2(read(element(w, usize(0))))) { unit } else { return usize(0); };
    if (is_plain_2(read(element(w, usize(1))))) { unit } else { return usize(1); };
    if (is_plain_2(read(element(w, usize(2))))) { unit } else { return usize(2); };
    if (is_plain_2(read(element(w, usize(3))))) { unit } else { return usize(3); };
    if (is_plain_2(read(element(w, usize(4))))) { unit } else { return usize(4); };
    if (is_plain_2(read(element(w, usize(5))))) { unit } else { return usize(5); };
    if (is_plain_2(read(element(w, usize(6))))) { unit } else { return usize(6); };
    if (is_plain_2(read(element(w, usize(7))))) { unit } else { return usize(7); };
    usize(8)
}
// Anything but control characters; a tab may stand in it too. Most characters are plain,
// so this looks at eight of them behind one test of the length.
fn text_end_2(b: span<read,u8>, from: usize) -> usize {
    loop (start = from) {
        if (start > len(b)) { return start; } else { unit };
        let run = plain_run_2(b, start);
        if (run > { len(b) - start }) { return start; } else { unit };
        let at = start + run;
        if (run == usize(8)) { continue(at); } else { unit };
        if (at >= len(b)) { return at; } else { unit };
        let c = read(element(b, at));
        if (is_plain_2(c) || c == u8(9) || c >= u8(128)) { continue(at + usize(1)); } else { return at; }
    }
}
// The end of b[start .. end] without the blanks at its end.
fn trim_end_2(b: span<read,u8>, start: usize, end: usize) -> usize {
    if (end > len(b)) { return end; } else { unit };
    loop (e = end) {
        if (e <= start) { return e; } else { unit };
        if (is_blank_2(read(element(b, e - usize(1))))) { continue(e - usize(1)); } else { return e; }
    }
}

// ---- Has the end of the headers come? Go on from what was there at the last call.
fn is_complete_2(b: span<read,u8>, last_len: usize) -> Step_2 {
    loop (at = if (last_len < usize(3)) { usize(0) } else { last_len - usize(3) }, after_line = false) {
        if (at >= len(b)) { return Step_2::Partial; } else { unit };
        let c = read(element(b, at));
        if (c != u8(13) && c != u8(10)) { continue(at + usize(1), false); } else { unit };
        let next = match line_end_2(b, at) { At(n) => { n }, Partial => { return Step_2::Partial; }, Wrong => { return Step_2::Wrong; }, };
        if (after_line) { return Step_2::At(next); } else { continue(next, true); }
    }
}

// ---- The parts of a message.
// HTTP/1.x
fn version_2(b: span<read,u8>, at: usize, m: ref<write,Message_2>) -> Step_2 {
    let n = len(b);
    if (at >= n) { return Step_2::Partial; } else { unit };
    // One character more than the version must be there.
    if ({ n - at } < usize(9)) { return Step_2::Partial; } else { unit };
    let v = subspan(b, at, usize(9));
    let http = read(element(v, usize(0))) == u8(72) && read(element(v, usize(1))) == u8(84)
        && read(element(v, usize(2))) == u8(84) && read(element(v, usize(3))) == u8(80);
    let one = read(element(v, usize(4))) == u8(47) && read(element(v, usize(5))) == u8(49) && read(element(v, usize(6))) == u8(46);
    let x = read(element(v, usize(7)));
    if (http && one) { unit } else { return Step_2::Wrong; };
    if (x < u8(48) || x > u8(57)) { return Step_2::Wrong; } else { unit };
    store(m@minor, i32(x) - i32(48));
    Step_2::At(at + usize(8))
}
// Three digits. status gets each digit when it is read.
fn status_code_2(b: span<read,u8>, at: usize, m: ref<write,Message_2>) -> Step_2 {
    let n = len(b);
    if (at >= n) { return Step_2::Partial; } else { unit };
    // One character more than the digits must be there.
    if ({ n - at } < usize(4)) { return Step_2::Partial; } else { unit };
    let v = subspan(b, at, usize(4));
    let x = read(element(v, usize(0)));
    if (x < u8(48) || x > u8(57)) { return Step_2::Wrong; } else { unit };
    let hundreds = { i32(x) - i32(48) } * i32(100);
    store(m@status, hundreds);
    let y = read(element(v, usize(1)));
    if (y < u8(48) || y > u8(57)) { return Step_2::Wrong; } else { unit };
    let tens = hundreds + { { i32(y) - i32(48) } * i32(10) };
    store(m@status, tens);
    let z = read(element(v, usize(2)));
    if (z < u8(48) || z > u8(57)) { return Step_2::Wrong; } else { unit };
    store(m@status, tens + { i32(z) - i32(48) });
    Step_2::At(at + usize(3))
}
// A line that starts with a blank goes on with the value of the header before it, and
// has no name.
fn header_lines_2(b: span<read,u8>, from: usize, token_chars: ref<read,Array<u8,256>>, m: ref<write,Message_2>, headers: ref<write,Headers>, max_headers: usize) -> Step_2 {
    loop (at = from, i = usize(0)) {
        if (at >= len(b)) { return Step_2::Partial; } else { unit };
        let c = read(element(b, at));
        if (c == u8(13) || c == u8(10)) { return line_end_2(b, at); } else { unit };
        if (i >= max_headers) { return Step_2::Wrong; } else { unit };
        let named = i == usize(0) || { c != u8(32) && c != u8(9) };
        let name_end = if (named) { token_end_2(b, at, token_chars) } else { at };
        let value = if (named) {
            let colon = match expect_2(b, name_end, u8(58)) { At(n) => { n }, Partial => { return Step_2::Partial; }, Wrong => { return Step_2::Wrong; }, };
            if (name_end == at) { return Step_2::Wrong; } else { unit };
            match skip_blanks_2(b, colon) { At(n) => { n }, Partial => { return Step_2::Partial; }, Wrong => { return Step_2::Wrong; }, }
        } else { at };
        let value_end = text_end_2(b, value);
        let next = match line_end_2(b, value_end) { At(n) => { n }, Partial => { return Step_2::Partial; }, Wrong => { return Step_2::Wrong; }, };
        phr_put_header(headers, i, named, at, size_2(at, name_end), value, size_2(value, trim_end_2(b, value, value_end)));
        store(m@num_headers, i + usize(1));
        continue(next, i + usize(1));
    }
}
fn size_2(start: usize, end: usize) -> usize { if (start <= end) { end - start } else { usize(0) } }

// ---- The messages.
fn request_2(b: span<read,u8>, token_chars: ref<read,Array<u8,256>>, m: ref<write,Message_2>, headers: ref<write,Headers>, max_headers: usize) -> Step_2 {
    if (len(b) == usize(0)) { return Step_2::Partial; } else { unit };
    // Some clients send an empty line after the body of a POST.
    let c = read(element(b, usize(0)));
    let method = if (c == u8(13) || c == u8(10)) {
        match line_end_2(b, usize(0)) { At(n) => { n }, Partial => { return Step_2::Partial; }, Wrong => { return Step_2::Wrong; }, }
    } else { usize(0) };
    let method_end = token_end_2(b, method, token_chars);
    let method_next = match expect_2(b, method_end, u8(32)) { At(n) => { n }, Partial => { return Step_2::Partial; }, Wrong => { return Step_2::Wrong; }, };
    store(m@method_set, true);
    store(m@method, method);
    store(m@method_len, size_2(method, method_end));
    let path = match skip_spaces_2(b, method_next) { At(n) => { n }, Partial => { return Step_2::Partial; }, Wrong => { return Step_2::Wrong; }, };
    let path_end = target_end_2(b, path);
    let path_next = match expect_2(b, path_end, u8(32)) { At(n) => { n }, Partial => { return Step_2::Partial; }, Wrong => { return Step_2::Wrong; }, };
    store(m@path_set, true);
    store(m@path, path);
    store(m@path_len, size_2(path, path_end));
    let version_at = match skip_spaces_2(b, path_next) { At(n) => { n }, Partial => { return Step_2::Partial; }, Wrong => { return Step_2::Wrong; }, };
    if (method == method_end || path == path_end) { return Step_2::Wrong; } else { unit };
    let end = match version_2(b, version_at, m) { At(n) => { n }, Partial => { return Step_2::Partial; }, Wrong => { return Step_2::Wrong; }, };
    match line_end_2(b, end) {
        At(n) => { header_lines_2(b, n, token_chars, m, headers, max_headers) },
        Partial => { Step_2::Partial },
        Wrong => { Step_2::Wrong },
    }
}
fn response_2(b: span<read,u8>, token_chars: ref<read,Array<u8,256>>, m: ref<write,Message_2>, headers: ref<write,Headers>, max_headers: usize) -> Step_2 {
    let version_end = match version_2(b, usize(0), m) { At(n) => { n }, Partial => { return Step_2::Partial; }, Wrong => { return Step_2::Wrong; }, };
    let space = match expect_2(b, version_end, u8(32)) { At(n) => { n }, Partial => { return Step_2::Partial; }, Wrong => { return Step_2::Wrong; }, };
    let status_at = match skip_spaces_2(b, space) { At(n) => { n }, Partial => { return Step_2::Partial; }, Wrong => { return Step_2::Wrong; }, };
    let status_end = match status_code_2(b, status_at, m) { At(n) => { n }, Partial => { return Step_2::Partial; }, Wrong => { return Step_2::Wrong; }, };
    let text_stop = text_end_2(b, status_end);
    let next = match line_end_2(b, text_stop) { At(n) => { n }, Partial => { return Step_2::Partial; }, Wrong => { return Step_2::Wrong; }, };
    // The message has a space before it, or is empty.
    let msg = match skip_spaces_2(b, status_end) { At(n) => { n }, Partial => { return Step_2::Partial; }, Wrong => { return Step_2::Wrong; }, };
    store(m@msg_set, true);
    store(m@msg, msg);
    store(m@msg_len, size_2(msg, text_stop));
    if (msg == status_end && status_end != text_stop) { return Step_2::Wrong; } else { unit };
    header_lines_2(b, next, token_chars, m, headers, max_headers)
}

// ---- From C.
fn no_message_2() -> Message_2 {
    Message_2 { num_headers: usize(0), method_set: false, method: usize(0), method_len: usize(0), path_set: false, path: usize(0), path_len: usize(0),
        msg_set: false, msg: usize(0), msg_len: usize(0), minor: i32(-1), status: i32(0) }
}
fn flag_2(x: bool) -> usize { if (x) { usize(1) } else { usize(0) } }
// The result for C, and the places of phr_places in entry_p2.c.
fn give_2(s: Step_2, m: Message_2, places: ref<write,Array<usize,11>>, numbers: ref<write,Array<i32,2>>) -> i32 {
    let p = array_span(places);
    store(element(p, usize(1)), m@num_headers);
    store(element(p, usize(2)), flag_2(m@method_set));
    store(element(p, usize(3)), m@method);
    store(element(p, usize(4)), m@method_len);
    store(element(p, usize(5)), flag_2(m@path_set));
    store(element(p, usize(6)), m@path);
    store(element(p, usize(7)), m@path_len);
    store(element(p, usize(8)), flag_2(m@msg_set));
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
fn parse_2(kind: u8, b: span<read,u8>, token_chars: ref<read,Array<u8,256>>, m: ref<write,Message_2>, headers: ref<write,Headers>, max_headers: usize) -> Step_2 {
    if (kind == u8(0)) { return request_2(b, token_chars, m, headers, max_headers); } else { unit };
    if (kind == u8(1)) { return response_2(b, token_chars, m, headers, max_headers); } else { unit };
    header_lines_2(b, usize(0), token_chars, m, headers, max_headers)
}
export(c) fn phr_parse_pk_2(kind: u8, nonnull b: span<read,u8>, last_len: usize, nonnull token_chars: ref<read,Array<u8,256>>, nonnull headers: ref<write,Headers>, max_headers: usize, nonnull places: ref<write,Array<usize,11>>, nonnull numbers: ref<write,Array<i32,2>>) -> i32 {
    let m = no_message_2();
    let complete = if (last_len == usize(0)) { Step_2::At(usize(0)) } else { is_complete_2(b, last_len) };
    let s = match complete {
        At(n) => {
            loan_write(m) { |w| parse_2(kind, b, token_chars, w, headers, max_headers) }
        },
        Partial => { Step_2::Partial },
        Wrong => { Step_2::Wrong },
    };
    give_2(s, m, places, numbers)
}

// ---- The decoder of the chunked encoding. It makes b shorter in place: what was
// decoded is b[0 .. dst], and b[src ..] is still to be read. The states have the
// numbers of the original, because C keeps them between the calls.
sum State_2 { Size, Extension, Data, DataEnd, TrailerStart, TrailerRest }
fn state_of_2(n: u8) -> State_2 {
    if (n == u8(0)) { return State_2::Size; } else { unit };
    if (n == u8(1)) { return State_2::Extension; } else { unit };
    if (n == u8(2)) { return State_2::Data; } else { unit };
    if (n == u8(3)) { return State_2::DataEnd; } else { unit };
    if (n == u8(4)) { return State_2::TrailerStart; } else { unit };
    assert(n == u8(5));
    State_2::TrailerRest
}
// The value of a digit, or 16.
fn hex_digit_2(c: u8) -> usize {
    if (c >= u8(48) && c <= u8(57)) { return usize(c - u8(48)); } else { unit };
    if (c >= u8(65) && c <= u8(70)) { return usize(c - u8(55)); } else { unit };
    if (c >= u8(97) && c <= u8(102)) { usize(c - u8(87)) } else { usize(16) }
}
sum Digits_2 { End(usize), Partial, WrongAt(usize) }
fn chunk_size_2(b: span<read,u8>, from: usize, left: ref<write,usize>, digits: ref<write,u8>) -> Digits_2 {
    loop (at = from) {
        if (at >= len(b)) { return Digits_2::Partial; } else { unit };
        let d = hex_digit_2(read(element(b, at)));
        let n = read(digits);
        if (d >= usize(16)) { if (n == u8(0)) { return Digits_2::WrongAt(at); } else { return Digits_2::End(at); } } else { unit };
        // 16 digits fill a usize; before that, 16 times the value fits.
        let l = read(left);
        if (n >= u8(16) || l >= usize(1152921504606846976)) { return Digits_2::WrongAt(at); } else { unit };
        store(left, { l * usize(16) } + d);
        store(digits, n + u8(1));
        continue(at + usize(1));
    }
}
fn after_lf_2(b: span<read,u8>, from: usize) -> Step_2 {
    loop (at = from) {
        if (at >= len(b)) { return Step_2::Partial; } else { unit };
        if (read(element(b, at)) == u8(10)) { return Step_2::At(at + usize(1)); } else { continue(at + usize(1)); }
    }
}
fn skip_cr_2(b: span<read,u8>, from: usize) -> Step_2 {
    loop (at = from) {
        if (at >= len(b)) { return Step_2::Partial; } else { unit };
        if (read(element(b, at)) == u8(13)) { continue(at + usize(1)); } else { return Step_2::At(at); }
    }
}
// Moves b[src .. src + n] down to dst. dst is never after src, and src + n never after
// the end; if they were, less or nothing would move.
fn move_down_2(b: span<write,u8>, dst: usize, src: usize, n: usize) -> unit {
    if (dst >= src || src > len(b)) { return unit; } else { unit };
    let room = len(b) - src;
    let k = if (n < room) { n } else { room };
    copy_elements(subspan(b, dst, k), subspan(b, src, k))
}
// What the caller gets: size is how much was decoded, rest how much was not read.
fn stop_2(b: span<write,u8>, dst: usize, src: usize, size_2: ref<write,usize>, rest: ref<write,usize>) -> unit {
    let left_over = if (src < len(b)) { len(b) - src } else { usize(0) };
    move_down_2(b, dst, src, left_over);
    store(size_2, dst);
    store(rest, left_over)
}
// 0 at the end of the text, -1 if it is wrong, -2 to go on.
export(c) fn phr_decode_pk_2(nonnull b: span<write,u8>, nonnull left: ref<write,usize>, trailer: bool, nonnull digits: ref<write,u8>, nonnull state: ref<write,u8>, nonnull size_2: ref<write,usize>, nonnull rest: ref<write,usize>) -> i32 {
    loop (dst = usize(0), src = usize(0), now = state_of_2(read(state))) {
        if (src >= len(b)) { stop_2(b, dst, src, size_2, rest); return i32(-2); } else { unit };
        // What was decoded is never longer than what was read.
        if (dst > src) { return i32(-1); } else { unit };
        match now {
            Size => {
                let at = match chunk_size_2(b, src, left, digits) {
                    End(n) => { n },
                    Partial => { stop_2(b, dst, len(b), size_2, rest); return i32(-2); },
                    WrongAt(n) => { stop_2(b, dst, n, size_2, rest); return i32(-1); },
                };
                store(digits, u8(0));
                store(state, u8(1));
                continue(dst, at, State_2::Extension);
            },
            Extension => {
                let at = match after_lf_2(b, src) { At(n) => { n }, Partial => { stop_2(b, dst, len(b), size_2, rest); return i32(-2); }, Wrong => { return i32(-1); }, };
                if (read(left) != usize(0)) { store(state, u8(2)); continue(dst, at, State_2::Data); } else { unit };
                if (trailer) { store(state, u8(4)); continue(dst, at, State_2::TrailerStart); } else { unit };
                stop_2(b, dst, at, size_2, rest);
                return i32(0);
            },
            Data => {
                let avail = len(b) - src;
                let l = read(left);
                let n = if (avail < l) { avail } else { l };
                move_down_2(b, dst, src, n);
                store(left, l - n);
                if (avail >= l) { store(state, u8(3)); continue(dst + n, src + n, State_2::DataEnd); } else { continue(dst + n, src + n, State_2::Data); }
            },
            DataEnd => {
                let at = match skip_cr_2(b, src) { At(n) => { n }, Partial => { stop_2(b, dst, len(b), size_2, rest); return i32(-2); }, Wrong => { return i32(-1); }, };
                match expect_2(b, at, u8(10)) {
                    At(n) => { store(state, u8(0)); continue(dst, n, State_2::Size); },
                    Partial => { return i32(-2); },
                    Wrong => { stop_2(b, dst, at, size_2, rest); return i32(-1); },
                }
            },
            TrailerStart => {
                let at = match skip_cr_2(b, src) { At(n) => { n }, Partial => { stop_2(b, dst, len(b), size_2, rest); return i32(-2); }, Wrong => { return i32(-1); }, };
                match expect_2(b, at, u8(10)) {
                    At(n) => { stop_2(b, dst, n, size_2, rest); return i32(0); },
                    Partial => { return i32(-2); },
                    Wrong => { store(state, u8(5)); continue(dst, at + usize(1), State_2::TrailerRest); },
                }
            },
            TrailerRest => {
                let at = match after_lf_2(b, src) { At(n) => { n }, Partial => { stop_2(b, dst, len(b), size_2, rest); return i32(-2); }, Wrong => { return i32(-1); }, };
                store(state, u8(4));
                continue(dst, at, State_2::TrailerStart);
            },
        }
    }
}
export(c) fn phr_is_in_data_pk_2(state: u8) -> bool { state == u8(2) }
