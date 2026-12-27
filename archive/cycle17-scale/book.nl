// A small account book. The input is text, one command in a line; the output is text too.
//
//   open NAME              a new account
//   in NAME AMOUNT         money comes in
//   out NAME AMOUNT        money goes out; it is an error if there is not enough
//   move FROM TO AMOUNT    both at once, or neither
//   on YEAR-MONTH-DAY      the day of what follows; it never goes back
//   rate NAME PERMILLE     interest for a year, paid when the day changes
//   undo                   takes back the last change of money
//   show NAME, list, table, top N, stats, bars, find "TEXT", note "TEXT", code "TEXT", sum
//   plan AMOUNT, PERMILLE, MONTHS    how a loan is paid back
//
// An AMOUNT is an expression with + - * / and brackets over numbers such as 12.50, and
// a name in it stands for the money of that account. Money is kept in hundredths.
// The first error stops the run; the caller gets its number and its line.

// ---- Characters
fn is_blank(c: u8) -> bool { c == u8(32) || c == u8(9) || c == u8(13) }
fn is_digit(c: u8) -> bool { c >= u8(48) && c <= u8(57) }
fn is_letter(c: u8) -> bool {
    { c >= u8(97) && c <= u8(122) } || { c >= u8(65) && c <= u8(90) } || c == u8(95)
}
fn lower(c: u8) -> u8 {
    if (c >= u8(65) && c <= u8(90)) { c + u8(32) } else { c }
}
fn digit_of(c: u8) -> u64 {
    if (c >= u8(48) && c <= u8(57)) { u64(c - u8(48)) } else { u64(0) }
}

// ---- Numbers that must fit. None says that they do not.
fn plus(a: u64, b: u64) -> Option<u64> {
    if (a <= { u64(18446744073709551615) - b }) { Option<u64>::Some(a + b) } else { Option<u64>::None }
}
fn minus(a: u64, b: u64) -> Option<u64> {
    if (b <= a) { Option<u64>::Some(a - b) } else { Option<u64>::None }
}
// Both below 2^32, so that the product fits.
fn times_small(a: u64, b: u64) -> u64 {
    if (a <= u64(4294967295) && b <= u64(4294967295)) { a * b } else { u64(0) }
}
fn times(a: u64, b: u64) -> Option<u64> {
    let half = u64(4294967296);
    let ah = a / half;
    let al = a % half;
    let bh = b / half;
    let bl = b % half;
    if (ah != u64(0) && bh != u64(0)) { return Option<u64>::None; } else { unit };
    let cross = if (ah != u64(0)) { times_small(ah, bl) } else { times_small(al, bh) };
    if (cross > u64(4294967295)) { return Option<u64>::None; } else { unit };
    plus(cross * half, times_small(al, bl))
}
fn least(a: usize, b: usize) -> usize { if (a < b) { a } else { b } }
fn next(i: usize) -> usize { if (i < usize(18446744073709551615)) { i + usize(1) } else { i } }

// ---- The output. What does not fit is counted and not written, so the caller can ask
// again with more room.
struct Out { used: usize, lost: usize, column: usize }
fn put(to: span<write,u8>, o: ref<write,Out>, c: u8) -> unit {
    let n = read(o@used);
    if (n < len(to)) {
        store(element(to, n), c);
        store(o@used, n + usize(1));
        store(o@column, if (c == u8(10)) { usize(0) } else { next(read(o@column)) })
    } else {
        store(o@lost, next(read(o@lost)))
    }
}
fn put_part(to: span<write,u8>, o: ref<write,Out>, s: span<read,u8>, from: usize, end: usize) -> unit {
    loop (i = from) {
        if (i >= end || i >= len(s)) { return unit; } else { unit };
        put(to, o, read(element(s, i)));
        continue(i + usize(1));
    }
}
fn put_line(to: span<write,u8>, o: ref<write,Out>) -> unit { put(to, o, u8(10)) }
fn put_blank(to: span<write,u8>, o: ref<write,Out>) -> unit { put(to, o, u8(32)) }
// Blanks up to a column. A text that is already longer gets one blank.
fn put_to_column(to: span<write,u8>, o: ref<write,Out>, column: usize) -> unit {
    if (read(o@column) >= column) { return put_blank(to, o); } else { unit };
    let missing = read(o@column);
    loop (i = missing) {
        if (i >= column) { return unit; } else { unit };
        put_blank(to, o);
        continue(i + usize(1));
    }
}
fn put_number(to: span<write,u8>, o: ref<write,Out>, x: u64) -> unit {
    let digits = Array<u8,20>{u8(48), u8(48), u8(48), u8(48), u8(48), u8(48), u8(48), u8(48), u8(48), u8(48), u8(48), u8(48), u8(48), u8(48), u8(48), u8(48), u8(48), u8(48), u8(48), u8(48)};
    let first = loan_write(digits) { |w| fill_digits(array_span(w), x) };
    loan_read(digits) { |r| put_part(to, o, array_span(r), first, usize(20)) }
}
// Writes x to the end of d. The result is the place of its first digit.
fn fill_digits(d: span<write,u8>, x: u64) -> usize {
    loop (at = len(d), rest = x) {
        if (at == usize(0) || at > len(d)) { return usize(0); } else { unit };
        let one = u8(rest % u64(10));
        store(element(d, at - usize(1)), u8(48) + one);
        let left = rest / u64(10);
        if (left == u64(0)) { return at - usize(1); } else { unit };
        continue(at - usize(1), left);
    }
}
fn put_digit(to: span<write,u8>, o: ref<write,Out>, x: u64) -> unit {
    let one = u8(x % u64(10));
    put(to, o, u8(48) + one)
}
fn put_two(to: span<write,u8>, o: ref<write,Out>, x: u64) -> unit {
    put_digit(to, o, x / u64(10));
    put_digit(to, o, x)
}
fn put_money(to: span<write,u8>, o: ref<write,Out>, x: u64) -> unit {
    put_number(to, o, x / u64(100));
    put(to, o, u8(46));
    put_two(to, o, x % u64(100))
}
fn width_of(x: u64) -> usize {
    loop (n = usize(1), rest = x / u64(10)) {
        if (rest == u64(0) || n >= usize(20)) { return n; } else { unit };
        continue(n + usize(1), rest / u64(10));
    }
}
// Money, so that its last digit stands before the column.
fn put_money_right(to: span<write,u8>, o: ref<write,Out>, x: u64, column: usize) -> unit {
    let w = least(width_of(x / u64(100)), usize(20)) + usize(3);
    if (w < column) { put_to_column(to, o, column - w) } else { put_blank(to, o) };
    put_money(to, o, x)
}

// ---- Words. A lexeme is a part of the input; kind says what it is.
//   0 the end of the line, 1 a name, 2 a number, 3 a text in quotes, 4 one other character
struct Lexeme { kind: u8, start: usize, end: usize, value: u64 }
fn lexeme(kind: u8, start: usize, end: usize, value: u64) -> Lexeme {
    Lexeme { kind: kind, start: start, end: end, value: value }
}
fn skip_blanks(s: span<read,u8>, from: usize) -> usize {
    loop (i = from) {
        if (i >= len(s)) { return i; } else { unit };
        if (is_blank(read(element(s, i)))) { continue(i + usize(1)); } else { return i; }
    }
}
fn name_end(s: span<read,u8>, from: usize) -> usize {
    loop (i = from) {
        if (i >= len(s)) { return i; } else { unit };
        let c = read(element(s, i));
        if (is_letter(c) || is_digit(c)) { continue(i + usize(1)); } else { return i; }
    }
}
// The place of the closing quote, or the end of the line. A backslash hides one character.
fn text_end(s: span<read,u8>, from: usize) -> usize {
    loop (i = from, hidden = false) {
        if (i >= len(s)) { return i; } else { unit };
        let c = read(element(s, i));
        if (c == u8(10)) { return i; } else { unit };
        if (hidden) { continue(i + usize(1), false); } else { unit };
        if (c == u8(34)) { return i; } else { unit };
        continue(i + usize(1), c == u8(92));
    }
}
// Digits, and up to two more behind a point. The value is in hundredths. Kind 5 is a
// number that does not fit.
fn number(s: span<read,u8>, from: usize) -> Lexeme {
    loop (i = from, value = u64(0), behind = u8(0)) {
        let c = if (i < len(s)) { read(element(s, i)) } else { u8(10) };
        if (c == u8(46) && behind == u8(0)) { continue(next(i), value, u8(1)); } else { unit };
        if (is_digit(c) && behind < u8(3)) { unit } else { return finish_number(from, i, value, behind); };
        match times(value, u64(10)) {
            None => { return lexeme(u8(5), from, i, u64(0)); },
            Some(tenfold) => {
                match plus(tenfold, digit_of(c)) {
                    None => { return lexeme(u8(5), from, i, u64(0)); },
                    Some(more) => { continue(next(i), more, if (behind == u8(0)) { u8(0) } else { behind + u8(1) }); },
                }
            },
        }
    }
}
fn finish_number(from: usize, end: usize, value: u64, behind: u8) -> Lexeme {
    let factor = if (behind == u8(3)) { u64(1) } else { if (behind == u8(2)) { u64(10) } else { u64(100) } };
    match times(value, factor) {
        None => { lexeme(u8(5), from, end, u64(0)) },
        Some(v) => { lexeme(u8(2), from, end, v) },
    }
}
fn scan(s: span<read,u8>, from: usize) -> Lexeme {
    let start = skip_blanks(s, from);
    if (start >= len(s)) { return lexeme(u8(0), start, start, u64(0)); } else { unit };
    let c = read(element(s, start));
    if (c == u8(10) || c == u8(35)) { return lexeme(u8(0), start, start, u64(0)); } else { unit };
    if (is_letter(c)) { return lexeme(u8(1), start, name_end(s, start), u64(0)); } else { unit };
    if (is_digit(c)) { return number(s, start); } else { unit };
    if (c == u8(34)) { return lexeme(u8(3), start + usize(1), text_end(s, start + usize(1)), u64(0)); } else { unit };
    lexeme(u8(4), start, start + usize(1), u64(c))
}
// Where the scan goes on after a lexeme: after the closing quote of a text.
fn after(s: span<read,u8>, l: Lexeme) -> usize {
    let e = l@end;
    if (l@kind != u8(3) || e >= len(s)) { return e; } else { unit };
    if (read(element(s, e)) == u8(34)) { e + usize(1) } else { e }
}
fn line_start_after(s: span<read,u8>, from: usize) -> usize {
    loop (i = from) {
        if (i >= len(s)) { return i; } else { unit };
        if (read(element(s, i)) == u8(10)) { return i + usize(1); } else { continue(i + usize(1)); }
    }
}
fn same_part(s: span<read,u8>, a: usize, a_end: usize, b: usize, b_end: usize) -> bool {
    if (a > a_end || b > b_end) { return false; } else { unit };
    if ({ a_end - a } != { b_end - b }) { return false; } else { unit };
    loop (i = a, j = b) {
        if (i >= a_end || i >= len(s) || j >= len(s)) { return i >= a_end; } else { unit };
        if (read(element(s, i)) != read(element(s, j))) { return false; } else { continue(i + usize(1), j + usize(1)); }
    }
}
// Is the lexeme this word? A word of a command is given with up to eight characters; the
// rest of w is 0.
fn is_word(s: span<read,u8>, l: Lexeme, w: Array<u8,8>) -> bool {
    if (l@kind != u8(1)) { return false; } else { unit };
    loan_read(w) { |r| starts_as(s, l@start, l@end, array_span(r)) }
}
fn starts_as(s: span<read,u8>, start: usize, end: usize, w: span<read,u8>) -> bool {
    loop (i = start, j = usize(0)) {
        let c = if (i < end && i < len(s)) { lower(read(element(s, i))) } else { u8(0) };
        if (j >= len(w)) { return c == u8(0); } else { unit };
        if (c != read(element(w, j))) { return false; } else { unit };
        if (c == u8(0)) { return true; } else { continue(next(i), j + usize(1)); }
    }
}
fn word3(a: u8, b: u8, c: u8) -> Array<u8,8> { Array<u8,8>{a, b, c, u8(0), u8(0), u8(0), u8(0), u8(0)} }
fn word4(a: u8, b: u8, c: u8, d: u8) -> Array<u8,8> { Array<u8,8>{a, b, c, d, u8(0), u8(0), u8(0), u8(0)} }
fn word5(a: u8, b: u8, c: u8, d: u8, e: u8) -> Array<u8,8> { Array<u8,8>{a, b, c, d, e, u8(0), u8(0), u8(0)} }

// ---- The accounts. A table with open addresses finds a name; the accounts themselves
// stand in the order in which they were opened. A name is a part of the input.
struct Account { start: usize, end: usize, money: u64, came: u64, went: u64, rate: u64, moves: u64 }
// One change of money, for undo. from or to is the number of accounts if there is none.
struct Change { from: usize, to: usize, amount: u64 }
struct Book {
    accounts: HeapArray<Account>, slots: HeapArray<usize>, changes: HeapArray<Change>,
    opened: usize, changed: usize, day: u64
}
fn hash_part(s: span<read,u8>, start: usize, end: usize) -> u64 {
    loop (i = start, h = u64(5381)) {
        if (i >= end || i >= len(s)) { return h; } else { unit };
        let m = { h % u64(16777213) } * u64(33);
        continue(i + usize(1), m + u64(read(element(s, i))));
    }
}
// The number of the account with this name, or none. A slot has the number plus 1, or 0.
fn find_account(s: span<read,u8>, accounts: span<read,Account>, slots: span<read,usize>, start: usize, end: usize) -> Option<usize> {
    let n = len(slots);
    if (n == usize(0)) { return Option<usize>::None; } else { unit };
    let first = usize(hash_part(s, start, end) % u64(n));
    loop (at = first, seen = usize(0)) {
        if (at >= n || seen >= n) { return Option<usize>::None; } else { unit };
        let slot = read(element(slots, at));
        if (slot == usize(0) || slot > len(accounts)) { return Option<usize>::None; } else { unit };
        let a = read(element(accounts, slot - usize(1)));
        if (same_part(s, a@start, a@end, start, end)) { return Option<usize>::Some(slot - usize(1)); } else { unit };
        let up = at + usize(1);
        continue(if (up == n) { usize(0) } else { up }, seen + usize(1));
    }
}
fn free_slot(slots: span<read,usize>, first: usize) -> Option<usize> {
    let n = len(slots);
    loop (at = first, seen = usize(0)) {
        if (at >= n || seen >= n) { return Option<usize>::None; } else { unit };
        if (read(element(slots, at)) == usize(0)) { return Option<usize>::Some(at); } else { unit };
        let up = at + usize(1);
        continue(if (up == n) { usize(0) } else { up }, seen + usize(1));
    }
}
// Opens an account. Failure 3: the name is there already. Failure 4: no room.
fn open_account(s: span<read,u8>, b: ref<write,Book>, l: Lexeme) -> u8 {
    let accounts = array_span(b@accounts);
    let slots = array_span(b@slots);
    match find_account(s, accounts, slots, l@start, l@end) { None => { unit }, Some(i) => { return u8(3); }, };
    let i = read(b@opened);
    let n = len(slots);
    if (i >= len(accounts) || n == usize(0)) { return u8(4); } else { unit };
    let first = usize(hash_part(s, l@start, l@end) % u64(n));
    match free_slot(slots, first) {
        None => { u8(4) },
        Some(at) => {
            if (at >= len(slots)) { return u8(4); } else { unit };
            store(element(slots, at), i + usize(1));
            store(element(accounts, i), Account { start: l@start, end: l@end, money: u64(0), came: u64(0), went: u64(0), rate: u64(0), moves: u64(0) });
            store(b@opened, i + usize(1));
            u8(0)
        },
    }
}
fn account_of(s: span<read,u8>, b: ref<write,Book>, l: Lexeme) -> Option<usize> {
    if (l@kind != u8(1)) { return Option<usize>::None; } else { unit };
    find_account(s, array_span(b@accounts), array_span(b@slots), l@start, l@end)
}
fn money_of(accounts: span<read,Account>, i: usize) -> u64 {
    if (i < len(accounts)) { let a = read(element(accounts, i)); a@money } else { u64(0) }
}
// Can the amount go into this account? Account i may be no account at all.
fn has_room(accounts: span<read,Account>, i: usize, amount: u64) -> bool {
    if (i >= len(accounts)) { return true; } else { unit };
    let a = read(element(accounts, i));
    let money = match plus(a@money, amount) { None => { false }, Some(m) => { true }, };
    let came = match plus(a@came, amount) { None => { false }, Some(m) => { true }, };
    money && came
}
fn pay_out(accounts: span<write,Account>, i: usize, amount: u64) -> unit {
    if (i >= len(accounts)) { return unit; } else { unit };
    let e = element(accounts, i);
    match minus(read(e@money), amount) { None => { unit }, Some(m) => { store(e@money, m) }, };
    match plus(read(e@went), amount) { None => { unit }, Some(m) => { store(e@went, m) }, };
    match plus(read(e@moves), u64(1)) { None => { unit }, Some(m) => { store(e@moves, m) }, }
}
fn pay_in(accounts: span<write,Account>, i: usize, amount: u64) -> unit {
    if (i >= len(accounts)) { return unit; } else { unit };
    let e = element(accounts, i);
    match plus(read(e@money), amount) { None => { unit }, Some(m) => { store(e@money, m) }, };
    match plus(read(e@came), amount) { None => { unit }, Some(m) => { store(e@came, m) }, };
    match plus(read(e@moves), u64(1)) { None => { unit }, Some(m) => { store(e@moves, m) }, }
}
// Moves money from one account to another. The number of a missing side is too large for
// an account: money comes from outside, or goes there. Failure 5: too large a sum.
// Failure 6: not enough money. Nothing has changed after a failure.
fn transfer(b: ref<write,Book>, from: usize, to: usize, amount: u64) -> u8 {
    let accounts = array_span(b@accounts);
    if (from < len(accounts) && money_of(accounts, from) < amount) { return u8(6); } else { unit };
    if (from != to && has_room(accounts, to, amount)) { unit } else { return u8(5); };
    pay_out(accounts, from, amount);
    pay_in(accounts, to, amount);
    remember(b, Change { from: from, to: to, amount: amount });
    u8(0)
}
// Only the last changes are kept: when the list is full, the older half goes.
fn remember(b: ref<write,Book>, c: Change) -> unit {
    let list = array_span(b@changes);
    let n = read(b@changed);
    let at = if (n < len(list)) { n } else { drop_half(list) };
    if (at < len(list)) { store(element(list, at), c); store(b@changed, at + usize(1)) } else { unit }
}
fn drop_half(list: span<write,Change>) -> usize {
    let half = len(list) / usize(2);
    loop (i = half, to = usize(0)) {
        if (i >= len(list) || to >= len(list)) { return to; } else { unit };
        store(element(list, to), read(element(list, i)));
        continue(i + usize(1), to + usize(1));
    }
}
// Failure 11: nothing to take back. Failure 6: the money is no longer there.
fn undo(b: ref<write,Book>) -> u8 {
    let list = array_span(b@changes);
    let n = read(b@changed);
    if (n == usize(0) || n > len(list)) { return u8(11); } else { unit };
    let c = read(element(list, n - usize(1)));
    let accounts = array_span(b@accounts);
    if (c@to < len(accounts) && money_of(accounts, c@to) < c@amount) { return u8(6); } else { unit };
    un_pay_in(accounts, c@to, c@amount);
    un_pay_out(accounts, c@from, c@amount);
    store(b@changed, n - usize(1));
    u8(0)
}
fn un_pay_in(accounts: span<write,Account>, i: usize, amount: u64) -> unit {
    if (i >= len(accounts)) { return unit; } else { unit };
    let e = element(accounts, i);
    match minus(read(e@money), amount) { None => { unit }, Some(m) => { store(e@money, m) }, };
    match minus(read(e@came), amount) { None => { unit }, Some(m) => { store(e@came, m) }, };
    match minus(read(e@moves), u64(1)) { None => { unit }, Some(m) => { store(e@moves, m) }, }
}
fn un_pay_out(accounts: span<write,Account>, i: usize, amount: u64) -> unit {
    if (i >= len(accounts)) { return unit; } else { unit };
    let e = element(accounts, i);
    match plus(read(e@money), amount) { None => { unit }, Some(m) => { store(e@money, m) }, };
    match minus(read(e@went), amount) { None => { unit }, Some(m) => { store(e@went, m) }, };
    match minus(read(e@moves), u64(1)) { None => { unit }, Some(m) => { store(e@moves, m) }, }
}

// ---- Expressions. Two stacks: the values, and the operators that still wait.
struct Depth { values: usize, waiting: usize }
sum Value { Is(u64), Failed(u8) }
fn rank(op: u8) -> u8 {
    if (op == u8(42) || op == u8(47)) { return u8(2); } else { unit };
    if (op == u8(43) || op == u8(45)) { u8(1) } else { u8(0) }
}
// a * b of two amounts in hundredths is an amount in hundredths of hundredths.
fn apply(op: u8, a: u64, b: u64) -> Value {
    if (op == u8(43)) { return match plus(a, b) { None => { Value::Failed(u8(5)) }, Some(v) => { Value::Is(v) }, }; } else { unit };
    if (op == u8(45)) { return match minus(a, b) { None => { Value::Failed(u8(6)) }, Some(v) => { Value::Is(v) }, }; } else { unit };
    if (op == u8(42)) { return match times(a, b) { None => { Value::Failed(u8(5)) }, Some(v) => { Value::Is(v / u64(100)) }, }; } else { unit };
    if (op != u8(47)) { return Value::Failed(u8(7)); } else { unit };
    if (b == u64(0)) { return Value::Failed(u8(8)); } else { unit };
    match times(a, u64(100)) { None => { Value::Failed(u8(5)) }, Some(v) => { Value::Is(v / b) }, }
}
fn push_value(values: span<write,u64>, d: ref<write,Depth>, v: u64) -> u8 {
    let n = read(d@values);
    if (n >= len(values)) { return u8(9); } else { unit };
    store(element(values, n), v);
    store(d@values, n + usize(1));
    u8(0)
}
fn push_op(waiting: span<write,u8>, d: ref<write,Depth>, op: u8) -> u8 {
    let n = read(d@waiting);
    if (n >= len(waiting)) { return u8(9); } else { unit };
    store(element(waiting, n), op);
    store(d@waiting, n + usize(1));
    u8(0)
}
fn top_op(waiting: span<read,u8>, d: ref<read,Depth>) -> u8 {
    let n = read(d@waiting);
    if (n == usize(0) || n > len(waiting)) { u8(0) } else { read(element(waiting, n - usize(1))) }
}
fn drop_op(d: ref<write,Depth>) -> unit {
    let n = read(d@waiting);
    if (n > usize(0)) { store(d@waiting, n - usize(1)) } else { unit }
}
// Does the operator on top with the two values on top.
fn work_off(values: span<write,u64>, waiting: span<read,u8>, d: ref<write,Depth>) -> u8 {
    let op = top_op(waiting, d);
    let n = read(d@values);
    if (n < usize(2) || n > len(values)) { return u8(7); } else { unit };
    let a = read(element(values, n - usize(2)));
    let b = read(element(values, n - usize(1)));
    match apply(op, a, b) {
        Failed(e) => { e },
        Is(v) => {
            store(element(values, n - usize(2)), v);
            store(d@values, n - usize(1));
            drop_op(d);
            u8(0)
        },
    }
}
// Does what waits and binds at least as strongly. With lowest 1 that is everything back to
// the open bracket.
fn work_off_to(values: span<write,u64>, waiting: span<read,u8>, d: ref<write,Depth>, lowest: u8) -> u8 {
    loop (left = len(waiting)) {
        if (rank(top_op(waiting, d)) < lowest) { return u8(0); } else { unit };
        if (left == usize(0)) { return u8(9); } else { unit };
        let e = work_off(values, waiting, d);
        if (e != u8(0)) { return e; } else { continue(left - usize(1)); }
    }
}
// An amount from from on. It ends where something stands that does not belong to it, and
// place gets that place.
fn amount(s: span<read,u8>, b: ref<write,Book>, from: usize, place: ref<write,usize>) -> Value {
    let values = Array<u64,16>{u64(0), u64(0), u64(0), u64(0), u64(0), u64(0), u64(0), u64(0), u64(0), u64(0), u64(0), u64(0), u64(0), u64(0), u64(0), u64(0)};
    let waiting = Array<u8,16>{u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0)};
    let depth = Depth { values: usize(0), waiting: usize(0) };
    loan_write(values) { |v| loan_write(waiting) { |w| loan_write(depth) { |d|
        let e = amount_steps(s, b, from, place, array_span(v), array_span(w), d);
        if (e != u8(0)) { Value::Failed(e) } else { result(array_span(v), array_span(w), d) }
    } } }
}
fn result(values: span<write,u64>, waiting: span<read,u8>, d: ref<write,Depth>) -> Value {
    let e = work_off_to(values, waiting, d, u8(1));
    if (e != u8(0)) { return Value::Failed(e); } else { unit };
    if (read(d@waiting) != usize(0) || read(d@values) != usize(1)) { return Value::Failed(u8(7)); } else { unit };
    if (len(values) == usize(0)) { Value::Failed(u8(7)) } else { Value::Is(read(element(values, usize(0)))) }
}
fn amount_steps(s: span<read,u8>, b: ref<write,Book>, from: usize, place: ref<write,usize>, values: span<write,u64>, waiting: span<write,u8>, d: ref<write,Depth>) -> u8 {
    loop (at = from, operand = true) {
        let l = scan(s, at);
        let c = if (l@kind == u8(4)) { l@value } else { u64(0) };
        store(place, l@start);
        if (operand) {
            if (c == u64(40)) {
                let e = push_op(waiting, d, u8(40));
                if (e != u8(0)) { return e; } else { continue(l@end, true); }
            } else { unit };
            let v = match operand_value(s, b, l) { Is(x) => { x }, Failed(e) => { return e; }, };
            let e = push_value(values, d, v);
            if (e != u8(0)) { return e; } else { continue(l@end, false); }
        } else { unit };
        if (c == u64(41)) {
            let e = work_off_to(values, waiting, d, u8(1));
            if (e != u8(0)) { return e; } else { unit };
            if (top_op(waiting, d) != u8(40)) { return u8(7); } else { unit };
            drop_op(d);
            continue(l@end, false);
        } else { unit };
        let op = if (c < u64(256)) { u8(c) } else { u8(0) };
        if (rank(op) == u8(0)) { return u8(0); } else { unit };
        let e = work_off_to(values, waiting, d, rank(op));
        if (e != u8(0)) { return e; } else { unit };
        let f = push_op(waiting, d, op);
        if (f != u8(0)) { return f; } else { continue(l@end, true); }
    }
}
fn operand_value(s: span<read,u8>, b: ref<write,Book>, l: Lexeme) -> Value {
    if (l@kind == u8(2)) { return Value::Is(l@value); } else { unit };
    if (l@kind == u8(5)) { return Value::Failed(u8(5)); } else { unit };
    if (l@kind != u8(1)) { return Value::Failed(u8(7)); } else { unit };
    match account_of(s, b, l) {
        None => { Value::Failed(u8(2)) },
        Some(i) => { Value::Is(money_of(array_span(b@accounts), i)) },
    }
}

// ---- Days. The day of a date is counted from 1 January 1600.
fn is_leap(y: u64) -> bool {
    { y % u64(4) } == u64(0) && { { y % u64(100) } != u64(0) || { y % u64(400) } == u64(0) }
}
fn days_in_month(y: u64, m: u64) -> u64 {
    if (m == u64(2)) { return if (is_leap(y)) { u64(29) } else { u64(28) }; } else { unit };
    if (m == u64(4) || m == u64(6) || m == u64(9) || m == u64(11)) { u64(30) } else { u64(31) }
}
fn days_before_month(y: u64, m: u64) -> u64 {
    loop (i = u64(1), days = u64(0)) {
        if (i >= m || i > u64(12) || days > u64(400)) { return days; } else { unit };
        continue(i + u64(1), days + days_in_month(y, i));
    }
}
fn day_number(y: u64, m: u64, d: u64) -> Option<u64> {
    if (y < u64(1600) || y > u64(9999) || m == u64(0) || m > u64(12)) { return Option<u64>::None; } else { unit };
    if (d == u64(0) || d > days_in_month(y, m)) { return Option<u64>::None; } else { unit };
    let years = y - u64(1600);
    let fourth = { years + u64(3) } / u64(4);
    let hundredth = { years + u64(99) } / u64(100);
    let four_hundredth = { years + u64(399) } / u64(400);
    let leaps = { fourth + four_hundredth } - least_u64(hundredth, fourth);
    let whole = { years * u64(365) } + leaps;
    match plus(whole, days_before_month(y, m)) { None => { Option<u64>::None }, Some(n) => { plus(n, d - u64(1)) }, }
}
fn least_u64(a: u64, b: u64) -> u64 { if (a < b) { a } else { b } }
// A date YEAR-MONTH-DAY. The scan gives its three numbers in hundredths.
fn date(s: span<read,u8>, from: usize, place: ref<write,usize>) -> Option<u64> {
    let y = scan(s, from);
    let dash = scan(s, y@end);
    let m = scan(s, dash@end);
    let dash2 = scan(s, m@end);
    let d = scan(s, dash2@end);
    store(place, d@end);
    let numbers = y@kind == u8(2) && m@kind == u8(2) && d@kind == u8(2);
    let dashes = dash@kind == u8(4) && dash@value == u64(45) && dash2@kind == u8(4) && dash2@value == u64(45);
    if (numbers && dashes) { day_number(y@value / u64(100), m@value / u64(100), d@value / u64(100)) } else { Option<u64>::None }
}
// Interest for some days at a rate in thousandths a year, rounded down.
fn interest(money: u64, rate: u64, days: u64) -> Option<u64> {
    match times(rate, days) {
        None => { Option<u64>::None },
        Some(share) => { match times(money, share) { None => { Option<u64>::None }, Some(x) => { Option<u64>::Some(x / u64(365000)) }, } },
    }
}
// Pays the interest of all accounts up to the new day. It can not be taken back, so the
// list of changes gets empty. Failure 5: money times rate times days does not fit.
fn go_to_day(b: ref<write,Book>, day: u64) -> u8 {
    let old = read(b@day);
    if (day < old) { return u8(10); } else { unit };
    let days = if (old == u64(0)) { u64(0) } else { day - old };
    let accounts = array_span(b@accounts);
    let n = least(read(b@opened), len(accounts));
    loop (i = usize(0)) {
        if (i >= n || i >= len(accounts)) { store(b@day, day); store(b@changed, usize(0)); return u8(0); } else { unit };
        let a = read(element(accounts, i));
        let more = match interest(a@money, a@rate, days) { None => { return u8(5); }, Some(x) => { x }, };
        if (more > u64(0) && has_room(accounts, i, more)) { pay_in(accounts, i, more) } else { unit };
        continue(i + usize(1));
    }
}

// ---- Reports
fn show(s: span<read,u8>, to: span<write,u8>, o: ref<write,Out>, a: Account) -> unit {
    put_part(to, o, s, a@start, a@end);
    put_money_right(to, o, a@money, usize(30));
    put_blank(to, o);
    put(to, o, u8(43));
    put_money(to, o, a@came);
    put_blank(to, o);
    put(to, o, u8(45));
    put_money(to, o, a@went);
    put_line(to, o)
}
fn list(s: span<read,u8>, to: span<write,u8>, o: ref<write,Out>, accounts: span<read,Account>, n: usize) -> unit {
    loop (i = usize(0), total = u64(0)) {
        if (i >= n || i >= len(accounts)) { put_total(to, o, total); return unit; } else { unit };
        let a = read(element(accounts, i));
        show(s, to, o, a);
        continue(i + usize(1), match plus(total, a@money) { None => { u64(18446744073709551615) }, Some(t) => { t }, });
    }
}
fn put_total(to: span<write,u8>, o: ref<write,Out>, total: u64) -> unit {
    put(to, o, u8(61));
    put_money_right(to, o, total, usize(30));
    put_line(to, o)
}
// Does account a stand before account b in the list of the largest? With equal money the
// older account comes first.
fn before(accounts: span<read,Account>, a: usize, b: usize) -> bool {
    let x = money_of(accounts, a);
    let y = money_of(accounts, b);
    x > y || { x == y && a < b }
}
fn swap_places(order: span<write,usize>, i: usize, j: usize) -> unit {
    if (i >= len(order) || j >= len(order)) { return unit; } else { unit };
    let x = read(element(order, i));
    store(element(order, i), read(element(order, j)));
    store(element(order, j), x)
}
fn place_at(order: span<read,usize>, i: usize) -> usize {
    if (i < len(order)) { read(element(order, i)) } else { usize(0) }
}
// Lets the entry at from sink in the heap order[0 .. n], where the last in the list of the
// largest stands on top.
fn sink(order: span<write,usize>, accounts: span<read,Account>, from: usize, n: usize) -> unit {
    loop (i = from) {
        if (i >= { n / usize(2) } || i > usize(4611686018427387903)) { return unit; } else { unit };
        let left = { i * usize(2) } + usize(1);
        let right = left + usize(1);
        let child = if (right < n && before(accounts, place_at(order, left), place_at(order, right))) { right } else { left };
        if (before(accounts, place_at(order, i), place_at(order, child))) { swap_places(order, i, child); continue(child); } else { return unit; }
    }
}
fn sort_by_money(order: span<write,usize>, accounts: span<read,Account>) -> unit {
    let n = len(order);
    loop (i = usize(0)) { if (i >= len(order)) { break unit; } else { store(element(order, i), i); continue(i + usize(1)); } };
    loop (i = n / usize(2)) { if (i == usize(0)) { break unit; } else { sink(order, accounts, i - usize(1), n); continue(i - usize(1)); } };
    loop (end = n) {
        if (end < usize(2)) { return unit; } else { unit };
        swap_places(order, usize(0), end - usize(1));
        sink(order, accounts, usize(0), end - usize(1));
        continue(end - usize(1));
    }
}
// Failure 4: no memory for the order.
fn top(s: span<read,u8>, to: span<write,u8>, o: ref<write,Out>, accounts: span<read,Account>, n: usize, most: u64) -> u8 {
    match try_heap_array<usize>(n) {
        None => { u8(4) },
        Some(order) => {
            loan_write(order) { |w|
                let places = array_span(w);
                sort_by_money(places, accounts);
                show_first(s, to, o, accounts, places, most)
            };
            release_heap(order);
            u8(0)
        },
    }
}
fn show_first(s: span<read,u8>, to: span<write,u8>, o: ref<write,Out>, accounts: span<read,Account>, order: span<read,usize>, most: u64) -> unit {
    loop (i = usize(0), left = most) {
        if (left == u64(0) || i >= len(order)) { return unit; } else { unit };
        let a = place_at(order, i);
        if (a < len(accounts)) { show(s, to, o, read(element(accounts, a))) } else { unit };
        continue(i + usize(1), left - u64(1));
    }
}
struct Stats { lowest: u64, highest: u64, total: u64, moves: u64 }
fn stats(accounts: span<read,Account>, n: usize) -> Stats {
    loop (i = usize(0), lowest = u64(18446744073709551615), highest = u64(0), total = u64(0), moves = u64(0)) {
        if (i >= n || i >= len(accounts)) { return Stats { lowest: lowest, highest: highest, total: total, moves: moves }; } else { unit };
        let a = read(element(accounts, i));
        let m = a@money;
        let t = match plus(total, m) { None => { total }, Some(x) => { x }, };
        let v = match plus(moves, a@moves) { None => { moves }, Some(x) => { x }, };
        continue(i + usize(1), if (m < lowest) { m } else { lowest }, if (m > highest) { m } else { highest }, t, v);
    }
}
fn put_stats(to: span<write,u8>, o: ref<write,Out>, accounts: span<read,Account>, n: usize) -> unit {
    let x = stats(accounts, n);
    let mean = if (n == usize(0)) { u64(0) } else { x@total / u64(n) };
    put_number(to, o, u64(n));
    put_blank(to, o);
    put_money(to, o, if (n == usize(0)) { u64(0) } else { x@lowest });
    put_blank(to, o);
    put_money(to, o, x@highest);
    put_blank(to, o);
    put_money(to, o, mean);
    put_blank(to, o);
    put_number(to, o, x@moves);
    put_line(to, o)
}
// A bar of up to 40 marks for each account; the largest has 40.
fn put_bars(s: span<read,u8>, to: span<write,u8>, o: ref<write,Out>, accounts: span<read,Account>, n: usize) -> unit {
    let x = stats(accounts, n);
    let unit_of_bar = { x@highest / u64(40) } + u64(1);
    loop (i = usize(0)) {
        if (i >= n || i >= len(accounts)) { return unit; } else { unit };
        let a = read(element(accounts, i));
        put_part(to, o, s, a@start, a@end);
        put_to_column(to, o, usize(16));
        put_marks(to, o, a@money / unit_of_bar);
        put_line(to, o);
        continue(i + usize(1));
    }
}
fn put_marks(to: span<write,u8>, o: ref<write,Out>, n: u64) -> unit {
    loop (i = u64(0)) {
        if (i >= n || i >= u64(40)) { return unit; } else { unit };
        put(to, o, u8(42));
        continue(i + u64(1));
    }
}
// Is the text s[a .. a_end] somewhere in s[b .. b_end]? Large and small letters are the same.
fn contains(s: span<read,u8>, a: usize, a_end: usize, b: usize, b_end: usize) -> bool {
    loop (i = b) {
        if (matches_at(s, a, a_end, i, b_end)) { return true; } else { unit };
        if (i >= b_end) { return false; } else { continue(i + usize(1)); }
    }
}
fn matches_at(s: span<read,u8>, a: usize, a_end: usize, at: usize, b_end: usize) -> bool {
    loop (i = a, j = at) {
        if (i >= a_end || i >= len(s)) { return true; } else { unit };
        if (j >= b_end || j >= len(s)) { return false; } else { unit };
        if (lower(read(element(s, i))) != lower(read(element(s, j)))) { return false; } else { continue(i + usize(1), j + usize(1)); }
    }
}
fn find(s: span<read,u8>, to: span<write,u8>, o: ref<write,Out>, accounts: span<read,Account>, n: usize, l: Lexeme) -> unit {
    loop (i = usize(0)) {
        if (i >= n || i >= len(accounts)) { return unit; } else { unit };
        let a = read(element(accounts, i));
        if (contains(s, l@start, l@end, a@start, a@end)) { show(s, to, o, a) } else { unit };
        continue(i + usize(1));
    }
}

// The plan of a loan: money is paid back in equal parts over some months, with interest in
// thousandths a year on what is left. One line for a month: number, interest, part, rest.
fn plan(to: span<write,u8>, o: ref<write,Out>, money: u64, rate: u64, months: u64) -> u8 {
    if (months == u64(0) || months > u64(600)) { return u8(5); } else { unit };
    let part = money / months;
    loop (i = u64(1), rest = money, paid = u64(0)) {
        if (i > months || i > u64(600)) { put_total(to, o, paid); return u8(0); } else { unit };
        let cost = match times(rest, rate) { None => { return u8(5); }, Some(x) => { x / u64(12000) }, };
        let now = if (i == months || part > rest) { rest } else { part };
        put_plan_line(to, o, i, cost, now, match minus(rest, now) { None => { u64(0) }, Some(x) => { x }, });
        let sum = match plus(paid, cost) { None => { return u8(5); }, Some(x) => { x }, };
        continue(i + u64(1), match minus(rest, now) { None => { u64(0) }, Some(x) => { x }, }, sum);
    }
}
fn put_plan_line(to: span<write,u8>, o: ref<write,Out>, i: u64, cost: u64, part: u64, rest: u64) -> unit {
    put_number(to, o, i);
    put_money_right(to, o, cost, usize(16));
    put_money_right(to, o, part, usize(32));
    put_money_right(to, o, rest, usize(48));
    put_line(to, o)
}
// The accounts as a table for another program: name;money;came;went, one in a line.
fn export_table(s: span<read,u8>, to: span<write,u8>, o: ref<write,Out>, accounts: span<read,Account>, n: usize) -> unit {
    loop (i = usize(0)) {
        if (i >= n || i >= len(accounts)) { return unit; } else { unit };
        let a = read(element(accounts, i));
        put_part(to, o, s, a@start, a@end);
        put(to, o, u8(59));
        put_money(to, o, a@money);
        put(to, o, u8(59));
        put_money(to, o, a@came);
        put(to, o, u8(59));
        put_money(to, o, a@went);
        put_line(to, o);
        continue(i + usize(1));
    }
}

// ---- Texts
// The text of a note. \n is a new line; before another character the backslash is dropped.
// A line is broken at a blank once it has 60 characters.
fn note(s: span<read,u8>, to: span<write,u8>, o: ref<write,Out>, start: usize, end: usize) -> unit {
    loop (i = start, hidden = false) {
        if (i >= end || i >= len(s)) { put_line(to, o); return unit; } else { unit };
        let c = read(element(s, i));
        if (hidden) { put(to, o, if (c == u8(110)) { u8(10) } else { c }); continue(i + usize(1), false); } else { unit };
        if (c == u8(92)) { continue(i + usize(1), true); } else { unit };
        put(to, o, if (c == u8(32) && read(o@column) >= usize(60)) { u8(10) } else { c });
        continue(i + usize(1), false);
    }
}
// The character of base 64 for six bits.
fn sixty_four(x: u32) -> u8 {
    if (x < u32(26)) { return u8(65) + u8(x); } else { unit };
    if (x < u32(52)) { return u8(97) + u8(x - u32(26)); } else { unit };
    if (x < u32(62)) { return u8(48) + u8(x - u32(52)); } else { unit };
    if (x == u32(62)) { u8(43) } else { u8(47) }
}
fn byte_or_zero(s: span<read,u8>, i: usize, end: usize) -> u32 {
    if (i < end && i < len(s)) { u32(read(element(s, i))) } else { u32(0) }
}
fn code(s: span<read,u8>, to: span<write,u8>, o: ref<write,Out>, start: usize, end: usize) -> unit {
    let stop = least(end, len(s));
    loop (i = start) {
        if (i >= stop) { put_line(to, o); return unit; } else { unit };
        let left = stop - i;
        let x = byte_or_zero(s, i, stop);
        let y = byte_or_zero(s, next(i), stop);
        let z = byte_or_zero(s, next(next(i)), stop);
        put(to, o, sixty_four({ x / u32(4) } % u32(64)));
        put(to, o, sixty_four({ { x % u32(4) } * u32(16) } + { { y / u32(16) } % u32(16) }));
        put(to, o, if (left > usize(1)) { sixty_four({ { y % u32(16) } * u32(4) } + { { z / u32(64) } % u32(4) }) } else { u8(61) });
        put(to, o, if (left > usize(2)) { sixty_four(z % u32(64)) } else { u8(61) });
        if (left <= usize(3)) { put_line(to, o); return unit; } else { continue(i + usize(3)); }
    }
}
// Adler-32 of everything that was written so far.
fn checksum(s: span<read,u8>, end: usize) -> u64 {
    loop (i = usize(0), a = u64(1), b = u64(0)) {
        let low = a % u64(65521);
        let high = b % u64(65521);
        if (i >= end || i >= len(s)) { return { high * u64(65536) } + low; } else { unit };
        let sum = low + u64(read(element(s, i)));
        continue(i + usize(1), sum, high + sum);
    }
}
fn put_hex(to: span<write,u8>, o: ref<write,Out>, x: u64) -> unit {
    loop (i = u8(0), unit_of = u64(268435456)) {
        if (i >= u8(8) || unit_of == u64(0)) { put_line(to, o); return unit; } else { unit };
        let d = u8({ x / unit_of } % u64(16));
        put(to, o, if (d < u8(10)) { u8(48) + d } else { if (d < u8(16)) { u8(87) + d } else { u8(63) } });
        continue(i + u8(1), unit_of / u64(16));
    }
}

// ---- Commands. Each gets the place after its own word and gives back what went wrong, or
// 0; place gets the place after the last lexeme that it used.
fn no_account() -> usize { usize(18446744073709551615) }
fn name_at(s: span<read,u8>, b: ref<write,Book>, at: usize, place: ref<write,usize>) -> Option<usize> {
    let l = scan(s, at);
    store(place, l@end);
    account_of(s, b, l)
}
fn do_open(s: span<read,u8>, b: ref<write,Book>, at: usize, place: ref<write,usize>) -> u8 {
    let l = scan(s, at);
    store(place, l@end);
    if (l@kind == u8(1)) { open_account(s, b, l) } else { u8(1) }
}
// in and out
fn do_one(s: span<read,u8>, b: ref<write,Book>, at: usize, place: ref<write,usize>, comes: bool) -> u8 {
    let i = match name_at(s, b, at, place) { None => { return u8(2); }, Some(i) => { i }, };
    let x = match amount(s, b, read(place), place) { Failed(e) => { return e; }, Is(x) => { x }, };
    if (comes) { transfer(b, no_account(), i, x) } else { transfer(b, i, no_account(), x) }
}
fn do_move(s: span<read,u8>, b: ref<write,Book>, at: usize, place: ref<write,usize>) -> u8 {
    let i = match name_at(s, b, at, place) { None => { return u8(2); }, Some(i) => { i }, };
    let j = match name_at(s, b, read(place), place) { None => { return u8(2); }, Some(j) => { j }, };
    let x = match amount(s, b, read(place), place) { Failed(e) => { return e; }, Is(x) => { x }, };
    transfer(b, i, j, x)
}
fn do_rate(s: span<read,u8>, b: ref<write,Book>, at: usize, place: ref<write,usize>) -> u8 {
    let i = match name_at(s, b, at, place) { None => { return u8(2); }, Some(i) => { i }, };
    let l = scan(s, read(place));
    store(place, l@end);
    if (l@kind != u8(2) || l@value > u64(100000)) { return u8(5); } else { unit };
    let accounts = array_span(b@accounts);
    if (i >= len(accounts)) { return u8(2); } else { unit };
    let e = element(accounts, i);
    store(e@rate, l@value / u64(100));
    u8(0)
}
fn do_on(s: span<read,u8>, b: ref<write,Book>, at: usize, place: ref<write,usize>) -> u8 {
    match date(s, at, place) { None => { u8(10) }, Some(day) => { go_to_day(b, day) }, }
}
fn do_show(s: span<read,u8>, to: span<write,u8>, o: ref<write,Out>, b: ref<write,Book>, at: usize, place: ref<write,usize>) -> u8 {
    let i = match name_at(s, b, at, place) { None => { return u8(2); }, Some(i) => { i }, };
    let accounts = array_span(b@accounts);
    if (i < len(accounts)) { show(s, to, o, read(element(accounts, i))); u8(0) } else { u8(2) }
}
fn do_top(s: span<read,u8>, to: span<write,u8>, o: ref<write,Out>, b: ref<write,Book>, at: usize, place: ref<write,usize>) -> u8 {
    let l = scan(s, at);
    store(place, l@end);
    if (l@kind != u8(2)) { return u8(5); } else { unit };
    let accounts = array_span(b@accounts);
    let n = least(read(b@opened), len(accounts));
    if (n == usize(0)) { return u8(0); } else { unit };
    top(s, to, o, accounts, n, l@value / u64(100))
}
// plan AMOUNT , PERMILLE , MONTHS
fn do_plan(s: span<read,u8>, to: span<write,u8>, o: ref<write,Out>, b: ref<write,Book>, at: usize, place: ref<write,usize>) -> u8 {
    let x = match amount(s, b, at, place) { Failed(e) => { return e; }, Is(x) => { x }, };
    let comma = scan(s, read(place));
    let rate = scan(s, comma@end);
    let comma2 = scan(s, rate@end);
    let months = scan(s, comma2@end);
    store(place, months@end);
    if (comma@value != u64(44) || comma2@value != u64(44)) { return u8(7); } else { unit };
    if (comma@kind != u8(4) || comma2@kind != u8(4) || rate@kind != u8(2) || months@kind != u8(2)) { return u8(7); } else { unit };
    plan(to, o, x, rate@value / u64(100), months@value / u64(100))
}
// The commands with a text in quotes: 0 find, 1 note, 2 code.
fn do_text(s: span<read,u8>, to: span<write,u8>, o: ref<write,Out>, b: ref<write,Book>, at: usize, place: ref<write,usize>, which: u8) -> u8 {
    let l = scan(s, at);
    store(place, after(s, l));
    if (l@kind != u8(3)) { return u8(1); } else { unit };
    if (which == u8(1)) { note(s, to, o, l@start, l@end); return u8(0); } else { unit };
    if (which == u8(2)) { code(s, to, o, l@start, l@end); return u8(0); } else { unit };
    let accounts = array_span(b@accounts);
    find(s, to, o, accounts, least(read(b@opened), len(accounts)), l);
    u8(0)
}
fn do_report(s: span<read,u8>, to: span<write,u8>, o: ref<write,Out>, b: ref<write,Book>, which: u8) -> u8 {
    let accounts = array_span(b@accounts);
    let n = least(read(b@opened), len(accounts));
    if (which == u8(0)) { list(s, to, o, accounts, n); return u8(0); } else { unit };
    if (which == u8(3)) { export_table(s, to, o, accounts, n); return u8(0); } else { unit };
    if (which == u8(1)) { put_stats(to, o, accounts, n) } else { put_bars(s, to, o, accounts, n) };
    u8(0)
}
fn change(s: span<read,u8>, b: ref<write,Book>, l: Lexeme, place: ref<write,usize>) -> Option<u8> {
    let at = l@end;
    if (is_word(s, l, word4(u8(111), u8(112), u8(101), u8(110)))) { return Option<u8>::Some(do_open(s, b, at, place)); } else { unit };
    if (is_word(s, l, word3(u8(105), u8(110), u8(0)))) { return Option<u8>::Some(do_one(s, b, at, place, true)); } else { unit };
    if (is_word(s, l, word3(u8(111), u8(117), u8(116)))) { return Option<u8>::Some(do_one(s, b, at, place, false)); } else { unit };
    if (is_word(s, l, word4(u8(109), u8(111), u8(118), u8(101)))) { return Option<u8>::Some(do_move(s, b, at, place)); } else { unit };
    if (is_word(s, l, word4(u8(114), u8(97), u8(116), u8(101)))) { return Option<u8>::Some(do_rate(s, b, at, place)); } else { unit };
    if (is_word(s, l, word3(u8(111), u8(110), u8(0)))) { return Option<u8>::Some(do_on(s, b, at, place)); } else { unit };
    if (is_word(s, l, word4(u8(117), u8(110), u8(100), u8(111)))) { return Option<u8>::Some(undo(b)); } else { unit };
    Option<u8>::None
}
fn report(s: span<read,u8>, to: span<write,u8>, o: ref<write,Out>, b: ref<write,Book>, l: Lexeme, place: ref<write,usize>) -> u8 {
    let at = l@end;
    if (is_word(s, l, word4(u8(115), u8(104), u8(111), u8(119)))) { return do_show(s, to, o, b, at, place); } else { unit };
    if (is_word(s, l, word4(u8(108), u8(105), u8(115), u8(116)))) { return do_report(s, to, o, b, u8(0)); } else { unit };
    if (is_word(s, l, word3(u8(116), u8(111), u8(112)))) { return do_top(s, to, o, b, at, place); } else { unit };
    if (is_word(s, l, word5(u8(115), u8(116), u8(97), u8(116), u8(115)))) { return do_report(s, to, o, b, u8(1)); } else { unit };
    if (is_word(s, l, word4(u8(98), u8(97), u8(114), u8(115)))) { return do_report(s, to, o, b, u8(2)); } else { unit };
    if (is_word(s, l, word4(u8(102), u8(105), u8(110), u8(100)))) { return do_text(s, to, o, b, at, place, u8(0)); } else { unit };
    if (is_word(s, l, word4(u8(110), u8(111), u8(116), u8(101)))) { return do_text(s, to, o, b, at, place, u8(1)); } else { unit };
    if (is_word(s, l, word4(u8(99), u8(111), u8(100), u8(101)))) { return do_text(s, to, o, b, at, place, u8(2)); } else { unit };
    if (is_word(s, l, word5(u8(116), u8(97), u8(98), u8(108), u8(101)))) { return do_report(s, to, o, b, u8(3)); } else { unit };
    if (is_word(s, l, word4(u8(112), u8(108), u8(97), u8(110)))) { return do_plan(s, to, o, b, at, place); } else { unit };
    if (is_word(s, l, word3(u8(115), u8(117), u8(109)))) { let sum = checksum(to, read(o@used)); put_hex(to, o, sum); return u8(0); } else { unit };
    u8(1)
}
// One line from at on. Failure 1: no such command, or something behind it.
fn command(s: span<read,u8>, to: span<write,u8>, o: ref<write,Out>, b: ref<write,Book>, at: usize) -> u8 {
    let l = scan(s, at);
    if (l@kind == u8(0)) { return u8(0); } else { unit };
    let place = l@end;
    let e = loan_write(place) { |p| match change(s, b, l, p) { Some(e) => { e }, None => { report(s, to, o, b, l, p) }, } };
    if (e != u8(0)) { return e; } else { unit };
    let rest = scan(s, place);
    if (rest@kind == u8(0)) { u8(0) } else { u8(1) }
}

// ---- From C.
fn count_lines(s: span<read,u8>) -> usize {
    loop (i = usize(0), n = usize(1)) {
        if (i >= len(s) || n > usize(1000000)) { return n; } else { unit };
        continue(i + usize(1), if (read(element(s, i)) == u8(10)) { n + usize(1) } else { n });
    }
}
fn run(s: span<read,u8>, to: span<write,u8>, o: ref<write,Out>, b: ref<write,Book>, line: ref<write,usize>) -> u8 {
    loop (at = usize(0), n = usize(1)) {
        store(line, n);
        if (at >= len(s)) { return u8(0); } else { unit };
        let e = command(s, to, o, b, at);
        if (e != u8(0)) { return e; } else { continue(line_start_after(s, at), next(n)); }
    }
}
// Every line can open an account at most, so the tables have their size from the start.
fn new_book(lines: usize) -> Option<Book> {
    if (lines == usize(0) || lines > usize(1000001)) { return Option<Book>::None; } else { unit };
    let accounts = match try_heap_array<Account>(lines) { None => { return Option<Book>::None; }, Some(a) => { a }, };
    let slots = match try_heap_array<usize>(lines * usize(2)) { None => { release_heap(accounts); return Option<Book>::None; }, Some(a) => { a }, };
    match try_heap_array<Change>(usize(64)) {
        None => { release_heap(accounts); release_heap(slots); Option<Book>::None },
        Some(changes) => { Option<Book>::Some(Book { accounts: accounts, slots: slots, changes: changes, opened: usize(0), changed: usize(0), day: u64(0) }) },
    }
}
// numbers: how much was written, how much did not fit, the line of the error.
export(c) fn book_run(nonnull s: span<read,u8>, nonnull to: span<write,u8>, nonnull numbers: ref<write,Array<usize,3>>) -> i32 {
    let o = Out { used: usize(0), lost: usize(0), column: usize(0) };
    let line = usize(0);
    let b = match new_book(count_lines(s)) { None => { return i32(4); }, Some(b) => { b }, };
    let e = loan_write(b) { |w| loan_write(o) { |p| loan_write(line) { |l| run(s, to, p, w, l) } } };
    let Book { accounts, slots, changes, opened, changed, day } = b;
    release_heap(accounts);
    release_heap(slots);
    release_heap(changes);
    let n = array_span(numbers);
    store(element(n, usize(0)), o@used);
    store(element(n, usize(1)), o@lost);
    store(element(n, usize(2)), line);
    i32(e)
}
