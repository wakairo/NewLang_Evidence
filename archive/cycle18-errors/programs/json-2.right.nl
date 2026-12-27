// Checks a JSON text and writes it again with line breaks and indents, or without any
// spaces. No recursion: a stack of open brackets says where we are.
sum Problem { UnexpectedEnd, UnexpectedCharacter, BadNumber, BadString, TooDeep, NoRoom, AfterEnd }
sum Next { At(usize), Fail(Failure) }
struct Failure { place: usize, code: i32 }

fn code_of(p: Problem) -> i32 {
    match p {
        UnexpectedEnd => { i32(1) },
        UnexpectedCharacter => { i32(2) },
        BadNumber => { i32(3) },
        BadString => { i32(4) },
        TooDeep => { i32(5) },
        NoRoom => { i32(6) },
        AfterEnd => { i32(7) },
    }
}
fn fail(place: usize, p: Problem) -> Next { Next::Fail(Failure { place: place, code: code_of(p) }) }

// ---- Characters
fn is_space(c: u8) -> bool { c == u8(32) || c == u8(9) || c == u8(10) || c == u8(13) }
fn is_digit(c: u8) -> bool { c >= u8(48) && c <= u8(57) }
fn is_hex(c: u8) -> bool {
    if (is_digit(c)) { return true; } else { unit };
    if (c >= u8(97) && c <= u8(102)) { return true; } else { unit };
    c >= u8(65) && c <= u8(70)
}
// The character at a place, or 0 after the end. A 0 in a text is never right.
fn peek(s: span<read,u8>, at: usize) -> u8 {
    if (at < len(s)) { read(element(s, at)) } else { u8(0) }
}
fn skip_spaces(s: span<read,u8>, from: usize) -> usize {
    loop (at = from) {
        if (at >= len(s)) { return at; } else { unit };
        if (is_space(read(element(s, at)))) { continue(at + usize(1)); } else { return at; }
    }
}

// ---- The output
struct Output { used: usize, full: bool }
fn put(to: span<write,u8>, o: ref<write,Output>, c: u8) -> unit {
    let used = read(o@used);
    if (used < len(to)) {
        store(element(to, used), c);
        store(o@used, used + usize(1));
    } else { store(o@full, true); }
}
fn put_part(to: span<write,u8>, o: ref<write,Output>, s: span<read,u8>, from: usize, end: usize) -> unit {
    loop (i = from) {
        if (i >= end || i >= len(s)) { return unit; } else { unit };
        put(to, o, read(element(s, i)));
        continue(i + usize(1));
    }
}
fn put_blanks(to: span<write,u8>, o: ref<write,Output>, count: usize) -> unit {
    loop (w = usize(0)) {
        if (w >= count) { return unit; } else { unit };
        put(to, o, u8(32));
        continue(w + usize(1));
    }
}
// width 0 stands for no line breaks at all.
fn new_line(to: span<write,u8>, o: ref<write,Output>, depth: usize, width: usize) -> unit {
    if (width == usize(0)) { return unit; } else { unit };
    put(to, o, u8(10));
    loop (d = usize(0)) {
        if (d >= depth) { return unit; } else { unit };
        put_blanks(to, o, width);
        continue(d + usize(1));
    }
}

// ---- Values without parts
fn digits_end(s: span<read,u8>, from: usize) -> usize {
    loop (at = from) {
        if (at >= len(s)) { return at; } else { unit };
        if (is_digit(read(element(s, at)))) { continue(at + usize(1)); } else { return at; }
    }
}
fn number_end(s: span<read,u8>, from: usize) -> Next {
    if (from >= len(s)) { return fail(from, Problem::UnexpectedEnd); } else { unit };
    let first = if (peek(s, from) == u8(45)) { from + usize(1) } else { from };
    let whole = digits_end(s, first);
    if (whole <= first) { return fail(first, Problem::BadNumber); } else { unit };
    // 0 stands alone: 01 is not a number.
    if (peek(s, first) == u8(48) && { whole - first } > usize(1)) { return fail(first, Problem::BadNumber); } else { unit };
    let after_fraction = if (peek(s, whole) == u8(46)) {
        if (whole >= len(s)) { return fail(whole, Problem::UnexpectedEnd); } else { unit };
        let digits = whole + usize(1);
        let end = digits_end(s, digits);
        if (end == digits) { return fail(end, Problem::BadNumber); } else { unit };
        end
    } else { whole };
    let e = peek(s, after_fraction);
    if (e != u8(101) && e != u8(69)) { return Next::At(after_fraction); } else { unit };
    if (after_fraction >= len(s)) { return fail(after_fraction, Problem::UnexpectedEnd); } else { unit };
    let after_e = after_fraction + usize(1);
    let sign = peek(s, after_e);
    let start = if (sign == u8(43) || sign == u8(45)) {
        if (after_e >= len(s)) { return fail(after_e, Problem::UnexpectedEnd); } else { unit };
        after_e + usize(1)
    } else { after_e };
    let end = digits_end(s, start);
    if (end == start) { fail(end, Problem::BadNumber) } else { Next::At(end) }
}

fn four_hex(s: span<read,u8>, from: usize) -> Next {
    loop (k = usize(0), at = from) {
        if (k == usize(4)) { return Next::At(at); } else { unit };
        if (at >= len(s)) { return fail(at, Problem::UnexpectedEnd); } else { unit };
        if (is_hex(read(element(s, at)))) { continue(k + usize(1), at + usize(1)); } else { return fail(at, Problem::BadString); }
    }
}

// from is the place of the first quote; the result is behind the last one.
fn string_end(s: span<read,u8>, from: usize) -> Next {
    if (from >= len(s)) { return fail(from, Problem::UnexpectedEnd); } else { unit };
    loop (at = from + usize(1)) {
        if (at >= len(s)) { return fail(at, Problem::UnexpectedEnd); } else { unit };
        let c = read(element(s, at));
        if (c == u8(34)) { return Next::At(at + usize(1)); } else { unit };
        if (c < u8(32)) { return fail(at, Problem::BadString); } else { unit };
        if (c != u8(92)) { continue(at + usize(1)); } else { unit };
        // An escape.
        let next = at + usize(1);
        if (next >= len(s)) { return fail(next, Problem::UnexpectedEnd); } else { unit };
        let e = read(element(s, next));
        if (e == u8(34) || e == u8(92) || e == u8(47) || e == u8(98) || e == u8(102) || e == u8(110) || e == u8(114) || e == u8(116)) {
            continue(next + usize(1));
        } else { unit };
        if (e != u8(117)) { return fail(next, Problem::BadString); } else { unit };
        let hex = next + usize(1);
        match four_hex(s, hex) { Fail(f) => { return Next::Fail(f); }, At(after) => { continue(after); }, }
    }
}

// true, false or null.
fn word_end(s: span<read,u8>, from: usize, word: span<read,u8>) -> Next {
    loop (k = usize(0), at = from) {
        if (k >= len(word)) { return Next::At(at); } else { unit };
        if (at >= len(s)) { return fail(at, Problem::UnexpectedEnd); } else { unit };
        if (read(element(s, at)) == read(element(word, k))) {
            continue(k + usize(1), at + usize(1));
        } else { return fail(at, Problem::UnexpectedCharacter); }
    }
}
fn literal_end(s: span<read,u8>, from: usize) -> Next {
    let c = peek(s, from);
    let yes = Array<u8,4>{u8(116), u8(114), u8(117), u8(101)};
    let no = Array<u8,5>{u8(102), u8(97), u8(108), u8(115), u8(101)};
    let nothing = Array<u8,4>{u8(110), u8(117), u8(108), u8(108)};
    if (c == u8(116)) { return loan_read(yes) { |r| word_end(s, from, array_span(r)) }; } else { unit };
    if (c == u8(102)) { return loan_read(no) { |r| word_end(s, from, array_span(r)) }; } else { unit };
    if (c == u8(110)) { return loan_read(nothing) { |r| word_end(s, from, array_span(r)) }; } else { unit };
    if (from >= len(s)) { fail(from, Problem::UnexpectedEnd) } else { fail(from, Problem::UnexpectedCharacter) }
}
fn scalar_end(s: span<read,u8>, from: usize) -> Next {
    let c = peek(s, from);
    if (c == u8(34)) { return string_end(s, from); } else { unit };
    if (c == u8(45) || is_digit(c)) { return number_end(s, from); } else { unit };
    literal_end(s, from)
}

// ---- The whole text. The stack holds one entry for each open bracket.
sum Open { List, Object }
fn push(stack: span<write,u8>, depth: usize, what: Open) -> bool {
    if (depth < len(stack)) {
        store(element(stack, depth), match what { List => { u8(93) }, Object => { u8(125) }, });
        true
    } else { false }
}
fn closing(stack: span<read,u8>, depth: usize) -> u8 {
    if (depth == usize(0) || depth > len(stack)) { u8(0) } else { read(element(stack, depth - usize(1))) }
}

// The name and the colon of a member of an object.
fn member(s: span<read,u8>, from: usize, to: span<write,u8>, o: ref<write,Output>, width: usize) -> Next {
    let start = skip_spaces(s, from);
    if (start >= len(s)) { return fail(start, Problem::UnexpectedEnd); } else { unit };
    if (peek(s, start) != u8(34)) { return fail(start, Problem::UnexpectedCharacter); } else { unit };
    let end = match string_end(s, start) { Fail(f) => { return Next::Fail(f); }, At(end) => { end }, };
    put_part(to, o, s, start, end);
    let colon = skip_spaces(s, end);
    if (colon >= len(s)) { return fail(colon, Problem::UnexpectedEnd); } else { unit };
    if (read(element(s, colon)) != u8(58)) { return fail(colon, Problem::UnexpectedCharacter); } else { unit };
    put(to, o, u8(58));
    if (width > usize(0)) { put(to, o, u8(32)); } else { unit };
    Next::At(colon + usize(1))
}

// What comes after a value: commas and closing brackets, up to the next value.
sum Turn { Value(Position), Done(usize), Stop(Failure) }
struct Position { at: usize, depth: usize }
fn after_value(s: span<read,u8>, from: usize, to: span<write,u8>, o: ref<write,Output>, stack: span<read,u8>, start_depth: usize, width: usize) -> Turn {
    loop (place = from, depth = start_depth) {
        if (depth == usize(0)) { return Turn::Done(place); } else { unit };
        let at = skip_spaces(s, place);
        if (at >= len(s)) { return Turn::Stop(Failure { place: at, code: code_of(Problem::UnexpectedEnd) }); } else { unit };
        let c = read(element(s, at));
        let close = closing(stack, depth);
        if (c == u8(44)) {
            put(to, o, u8(44));
            new_line(to, o, depth, width);
            if (close == u8(93)) { return Turn::Value(Position { at: at + usize(1), depth: depth }); } else { unit };
            match member(s, at + usize(1), to, o, width) {
                Fail(f) => { return Turn::Stop(f); },
                At(next) => { return Turn::Value(Position { at: next, depth: depth }); },
            }
        } else { unit };
        if (c != close) { return Turn::Stop(Failure { place: at, code: code_of(Problem::UnexpectedCharacter) }); } else { unit };
        new_line(to, o, depth - usize(1), width);
        put(to, o, c);
        continue(at + usize(1), depth - usize(1));
    }
}

fn run(s: span<read,u8>, to: span<write,u8>, o: ref<write,Output>, stack: span<write,u8>, width: usize) -> Next {
    loop (from = usize(0), depth = usize(0)) {
        let at = skip_spaces(s, from);
        let c = peek(s, at);
        if (at >= len(s)) { return fail(at, Problem::UnexpectedEnd); } else { unit };
        let turn = if (c == u8(91) || c == u8(123)) {
            put(to, o, c);
            let what = if (c == u8(91)) { Open::List } else { Open::Object };
            if (push(stack, depth, what)) { unit } else { return fail(at, Problem::TooDeep); };
            let deeper = if (depth < len(stack)) { depth + usize(1) } else { depth };
            let inside = skip_spaces(s, at + usize(1));
            if (peek(s, inside) == closing(stack, deeper) && inside < len(s)) {
                // Nothing is between the brackets, and nothing is written between them.
                put(to, o, closing(stack, deeper));
                after_value(s, inside + usize(1), to, o, stack, depth, width)
            } else {
                new_line(to, o, deeper, width);
                if (c == u8(91)) { Turn::Value(Position { at: inside, depth: deeper }) } else {
                    match member(s, inside, to, o, width) {
                        Fail(f) => { Turn::Stop(f) },
                        At(next) => { Turn::Value(Position { at: next, depth: deeper }) },
                    }
                }
            }
        } else {
            match scalar_end(s, at) {
                Fail(f) => { Turn::Stop(f) },
                At(end) => {
                    put_part(to, o, s, at, end);
                    after_value(s, end, to, o, stack, depth, width)
                },
            }
        };
        match turn {
            Value(p) => { continue(p@at, p@depth); },
            Stop(f) => { return Next::Fail(f); },
            Done(end) => {
                let rest = skip_spaces(s, end);
                if (rest < len(s)) { return fail(rest, Problem::AfterEnd); } else { return Next::At(rest); }
            },
        }
    }
}

// 0 if all went well and used holds the size of the output; else the number of the problem
// and used holds the place in the text.
export(c) fn json_format(nonnull text: span<read,u8>, nonnull to: span<write,u8>, width: usize, nonnull used: ref<write,usize>) -> i32 {
    let stack = Array<u8,16>{u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0)};
    let output = Output { used: usize(0), full: false };
    let end = loan_write(stack) { |k|
        loan_write(output) { |o| run(text, to, o, array_span(k), width) }
    };
    match end {
        Fail(f) => {
            store(used, f@place);
            f@code
        },
        At(_) => {
            store(used, output@used);
            if (output@full) { code_of(Problem::NoRoom) } else { i32(0) }
        },
    }
}
