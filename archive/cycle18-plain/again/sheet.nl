// A small spreadsheet. The input has one cell in each line:
//
//   B3 = SUM(A1:A9) * 2 - A2 / 4
//   C1 = "Total"
//
// Columns are A to H and rows are 1 to 30. A number has up to two digits behind the point
// and is held in hundredths. A formula has + - * / with the usual order, brackets, a sign,
// cells, and SUM, MIN, MAX and COUNT of a range. The output is a table with the values.
//
// A cell can use cells that come later. A cell that needs itself shows #CYCLE.

// ---- The size of the sheet
fn cells() -> usize { usize(240) }

// ---- What a cell is
sum Kind { Empty, Text, Formula }
fn kind_number(k: Kind) -> u8 { match k { Empty => { u8(0) }, Text => { u8(1) }, Formula => { u8(2) }, } }

// The state of a value: 0 not known yet, 1 a number, 2 division by zero, 3 too large,
// 4 a text where a number must be, 5 a cycle.
struct Value { state: u8, amount: i64 }
fn unknown() -> Value { Value { state: u8(0), amount: i64(0) } }
fn number(n: i64) -> Value { Value { state: u8(1), amount: n } }
fn problem(state: u8) -> Value { Value { state: state, amount: i64(0) } }

// start and size say where the text or the code of the formula is.
struct Cell { kind: u8, start: usize, size: usize, value: Value }

// The code of a formula, in the order of its evaluation.
//   what 0: the number a.  1: the cell a.  2 to 5: SUM, MIN, MAX, COUNT from the cell a to b.
//   6 to 9: + - * /.  10: the sign.
struct Code { what: u8, a: i64, b: usize }

struct Sheet { cells: HeapArray<Cell>, code: HeapArray<Code>, code_used: usize }

// ---- Characters
fn is_blank(c: u8) -> bool { c == u8(32) || c == u8(9) || c == u8(13) }
fn is_digit(c: u8) -> bool { c >= u8(48) && c <= u8(57) }
fn is_capital(c: u8) -> bool { c >= u8(65) && c <= u8(90) }
fn at_or_zero(s: span<read,u8>, i: usize) -> u8 { if (i < len(s)) { read(element(s, i)) } else { u8(0) } }
fn skip_blanks(s: span<read,u8>, from: usize) -> usize {
    loop (i = from) {
        if (i >= len(s)) { return i; } else { unit };
        if (is_blank(read(element(s, i)))) { continue(i + usize(1)); } else { return i; }
    }
}
fn line_end(s: span<read,u8>, from: usize) -> usize {
    loop (i = from) {
        if (i >= len(s)) { return i; } else { unit };
        if (read(element(s, i)) == u8(10)) { return i; } else { continue(i + usize(1)); }
    }
}

// ---- Words of a formula
sum Token {
    End, Number(i64), Place(usize), Function(u8), Operator(u8), Open, Close, Colon, Unknown
}

// The name of a cell, such as C12. at stands on the letter.
struct Name { cell: usize, next: usize }
fn cell_name(s: span<read,u8>, at: usize) -> Option<Name> {
    if (at >= len(s)) { return Option<Name>::None; } else { unit };
    let c = read(element(s, at));
    if (c < u8(65) || c > u8(72)) { return Option<Name>::None; } else { unit };
    let column = usize(c - u8(65));
    let first = at_or_zero(s, at + usize(1));
    if (first < u8(49) || first > u8(57)) { return Option<Name>::None; } else { unit };
    let digit = usize(first - u8(48));
    let second = if ({ len(s) - at } > usize(2)) { at_or_zero(s, at + usize(2)) } else { u8(0) };
    let two = second >= u8(48) && second <= u8(57);
    let row = if (second >= u8(48) && second <= u8(57)) { { digit * usize(10) } + usize(second - u8(48)) } else { digit };
    if (row > usize(30)) { return Option<Name>::None; } else { unit };
    let size = if (two) { usize(3) } else { usize(2) };
    if (size > { len(s) - at }) { return Option<Name>::None; } else { unit };
    let next = at + size;
    if (is_digit(at_or_zero(s, next))) { return Option<Name>::None; } else { unit };
    Option<Name>::Some(Name { cell: { { row - usize(1) } * usize(8) } + column, next: next })
}

// 12, 12.5 or 12.50, in hundredths. More than twelve digits are too many.
struct Amount { value: i64, next: usize }
fn amount(s: span<read,u8>, from: usize) -> Option<Amount> {
    let whole = loop (i = from, n = i64(0)) {
        let c = at_or_zero(s, i);
        if (i >= len(s) || c < u8(48) || c > u8(57)) { break Amount { value: n, next: i }; } else { unit };
        if (n < i64(0) || n > i64(99999999999)) { return Option<Amount>::None; } else { unit };
        continue(i + usize(1), { n * i64(10) } + i64(c - u8(48)));
    };
    let n = whole@value;
    let i = whole@next;
    if (i == from || n < i64(0) || n > i64(999999999999)) { return Option<Amount>::None; } else { unit };
    if (at_or_zero(s, i) != u8(46) || i >= len(s)) {
        return Option<Amount>::Some(Amount { value: n * i64(100), next: i });
    } else { unit };
    let tenths = at_or_zero(s, i + usize(1));
    if (tenths < u8(48) || tenths > u8(57)) { return Option<Amount>::None; } else { unit };
    if ({ len(s) - i } < usize(2)) { return Option<Amount>::None; } else { unit };
    let after = i + usize(2);
    let hundredths = at_or_zero(s, after);
    let so_far = { n * i64(100) } + { i64(tenths - u8(48)) * i64(10) };
    if (after >= len(s) || hundredths < u8(48) || hundredths > u8(57)) {
        return Option<Amount>::Some(Amount { value: so_far, next: after });
    } else { unit };
    let last = after + usize(1);
    if (is_digit(at_or_zero(s, last))) { return Option<Amount>::None; } else { unit };
    Option<Amount>::Some(Amount { value: so_far + i64(hundredths - u8(48)), next: last })
}

fn starts_with(s: span<read,u8>, at: usize, a: u8, b: u8, c: u8) -> bool {
    if (at >= len(s)) { return false; } else { unit };
    if ({ len(s) - at } < usize(3)) { return false; } else { unit };
    let t = subspan(s, at, usize(3));
    read(element(t, usize(0))) == a && read(element(t, usize(1))) == b && read(element(t, usize(2))) == c
}

// Reads the token at a place that is no blank, and puts the place behind it into next.
fn token(s: span<read,u8>, at: usize, next: ref<write,usize>) -> Token {
    if (at >= len(s)) { store(next, at); return Token::End; } else { unit };
    let c = read(element(s, at));
    store(next, at + usize(1));
    if (c == u8(40)) { return Token::Open; } else { unit };
    if (c == u8(41)) { return Token::Close; } else { unit };
    if (c == u8(58)) { return Token::Colon; } else { unit };
    if (c == u8(43) || c == u8(45) || c == u8(42) || c == u8(47)) { return Token::Operator(c); } else { unit };
    if (is_digit(c)) {
        return match amount(s, at) {
            None => { Token::Unknown },
            Some(a) => { store(next, a@next); Token::Number(a@value) },
        };
    } else { unit };
    match cell_name(s, at) {
        Some(n) => { store(next, n@next); return Token::Place(n@cell); },
        None => { unit },
    };
    let function = if (starts_with(s, at, u8(83), u8(85), u8(77))) { u8(2) } else {
        if (starts_with(s, at, u8(77), u8(73), u8(78))) { u8(3) } else {
            if (starts_with(s, at, u8(77), u8(65), u8(88))) { u8(4) } else {
                if (starts_with(s, at, u8(67), u8(79), u8(85))) { u8(5) } else { u8(0) }
            }
        }
    };
    if (function == u8(0) || { len(s) - at } < usize(5)) { return Token::Unknown; } else { unit };
    if (function != u8(5)) { store(next, at + usize(3)); return Token::Function(function); } else { unit };
    if (at_or_zero(s, at + usize(3)) == u8(78) && at_or_zero(s, at + usize(4)) == u8(84)) {
        store(next, at + usize(5));
        Token::Function(u8(5))
    } else { Token::Unknown }
}

// ---- From the text of a formula to its code (the way of the two stacks)
struct Pending { marks: HeapArray<u8>, count: usize }

fn emit(sheet: ref<write,Sheet>, c: Code) -> bool {
    let code = array_span(sheet@code);
    let used = read(sheet@code_used);
    if (used < len(code)) {
        store(element(code, used), c);
        store(sheet@code_used, used + usize(1));
        true
    } else { false }
}
fn hold(p: ref<write,Pending>, mark: u8) -> bool {
    let marks = array_span(p@marks);
    let count = read(p@count);
    if (count < len(marks)) {
        store(element(marks, count), mark);
        store(p@count, count + usize(1));
        true
    } else { false }
}
fn newest(p: ref<read,Pending>) -> u8 {
    let marks = array_span(p@marks);
    let count = read(p@count);
    if (count == usize(0) || count > len(marks)) { u8(0) } else { read(element(marks, count - usize(1))) }
}
fn forget(p: ref<write,Pending>) -> unit {
    let count = read(p@count);
    if (count > usize(0)) { store(p@count, count - usize(1)); } else { unit }
}
// The marks are the characters of the operators; 110 is the sign and 40 the bracket.
fn strength(mark: u8) -> u8 {
    if (mark == u8(110)) { return u8(3); } else { unit };
    if (mark == u8(42) || mark == u8(47)) { return u8(2); } else { unit };
    if (mark == u8(43) || mark == u8(45)) { u8(1) } else { u8(0) }
}
fn code_of(mark: u8) -> u8 {
    if (mark == u8(43)) { return u8(6); } else { unit };
    if (mark == u8(45)) { return u8(7); } else { unit };
    if (mark == u8(42)) { return u8(8); } else { unit };
    if (mark == u8(47)) { u8(9) } else { u8(10) }
}
// Writes the operators that bind at least as strongly, up to an open bracket.
fn settle(sheet: ref<write,Sheet>, p: ref<write,Pending>, least: u8) -> bool {
    loop () {
        let mark = newest(p);
        if (strength(mark) < least || strength(mark) == u8(0)) { return true; } else { unit };
        if (emit(sheet, Code { what: code_of(mark), a: i64(0), b: usize(0) })) { unit } else { return false; };
        forget(p);
        continue();
    }
}

// The range behind a function: ( A1 : B2 ). The first cell is not behind the second.
fn cell_at(s: span<read,u8>, next: ref<write,usize>) -> Option<usize> {
    match token(s, skip_blanks(s, read(next)), next) {
        Place(cell) => { Option<usize>::Some(cell) },
        End => { Option<usize>::None },
        Number(_) => { Option<usize>::None },
        Function(_) => { Option<usize>::None },
        Operator(_) => { Option<usize>::None },
        Open => { Option<usize>::None },
        Close => { Option<usize>::None },
        Colon => { Option<usize>::None },
        Unknown => { Option<usize>::None },
    }
}
fn mark_at(s: span<read,u8>, wanted: u8, next: ref<write,usize>) -> bool {
    let at = skip_blanks(s, read(next));
    if (at >= len(s)) { return false; } else { unit };
    if (read(element(s, at)) == wanted) {
        store(next, at + usize(1));
        true
    } else { false }
}
fn range(s: span<read,u8>, function: u8, sheet: ref<write,Sheet>, next: ref<write,usize>) -> bool {
    if (mark_at(s, u8(40), next)) { unit } else { return false; };
    let first = match cell_at(s, next) { None => { return false; }, Some(cell) => { cell }, };
    if (mark_at(s, u8(58), next)) { unit } else { return false; };
    let last = match cell_at(s, next) { None => { return false; }, Some(cell) => { cell }, };
    if (mark_at(s, u8(41), next)) { unit } else { return false; };
    if (first >= cells() || last >= cells() || first > usize(239)) { return false; } else { unit };
    let left = first % usize(8);
    let right = last % usize(8);
    if (left > right || first > last) { return false; } else { unit };
    emit(sheet, Code { what: function, a: i64(first), b: last })
}

// Makes the code of the formula in s. False if the formula is wrong or there is no room.
fn compile(s: span<read,u8>, sheet: ref<write,Sheet>, p: ref<write,Pending>) -> bool {
    store(p@count, usize(0));
    let next = usize(0);
    loan_write(next) { |n|
        // Before a value we want a number, a cell and so on; behind one, an operator.
        loop (behind = false, depth = usize(0)) {
            let t = token(s, skip_blanks(s, read(n)), n);
            if (behind) {
                match t {
                    End => { break depth == usize(0) && settle(sheet, p, u8(0)); },
                    Operator(mark) => {
                        if (settle(sheet, p, strength(mark)) && hold(p, mark)) { continue(false, depth); } else { break false; }
                    },
                    Close => {
                        if (depth == usize(0)) { break false; } else { unit };
                        if (settle(sheet, p, u8(0))) { unit } else { break false; };
                        forget(p);
                        continue(true, depth - usize(1));
                    },
                    Number(_) => { break false; }, Place(_) => { break false; }, Function(_) => { break false; },
                    Open => { break false; }, Colon => { break false; }, Unknown => { break false; },
                }
            } else {
                match t {
                    Number(value) => {
                        if (emit(sheet, Code { what: u8(0), a: value, b: usize(0) })) { continue(true, depth); } else { break false; }
                    },
                    Place(cell) => {
                        if (cell > usize(239)) { break false; } else { unit };
                        if (emit(sheet, Code { what: u8(1), a: i64(cell), b: usize(0) })) { continue(true, depth); } else { break false; }
                    },
                    Function(f) => { if (range(s, f, sheet, n)) { continue(true, depth); } else { break false; } },
                    Operator(mark) => {
                        if (mark == u8(45) && hold(p, u8(110))) { continue(false, depth); } else { break false; }
                    },
                    Open => {
                        if (depth < usize(1000) && hold(p, u8(40))) { continue(false, depth + usize(1)); } else { break false; }
                    },
                    End => { break false; }, Close => { break false; }, Colon => { break false; }, Unknown => { break false; },
                }
            }
        }
    }
}

// ---- Reading all lines
struct Mistake { line: usize, code: i32 }

// One line, which is not empty. 0 if it is right.
fn read_line(text: span<read,u8>, from: usize, end: usize, sheet: ref<write,Sheet>, p: ref<write,Pending>) -> i32 {
    if (from > end || end > len(text)) { return i32(1); } else { unit };
    let s = subspan(text, usize(0), end);
    let name = match cell_name(s, from) { None => { return i32(1); }, Some(n) => { n }, };
    let sign = skip_blanks(s, name@next);
    if (at_or_zero(s, sign) != u8(61) || sign >= len(s)) { return i32(1); } else { unit };
    let start = skip_blanks(s, sign + usize(1));
    let table = array_span(sheet@cells);
    let cell = name@cell;
    if (cell >= len(table)) { return i32(1); } else { unit };
    let old = read(element(table, cell));
    if (old@kind != kind_number(Kind::Empty)) { return i32(2); } else { unit };
    if (at_or_zero(s, start) == u8(34) && start < len(s)) {
        // A text goes up to the next quote, and nothing comes behind it.
        let first = start + usize(1);
        let stop = loop (i = first) {
            if (i >= len(s)) { return i32(3); } else { unit };
            if (read(element(s, i)) == u8(34)) { break i; } else { continue(i + usize(1)); }
        };
        if (stop >= len(s) || first > stop) { return i32(3); } else { unit };
        if (skip_blanks(s, stop + usize(1)) < len(s)) { return i32(3); } else { unit };
        store(element(table, cell), Cell { kind: kind_number(Kind::Text), start: first, size: stop - first, value: problem(u8(4)) });
        return i32(0);
    } else { unit };
    if (start > len(s)) { return i32(3); } else { unit };
    let code_start = read(sheet@code_used);
    if (compile(subspan(s, start, len(s) - start), sheet, p)) { unit } else { return i32(3); };
    let code_end = read(sheet@code_used);
    if (code_end < code_start) { return i32(3); } else { unit };
    store(element(table, cell), Cell { kind: kind_number(Kind::Formula), start: code_start, size: code_end - code_start, value: unknown() });
    i32(0)
}

fn read_all(text: span<read,u8>, sheet: ref<write,Sheet>, p: ref<write,Pending>) -> Mistake {
    loop (at = usize(0), line = usize(1)) {
        if (at >= len(text)) { return Mistake { line: usize(0), code: i32(0) }; } else { unit };
        let end = line_end(text, at);
        let first = skip_blanks(text, at);
        if (first < end) {
            let code = read_line(text, first, end, sheet, p);
            if (code != i32(0)) { return Mistake { line: line, code: code }; } else { unit };
        } else { unit };
        if (end >= len(text)) { return Mistake { line: usize(0), code: i32(0) }; } else { unit };
        assert(line < usize(18446744073709551615));
        continue(end + usize(1), line + usize(1));
    }
}

// ---- Arithmetic. A number is never larger than this, so that a sum of two always fits.
fn largest() -> i64 { i64(1000000000000000) }
fn checked(n: i64) -> Value {
    if (n > largest() || n < i64(-1000000000000000)) { problem(u8(3)) } else { number(n) }
}
fn in_range(n: i64) -> bool { n >= i64(-1000000000000000) && n <= i64(1000000000000000) }
fn size_of(n: i64) -> i64 { if (n < i64(0) && n > i64(-9223372036854775808)) { i64(0) - n } else { n } }

fn add(a: i64, b: i64) -> Value {
    if (in_range(a) && in_range(b)) { unit } else { return problem(u8(3)); };
    assert(a >= i64(-1000000000000000) && a <= i64(1000000000000000) && b >= i64(-1000000000000000) && b <= i64(1000000000000000));
    checked(a + b)
}
// Hundredths times hundredths; the rest is cut off.
fn multiply(a: i64, b: i64) -> Value {
    let x = size_of(a);
    let y = size_of(b);
    let less = if (x < y) { x } else { y };
    let more = if (x < y) { y } else { x };
    if (less < i64(0) || more < i64(0) || less > i64(3037000499) || more > largest() || more > i64(1000000000000000)) { return problem(u8(3)); } else { unit };
    let part = i64(16777216);
    let high = less * { more / part };
    if (high > i64(549755813887)) { return problem(u8(3)); } else { unit };
    let first = high * part;
    let second = less * { more % part };
    if (second > { i64(9223372036854775807) - first }) { return problem(u8(3)); } else { unit };
    let product = { first + second } / i64(100);
    let is_less = if (a < i64(0)) { b > i64(0) } else { b < i64(0) };
    checked(if (is_less) { i64(0) - product } else { product })
}
fn divide(a: i64, b: i64) -> Value {
    if (b == i64(0)) { return problem(u8(2)); } else { unit };
    if (in_range(a)) { unit } else { return problem(u8(3)); };
    assert(a >= i64(-1000000000000000) && a <= i64(1000000000000000));
    checked({ a * i64(100) } / b)
}

// ---- Evaluation. A cell is tried again and again until all cells that it uses are known.
sum Try { Known(Value), NotYet }

fn value_at(cells: span<read,Cell>, i: usize) -> Try {
    if (i >= len(cells)) { return Try::Known(number(i64(0))); } else { unit };
    let c = read(element(cells, i));
    if (c@kind == kind_number(Kind::Empty)) { return Try::Known(number(i64(0))); } else { unit };
    if (c@kind == kind_number(Kind::Text)) { return Try::Known(problem(u8(4))); } else { unit };
    let v = c@value;
    if (v@state == u8(0)) { Try::NotYet } else { Try::Known(v) }
}

// Texts and empty cells do not count in a range. MIN and MAX of nothing are 0.
fn over_range(cells: span<read,Cell>, what: u8, first: usize, last: usize) -> Try {
    let left = first % usize(8);
    let right = last % usize(8);
    loop (i = first, count = i64(0), so_far = i64(0)) {
        if (i > last || i >= len(cells)) {
            if (what == u8(5)) {
                if (count < i64(0) || count > i64(240)) { return Try::Known(problem(u8(3))); } else { return Try::Known(number(count * i64(100))); }
            } else { return Try::Known(number(so_far)); }
        } else { unit };
        let column = i % usize(8);
        let c = read(element(cells, i));
        if (column < left || column > right || c@kind != kind_number(Kind::Formula)) { continue(i + usize(1), count, so_far); } else { unit };
        let v = c@value;
        if (v@state == u8(0)) { return Try::NotYet; } else { unit };
        if (v@state != u8(1)) { return Try::Known(v); } else { unit };
        let n = v@amount;
        let next = if (what == u8(2)) {
            let sum = add(so_far, n);
            if (sum@state != u8(1)) { return Try::Known(sum); } else { unit };
            sum@amount
        } else {
            if (count == i64(0)) { n } else {
                if (what == u8(3)) { if (n < so_far) { n } else { so_far } } else { if (n > so_far) { n } else { so_far } }
            }
        };
        assert(count < i64(240));
        continue(i + usize(1), count + i64(1), next);
    }
}

fn apply(what: u8, a: Value, b: Value) -> Value {
    if (a@state != u8(1)) { return a; } else { unit };
    if (b@state != u8(1)) { return b; } else { unit };
    let x = a@amount;
    let y = b@amount;
    if (what == u8(6)) { return add(x, y); } else { unit };
    if (what == u8(7)) {
        if (y == i64(-9223372036854775808)) { return problem(u8(3)); } else { return add(x, i64(0) - y); }
    } else { unit };
    if (what == u8(8)) { multiply(x, y) } else { divide(x, y) }
}

fn evaluate(cells: span<read,Cell>, code: span<read,Code>, stack: span<write,Value>) -> Try {
    loop (at = usize(0), depth = usize(0)) {
        if (at >= len(code)) {
            if (depth == usize(1) && len(stack) > usize(0)) {
                return Try::Known(read(element(stack, usize(0))));
            } else { return Try::Known(problem(u8(3))); }
        } else { unit };
        let c = read(element(code, at));
        if (c@what >= u8(6)) {
            // An operator takes its operands from the stack.
            if (depth == usize(0) || depth > len(stack)) { return Try::Known(problem(u8(3))); } else { unit };
            let top = depth - usize(1);
            let b = read(element(stack, top));
            if (c@what == u8(10)) {
                store(element(stack, top), apply(u8(7), number(i64(0)), b));
                continue(at + usize(1), depth);
            } else { unit };
            if (top == usize(0)) { return Try::Known(problem(u8(3))); } else { unit };
            let under = top - usize(1);
            store(element(stack, under), apply(c@what, read(element(stack, under)), b));
            continue(at + usize(1), top);
        } else { unit };
        let v = if (c@what == u8(0)) { number(c@a) } else {
            if (c@a < i64(0)) { return Try::Known(problem(u8(3))); } else { unit };
            let first = usize(c@a);
            let found = if (c@what == u8(1)) { value_at(cells, first) } else { over_range(cells, c@what, first, c@b) };
            match found { NotYet => { return Try::NotYet; }, Known(v) => { v }, }
        };
        // A deep formula needs a large stack.
        if (depth >= len(stack)) { return Try::Known(problem(u8(3))); } else { unit };
        store(element(stack, depth), v);
        continue(at + usize(1), depth + usize(1));
    }
}

// One round over all cells. The result is how many became known.
fn round(sheet: ref<write,Sheet>, stack: span<write,Value>) -> usize {
    let table = array_span(sheet@cells);
    let code = array_span(sheet@code);
    loop (i = usize(0), found = usize(0)) {
        if (i >= len(table)) { return found; } else { unit };
        let c = read(element(table, i));
        let v = c@value;
        if (c@kind != kind_number(Kind::Formula) || v@state != u8(0)) { continue(i + usize(1), found); } else { unit };
        if (c@start > len(code) || c@size > { len(code) - c@start }) { continue(i + usize(1), found); } else { unit };
        match evaluate(table, subspan(code, c@start, c@size), stack) {
            NotYet => { continue(i + usize(1), found); },
            Known(value) => {
                let e = element(table, i);
                store(e@value, value);
                assert(found <= i);
                continue(i + usize(1), found + usize(1));
            },
        }
    }
}
fn solve(sheet: ref<write,Sheet>, stack: span<write,Value>) -> unit {
    loop () {
        if (round(sheet, stack) == usize(0)) { break unit; } else { continue(); }
    };
    // What is still not known needs itself.
    let table = array_span(sheet@cells);
    loop (i = usize(0)) {
        if (i >= len(table)) { return unit; } else { unit };
        let e = element(table, i);
        let c = read(e);
        let v = c@value;
        if (c@kind == kind_number(Kind::Formula) && v@state == u8(0)) { store(e@value, problem(u8(5))); } else { unit };
        continue(i + usize(1));
    }
}

// ---- The table. A column is as wide as its widest value.
struct Out { used: usize, full: bool }
fn put(to: span<write,u8>, o: ref<write,Out>, c: u8) -> unit {
    let used = read(o@used);
    if (used < len(to)) {
        store(element(to, used), c);
        store(o@used, used + usize(1));
    } else { store(o@full, true); }
}
fn put_all(to: span<write,u8>, o: ref<write,Out>, s: span<read,u8>) -> unit {
    loop (i = usize(0)) {
        if (i < len(s)) {
            put(to, o, read(element(s, i)));
            continue(i + usize(1));
        } else { return unit; }
    }
}
fn put_times(to: span<write,u8>, o: ref<write,Out>, c: u8, times: usize) -> unit {
    loop (i = usize(0)) {
        if (i < times) {
            put(to, o, c);
            continue(i + usize(1));
        } else { return unit; }
    }
}

// Writes a number at the end of a field of 24 characters. The result is its first place.
fn write_number(field: ref<write,Array<u8,24>>, n: i64) -> usize {
    let f = array_span(field);
    let positive = size_of(n);
    let size = if (positive < i64(0)) { u64(0) } else { u64(positive) };
    let first = loop (at = usize(24), left = size, digits = usize(0)) {
        if (at < usize(3)) { break at; } else { unit };
        if (left == u64(0) && digits >= usize(3)) { break at; } else { unit };
        let next = at - usize(1);
        store(element(f, next), u8(48) + u8(left % u64(10)));
        if (digits == usize(1)) {
            store(element(f, next - usize(1)), u8(46));
            continue(next - usize(1), left / u64(10), usize(2));
        } else { continue(next, left / u64(10), if (digits < usize(3)) { digits + usize(1) } else { digits }); }
    };
    if (n < i64(0) && first > usize(0)) {
        let sign = first - usize(1);
        if (sign < usize(24)) { store(element(f, sign), u8(45)); } else { unit };
        sign
    } else { first }
}

fn message(state: u8) -> Array<u8,6> {
    // #DIV/0, #LARGE, #VALUE, #CYCLE
    if (state == u8(2)) { return Array<u8,6>{u8(35), u8(68), u8(73), u8(86), u8(47), u8(48)}; } else { unit };
    if (state == u8(3)) { return Array<u8,6>{u8(35), u8(76), u8(65), u8(82), u8(71), u8(69)}; } else { unit };
    if (state == u8(4)) { return Array<u8,6>{u8(35), u8(86), u8(65), u8(76), u8(85), u8(69)}; } else { unit };
    Array<u8,6>{u8(35), u8(67), u8(89), u8(67), u8(76), u8(69)}
}

// Writes a cell with blanks up to the width: numbers stand on the right, the rest on the
// left. With the width 0 nothing is added. The result is the size without the blanks.
fn show(text: span<read,u8>, c: Cell, width: usize, to: span<write,u8>, o: ref<write,Out>) -> usize {
    if (c@kind == kind_number(Kind::Empty)) {
        put_times(to, o, u8(32), width);
        return usize(0);
    } else { unit };
    if (c@kind == kind_number(Kind::Text)) {
        if (c@start > len(text) || c@size > { len(text) - c@start }) { return usize(0); } else { unit };
        put_all(to, o, subspan(text, c@start, c@size));
        if (c@size < width) { put_times(to, o, u8(32), width - c@size); } else { unit };
        return c@size;
    } else { unit };
    let v = c@value;
    if (v@state != u8(1)) {
        let m = message(v@state);
        loan_read(m) { |r| put_all(to, o, array_span(r)) };
        if (width > usize(6)) { put_times(to, o, u8(32), width - usize(6)); } else { unit };
        return usize(6);
    } else { unit };
    let field = Array<u8,24>{
        u8(48), u8(48), u8(48), u8(48), u8(48), u8(48), u8(48), u8(48), u8(48), u8(48), u8(48), u8(48),
        u8(48), u8(48), u8(48), u8(48), u8(48), u8(48), u8(48), u8(48), u8(48), u8(48), u8(48), u8(48)
    };
    let first = loan_write(field) { |w| write_number(w, v@amount) };
    if (first > usize(24)) { return usize(0); } else { unit };
    let size = usize(24) - first;
    if (size < width) { put_times(to, o, u8(32), width - size); } else { unit };
    loan_read(field) { |r| put_all(to, o, subspan(array_span(r), first, size)) };
    size
}

// The width of a column: the cells are shown with an output that has no room.
fn width_of(text: span<read,u8>, table: span<read,Cell>, column: usize) -> usize {
    let nothing = Out { used: usize(0), full: false };
    let empty = Array<u8,0>{};
    loan_write(empty) { |e|
        loan_write(nothing) { |o|
            loop (row = usize(0), widest = usize(0)) {
                if (row >= usize(30) || column >= usize(8)) { break widest; } else { unit };
                let i = { row * usize(8) } + column;
                if (i >= len(table)) { break widest; } else { unit };
                let size = show(text, read(element(table, i)), usize(0), array_span(e), o);
                continue(row + usize(1), if (size > widest) { size } else { widest });
            }
        }
    }
}

// The last row and the last column that hold something, counted from 1.
struct Corner { row: usize, column: usize }
fn corner(table: span<read,Cell>) -> Corner {
    loop (i = usize(0), best = Corner { row: usize(0), column: usize(0) }) {
        if (i >= len(table)) { return best; } else { unit };
        let c = read(element(table, i));
        if (c@kind == kind_number(Kind::Empty)) { continue(i + usize(1), best); } else { unit };
        let row = { i / usize(8) } + usize(1);
        let column = { i % usize(8) } + usize(1);
        continue(i + usize(1), Corner {
            row: if (row > best@row) { row } else { best@row },
            column: if (column > best@column) { column } else { best@column }
        });
    }
}

fn print(text: span<read,u8>, table: span<read,Cell>, widths: span<write,usize>, to: span<write,u8>, o: ref<write,Out>) -> unit {
    let end = corner(table);
    loop (c = usize(0)) {
        if (c >= end@column || c >= len(widths)) { break unit; } else { unit };
        store(element(widths, c), width_of(text, table, c));
        continue(c + usize(1));
    };
    loop (row = usize(0)) {
        if (row >= end@row || row >= usize(30)) { return unit; } else { unit };
        loop (c = usize(0)) {
            if (c >= end@column || c >= usize(8) || c >= len(widths)) { break unit; } else { unit };
            if (c > usize(0)) { put(to, o, u8(32)); put(to, o, u8(124)); put(to, o, u8(32)); } else { unit };
            let i = { row * usize(8) } + c;
            if (i < len(table)) { show(text, read(element(table, i)), read(element(widths, c)), to, o); } else { unit };
            continue(c + usize(1));
        };
        put(to, o, u8(10));
        continue(row + usize(1));
    }
}

// ---- All together
fn new_sheet() -> Option<Sheet> {
    match try_heap_array<Cell>(cells()) {
        None => { Option<Sheet>::None },
        Some(table) => {
            match try_heap_array<Code>(usize(2000)) {
                None => { release_heap(table); Option<Sheet>::None },
                Some(code) => { Option<Sheet>::Some(Sheet { cells: table, code: code, code_used: usize(0) }) },
            }
        },
    }
}
fn end_sheet(s: Sheet) -> unit {
    let Sheet { cells: table, code, code_used } = s;
    release_heap(code);
    release_heap(table)
}

fn work(text: span<read,u8>, sheet: ref<write,Sheet>, pending: ref<write,Pending>, stack: span<write,Value>, to: span<write,u8>, o: ref<write,Out>) -> Mistake {
    let mistake = read_all(text, sheet, pending);
    if (mistake@code != i32(0)) { return mistake; } else { unit };
    solve(sheet, stack);
    let widths = Array<usize,8>{usize(0), usize(0), usize(0), usize(0), usize(0), usize(0), usize(0), usize(0)};
    loan_write(widths) { |w| print(text, array_span(sheet@cells), array_span(w), to, o) };
    if (read(o@full)) { Mistake { line: usize(0), code: i32(4) } } else { mistake }
}

// 0, or: 1 no cell and "=", 2 the cell stands twice, 3 a wrong formula or text, 4 no room
// in the output, 5 no memory. line gets the line of a mistake.
export(c) fn sheet_table(nonnull text: span<read,u8>, nonnull to: span<write,u8>, nonnull used: ref<write,usize>, nonnull line: ref<write,usize>) -> i32 {
    store(used, usize(0));
    store(line, usize(0));
    let sheet = match new_sheet() { None => { return i32(5); }, Some(s) => { s }, };
    let marks = match try_heap_array<u8>(usize(64)) {
        None => { end_sheet(sheet); return i32(5); },
        Some(m) => { m },
    };
    let stack = match try_heap_array<Value>(usize(64)) {
        None => { end_sheet(sheet); release_heap(marks); return i32(5); },
        Some(s) => { s },
    };
    let pending = Pending { marks: marks, count: usize(0) };
    let out = Out { used: usize(0), full: false };
    let mistake = loan_write(sheet) { |s|
        loan_write(pending) { |p|
            loan_write(stack) { |k|
                loan_write(out) { |o| work(text, s, p, array_span(k), to, o) }
            }
        }
    };
    let Pending { marks: old_marks, count } = pending;
    release_heap(old_marks);
    release_heap(stack);
    end_sheet(sheet);
    store(used, out@used);
    store(line, mistake@line);
    mistake@code
}
