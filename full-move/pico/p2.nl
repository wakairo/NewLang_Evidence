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
// b[start .. end], and the place to go on.
struct Text { start: usize, end: usize, next: usize }
sum Found { Is(Text), Partial, Wrong }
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
// The characters of a token, up to stop. next is after stop.
fn token_to(b: span<read,u8>, from: usize, stop: u8, token_chars: ref<read,Array<u8,256>>) -> Found {
    loop (at = from) {
        if (at >= len(b)) { return Found::Partial; } else { unit };
        let c = read(element(b, at));
        if (c == stop) { return Found::Is(Text { start: from, end: at, next: at + usize(1) }); } else { unit };
        if (read(element(array_span(token_chars), usize(c))) != u8(0)) { continue(at + usize(1)); } else { return Found::Wrong; }
    }
}
// Anything but control characters, up to a space. next is after the space.
fn target(b: span<read,u8>, from: usize) -> Found {
    loop (at = from) {
        if (at >= len(b)) { return Found::Partial; } else { unit };
        let c = read(element(b, at));
        if (c > u8(32) && c != u8(127)) { continue(at + usize(1)); } else { unit };
        if (c == u8(32)) { return Found::Is(Text { start: from, end: at, next: at + usize(1) }); } else { return Found::Wrong; }
    }
}
// Up to the end of the line. A tab may stand in it, but no other control character.
fn rest_of_line(b: span<read,u8>, from: usize) -> Found {
    loop (at = from) {
        if (at >= len(b)) { return Found::Partial; } else { unit };
        let c = read(element(b, at));
        if (c >= u8(32) && c != u8(127)) { continue(at + usize(1)); } else { unit };
        if (c == u8(9)) { continue(at + usize(1)); } else { unit };
        return match line_end(b, at) {
            At(next) => { Found::Is(Text { start: from, end: at, next: next }) },
            Partial => { Found::Partial },
            Wrong => { Found::Wrong },
        };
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
        let name = if (named) {
            match token_to(b, at, u8(58), token_chars) { Is(t) => { t }, Partial => { return Step::Partial; }, Wrong => { return Step::Wrong; }, }
        } else { Text { start: at, end: at, next: at } };
        if (named && name@start == name@end) { return Step::Wrong; } else { unit };
        let value_at = if (named) {
            match skip_blanks(b, name@next) { At(n) => { n }, Partial => { return Step::Partial; }, Wrong => { return Step::Wrong; }, }
        } else { at };
        let value = match rest_of_line(b, value_at) { Is(t) => { t }, Partial => { return Step::Partial; }, Wrong => { return Step::Wrong; }, };
        phr_put_header(headers, i, named, name@start, size(name@start, name@end), value@start, size(value@start, trim_end(b, value@start, value@end)));
        store(m@num_headers, i + usize(1));
        continue(value@next, i + usize(1));
    }
}
fn size(start: usize, end: usize) -> usize { if (start <= end) { end - start } else { usize(0) } }

// ---- The messages.
fn request(b: span<read,u8>, token_chars: ref<read,Array<u8,256>>, m: ref<write,Message>, headers: ref<write,Headers>, max_headers: usize) -> Step {
    if (len(b) == usize(0)) { return Step::Partial; } else { unit };
    // Some clients send an empty line after the body of a POST.
    let c = read(element(b, usize(0)));
    let method_at = if (c == u8(13) || c == u8(10)) {
        match line_end(b, usize(0)) { At(n) => { n }, Partial => { return Step::Partial; }, Wrong => { return Step::Wrong; }, }
    } else { usize(0) };
    let method = match token_to(b, method_at, u8(32), token_chars) { Is(t) => { t }, Partial => { return Step::Partial; }, Wrong => { return Step::Wrong; }, };
    store(m@method_set, true);
    store(m@method, method@start);
    store(m@method_len, size(method@start, method@end));
    let path_at = match skip_spaces(b, method@next) { At(n) => { n }, Partial => { return Step::Partial; }, Wrong => { return Step::Wrong; }, };
    let path = match target(b, path_at) { Is(t) => { t }, Partial => { return Step::Partial; }, Wrong => { return Step::Wrong; }, };
    store(m@path_set, true);
    store(m@path, path@start);
    store(m@path_len, size(path@start, path@end));
    let version_at = match skip_spaces(b, path@next) { At(n) => { n }, Partial => { return Step::Partial; }, Wrong => { return Step::Wrong; }, };
    if (method@start == method@end || path@start == path@end) { return Step::Wrong; } else { unit };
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
    let text = match rest_of_line(b, status_end) { Is(t) => { t }, Partial => { return Step::Partial; }, Wrong => { return Step::Wrong; }, };
    // The message has a space before it, or is empty.
    let start = match skip_spaces(b, text@start) { At(n) => { n }, Partial => { return Step::Partial; }, Wrong => { return Step::Wrong; }, };
    store(m@msg_set, true);
    store(m@msg, start);
    store(m@msg_len, size(start, text@end));
    if (start == text@start && text@start != text@end) { return Step::Wrong; } else { unit };
    header_lines(b, text@next, token_chars, m, headers, max_headers)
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
    loop (dst = usize(0), src = usize(0)) {
        if (src >= len(b)) { stop(b, dst, src, size, rest); return i32(-2); } else { unit };
        // What was decoded is never longer than what was read.
        if (dst > src) { return i32(-1); } else { unit };
        match state_of(read(state)) {
            Size => {
                let at = match chunk_size(b, src, left, digits) {
                    End(n) => { n },
                    Partial => { stop(b, dst, len(b), size, rest); return i32(-2); },
                    WrongAt(n) => { stop(b, dst, n, size, rest); return i32(-1); },
                };
                store(digits, u8(0));
                store(state, u8(1));
                continue(dst, at);
            },
            Extension => {
                let at = match after_lf(b, src) { At(n) => { n }, Partial => { stop(b, dst, len(b), size, rest); return i32(-2); }, Wrong => { return i32(-1); }, };
                if (read(left) != usize(0)) { store(state, u8(2)); continue(dst, at); } else { unit };
                if (trailer) { store(state, u8(4)); continue(dst, at); } else { unit };
                stop(b, dst, at, size, rest);
                return i32(0);
            },
            Data => {
                let avail = len(b) - src;
                let l = read(left);
                let n = if (avail < l) { avail } else { l };
                move_down(b, dst, src, n);
                store(left, l - n);
                if (avail >= l) { store(state, u8(3)) } else { unit };
                continue(dst + n, src + n);
            },
            DataEnd => {
                let at = match skip_cr(b, src) { At(n) => { n }, Partial => { stop(b, dst, len(b), size, rest); return i32(-2); }, Wrong => { return i32(-1); }, };
                match expect(b, at, u8(10)) {
                    At(n) => { store(state, u8(0)); continue(dst, n); },
                    Partial => { return i32(-2); },
                    Wrong => { stop(b, dst, at, size, rest); return i32(-1); },
                }
            },
            TrailerStart => {
                let at = match skip_cr(b, src) { At(n) => { n }, Partial => { stop(b, dst, len(b), size, rest); return i32(-2); }, Wrong => { return i32(-1); }, };
                match expect(b, at, u8(10)) {
                    At(n) => { stop(b, dst, n, size, rest); return i32(0); },
                    Partial => { return i32(-2); },
                    Wrong => { store(state, u8(5)); continue(dst, at + usize(1)); },
                }
            },
            TrailerRest => {
                let at = match after_lf(b, src) { At(n) => { n }, Partial => { stop(b, dst, len(b), size, rest); return i32(-2); }, Wrong => { return i32(-1); }, };
                store(state, u8(4));
                continue(dst, at);
            },
        }
    }
}
export(c) fn phr_is_in_data_pk(state: u8) -> bool { state == u8(2) }
