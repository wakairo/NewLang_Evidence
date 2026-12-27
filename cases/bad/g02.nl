struct Text { bytes: HeapArray<u8>, used: usize, lost: usize }

struct Piece { at: usize, count: usize }

struct Entry {
    key_at: usize, key_len: usize, val_at: usize, val_len: usize,
    hash: u32, line: u32, kind: u8, state: u8,
}

struct Table {
    slots: HeapArray<Entry>, pool: HeapArray<u8>, pool_used: usize,
    live: usize, dead: usize, replaced: usize,
}

struct Report { lines: u32, pairs: u32, sections: u32, blank: u32, bad: u32, first_bad: u32, first_code: u8 }

struct Settings { width: u32, height: u32, port: u16, retry: bool, limit: i64 }

struct PairAt { key: Piece, val: Piece }

struct Loaded { slots: HeapArray<Entry>, pool: HeapArray<u8>, pool_used: usize, live: usize, replaced: usize, report: Report }

sum Line { Blank, Section(Piece), Pair(PairAt), Wrong(u8), }

sum Number { Exact(i64), NotNumber, TooLarge, }

sum Put { Added, Replaced, NoRoom, }

sum Checked { Good(Settings), Missing(u8), OutOfRange(u8), }

fn not(b: bool) -> bool {
    if (b) { false } else { true }
}

fn is_space(x: u8) -> bool {
    x == u8(32) || x == u8(9) || x == u8(13)
}

fn is_digit(x: u8) -> bool {
    x >= u8(48) && x <= u8(57)
}

fn is_letter(x: u8) -> bool {
    let low = x >= u8(97) && x <= u8(122);
    let high = x >= u8(65) && x <= u8(90);
    low || high || x == u8(95)
}

fn is_name_byte(x: u8) -> bool {
    is_letter(x) || is_digit(x) || x == u8(46)
}

fn lower(x: u8) -> u8 {
    if (x >= u8(65)) {
        if (x <= u8(90)) { x + u8(32) } else { x }
    } else { x }
}

fn smaller(a: usize, b: usize) -> usize {
    if (a < b) { a } else { b }
}

fn count_more(n: u32) -> u32 {
    if (n < u32(4000000000)) { n + u32(1) } else { n }
}

fn same_bytes(a: span<read,u8>, b: span<read,u8>) -> bool {
    let n = len(a);
    if (n == len(b)) {
        loop (i = usize(0)) {
            if (i < n) {
                if (read(element(a, i)) == read(element(b, i))) {
                    continue(i + usize(1));
                } else { return false; }
            } else { return true; }
        }
    } else { false }
}

fn same_word(a: span<read,u8>, word: span<read,u8>) -> bool {
    if (len(a) == len(word)) {
        loop (i = usize(0)) {
            if (i < len(a)) {
                let x = lower(read(element(a, i)));
                if (x == read(element(word, i))) {
                    continue(i + usize(1));
                } else { return false; }
            } else { return true; }
        }
    } else { false }
}

fn before(a: span<read,u8>, b: span<read,u8>) -> bool {
    let n = smaller(len(a), len(b));
    loop (i = usize(0)) {
        if (i < n) {
            if (i < len(a)) {
                if (i < len(b)) {
                    let x = read(element(a, i));
                    let y = read(element(b, i));
                    if (x < y) { return true; } else {
                        if (x > y) { return false; } else { continue(i + usize(1)); }
                    }
                } else { return false; }
            } else { return true; }
        } else {
            return len(a) < len(b);
        }
    }
}

fn hash_bytes(s: span<read,u8>) -> u32 {
    loop (i = usize(0), h = u32(5381)) {
        if (i < len(s)) {
            let part = h % u32(16777213);
            let up = part * u32(33);
            let x = u32(read(element(s, i)));
            continue(i + usize(1), up + x);
        } else { break h; }
    }
}

fn find_byte(s: span<read,u8>, from: usize, want: u8) -> usize {
    loop (i = from) {
        if (i < len(s)) {
            if (read(element(s, i)) == want) { return i; } else { continue(i + usize(1)); }
        } else { return len(s); }
    }
}

fn skip_space(s: span<read,u8>, from: usize) -> usize {
    loop (i = from) {
        if (i < len(s)) {
            if (is_space(read(element(s, i)))) { continue(i + usize(1)); } else { break i; }
        } else { break len(s); }
    }
}

fn skip_name(s: span<read,u8>, from: usize) -> usize {
    loop (i = from) {
        if (i < len(s)) {
            if (is_name_byte(read(element(s, i)))) { continue(i + usize(1)); } else { break i; }
        } else { break len(s); }
    }
}

fn trim_end(s: span<read,u8>, from: usize) -> usize {
    loop (n = len(s)) {
        if (n > from) {
            let last = n - usize(1);
            if (last < len(s)) {
                if (is_space(read(element(s, last)))) { continue(last); } else { break n; }
            } else { break n; }
        } else { break from; }
    }
}

fn count_lines(s: span<read,u8>) -> usize {
    loop (i = usize(0), n = usize(1)) {
        if (i < len(s)) {
            if (read(element(s, i)) == u8(10)) {
                if (n < usize(1000000)) { continue(i + usize(1), n + usize(1)); } else { break n; }
            } else { continue(i + usize(1), n); }
        } else { break n; }
    }
}

fn push(t: ref<write,Text>, x: u8) -> unit {
    let out = array_span(t@bytes);
    let at = read(t@used);
    if (at < len(out)) {
        store(element(out, at), x);
        store(t@used, at + usize(1))
    } else {
        let lost = read(t@lost);
        if (lost < usize(1000000)) { store(t@lost, lost + usize(1)) } else { unit }
    }
}

fn append(t: ref<write,Text>, from: span<read,u8>) -> unit {
    let out = array_span(t@bytes);
    let at = read(t@used);
    let n = len(from);
    if (at <= len(out)) {
        let room = len(out) - at;
        if (n <= room) {
            copy_elements(subspan(out, at, n), from);
            store(t@used, at + n)
        } else {
            store(t@lost, n)
        }
    } else { unit }
}

fn clear(t: ref<write,Text>) -> unit {
    store(t@used, usize(0));
    store(t@lost, usize(0))
}

fn append_piece(t: ref<write,Text>, from: span<read,u8>, at: usize, count: usize) -> unit {
    if (at <= len(from)) {
        let room = len(from) - at;
        if (count <= room) { append(t, subspan(from, at, count)) } else { unit }
    } else { unit }
}

fn text_is(t: ref<read,Text>, want: span<read,u8>) -> bool {
    let all = array_span(t@bytes);
    let n = read(t@used);
    if (read(t@lost) == usize(0)) {
        if (n <= len(all)) { same_bytes(subspan(all, usize(0), n), want) } else { false }
    } else { false }
}

fn end_text(t: Text) -> usize {
    let Text { bytes, used, lost } = t;
    release_heap(bytes);
    used
}

fn push_digits(t: ref<write,Text>, value: u64) -> unit {
    let digits = Array<u8,20>{
        u8(48), u8(48), u8(48), u8(48), u8(48), u8(48), u8(48), u8(48), u8(48), u8(48),
        u8(48), u8(48), u8(48), u8(48), u8(48), u8(48), u8(48), u8(48), u8(48), u8(48)
    };
    loan_write(digits) { |w|
        let s = array_span(w);
        let start = loop (at = usize(20), v = value) {
            if (at > usize(0)) {
                let i = at - usize(1);
                let d = u8(v % u64(10));
                if (i < len(s)) { store(element(s, i), d + u8(48)) } else { unit };
                let rest = v / u64(10);
                if (rest == u64(0)) { break i; } else { continue(i, rest); }
            } else { break at; }
        };
        if (start <= len(s)) {
            append(t, subspan(s, start, len(s) - start))
        } else { unit }
    }
}

fn push_number(t: ref<write,Text>, value: i64) -> unit {
    if (value < i64(0)) {
        push(t, u8(45));
        let up = value + i64(1);
        let flipped = i64(0) - up;
        let size = u64(flipped);
        push_digits(t, size + u64(1))
    } else {
        push_digits(t, u64(value))
    }
}

fn read_number(s: span<read,u8>) -> Number {
    if (len(s) == usize(0)) { return Number::NotNumber; } else { unit };
    let negative = if (usize(0) < len(s)) { read(element(s, usize(0))) == u8(45) } else { false };
    let from = if (negative) { usize(1) } else { usize(0) };
    if (from == len(s)) { return Number::NotNumber; } else { unit };
    loop (i = from, v = i64(0)) {
        if (i < len(s)) {
            let x = read(element(s, i));
            if (is_digit(x)) {
                if (v >= i64(0) && v <= i64(922337203685477579)) {
                    let d = if (x >= u8(48)) { x - u8(48) } else { u8(0) };
                    let tens = v * i64(10);
                    let one = i64(d % u8(10));
                    continue(i + usize(1), tens + one);
                } else { return Number::TooLarge; }
            } else {
                if (x == u8(95)) { continue(i + usize(1), v); } else { return Number::NotNumber; }
            }
        } else {
            if (negative) {
                if (v >= i64(0)) { return Number::Exact(i64(0) - v); } else { return Number::TooLarge; }
            } else { return Number::Exact(v); }
        }
    }
}

fn read_flag(s: span<read,u8>) -> Option<bool> {
    let on = Array<u8,2>{u8(111), u8(110)};
    let yes = Array<u8,3>{u8(121), u8(101), u8(115)};
    let truth = Array<u8,4>{u8(116), u8(114), u8(117), u8(101)};
    let off = Array<u8,3>{u8(111), u8(102), u8(102)};
    let no = Array<u8,2>{u8(110), u8(111)};
    let lie = Array<u8,5>{u8(102), u8(97), u8(108), u8(115), u8(101)};
    let up = loan_read(on) { |a| loan_read(yes) { |b| loan_read(truth) { |c|
        same_word(s, array_span(a)) || same_word(s, array_span(b)) || same_word(s, array_span(c))
    } } };
    let down = loan_read(off) { |a| loan_read(no) { |b| loan_read(lie) { |c|
        same_word(s, array_span(a)) || same_word(s, array_span(b)) || same_word(s, array_span(c))
    } } };
    if (up) { Option<bool>::Some(true) } else {
        if (down) { Option<bool>::Some(false) } else { Option<bool>::None }
    }
}

fn split_line(s: span<read,u8>) -> Line {
    let start = skip_space(s, usize(0));
    if (start < len(s)) {
        let head = read(element(s, start));
        if (head == u8(35) || head == u8(59)) { Line::Blank } else {
            if (head == u8(91)) { split_section(s, start) } else { split_pair(s, start) }
        }
    } else { Line::Blank }
}

fn split_section(s: span<read,u8>, open: usize) -> Line {
    if (open < len(s)) {
        let from = open + usize(1);
        let stop = skip_name(s, from);
        if (stop > from) {
            if (stop < len(s)) {
                if (read(element(s, stop)) == u8(93)) {
                    let rest = skip_space(s, stop + usize(1));
                    if (rest >= len(s)) {
                        Line::Section(Piece { at: from, count: stop - from })
                    } else { Line::Wrong(u8(7)) }
                } else { Line::Wrong(u8(6)) }
            } else { Line::Wrong(u8(6)) }
        } else { Line::Wrong(u8(5)) }
    } else { Line::Blank }
}

fn split_pair(s: span<read,u8>, start: usize) -> Line {
    let stop = skip_name(s, start);
    let equals = skip_space(s, stop);
    if (equals < len(s)) {
        if (read(element(s, equals)) == u8(61)) {
            if (stop > start) {
                let from = skip_space(s, equals + usize(1));
                let finish = trim_end(s, from);
                let size = if (finish >= from) { finish - from } else { usize(0) };
                Line::Pair(PairAt {
                    key: Piece { at: start, count: stop - start },
                    val: Piece { at: from, count: size },
                })
            } else { Line::Wrong(u8(3)) }
        } else { Line::Wrong(u8(2)) }
    } else { Line::Wrong(u8(2)) }
}

fn make_key(out: ref<write,Text>, section: span<read,u8>, line: span<read,u8>, name: Piece) -> bool {
    clear(out);
    if (len(section) > usize(0)) {
        append(out, section);
        push(out, u8(46))
    } else { unit };
    append_piece(out, line, name@at, name@count);
    read(out@lost) == usize(0)
}

fn new_table(slots: usize, bytes: usize) -> Option<Table> {
    let s = match try_heap_array<Entry>(slots) {
        None => { return Option<Table>::None; },
        Some(v) => { v },
    };
    match try_heap_array<u8>(bytes) {
        None => {
            release_heap(s);
            Option<Table>::None
        },
        Some(p) => {
            Option<Table>::Some(Table {
                slots: s, pool: p, pool_used: usize(0),
                live: usize(0), dead: usize(0), replaced: usize(0),
            })
        },
    }
}

fn end_table(t: Table) -> usize {
    let Table { slots, pool, pool_used, live, dead, replaced } = t;
    release_heap(slots);
    release_heap(pool);
    live
}

fn piece_is(pool: span<read,u8>, at: usize, count: usize, want: span<read,u8>) -> bool {
    if (at <= len(pool)) {
        let room = len(pool) - at;
        if (count <= room) { same_bytes(subspan(pool, at, count), want) } else { false }
    } else { false }
}

fn first_slot(hash: u32, slots: usize) -> usize {
    if (slots > usize(0)) { usize(hash) % slots } else { usize(0) }
}

fn next_slot(i: usize, slots: usize) -> usize {
    if (i < slots) {
        let n = i + usize(1);
        if (n < slots) { n } else { usize(0) }
    } else { usize(0) }
}

fn find_slot(slots: span<read,Entry>, pool: span<read,u8>, key: span<read,u8>) -> Option<usize> {
    let hash = hash_bytes(key);
    loop (i = first_slot(hash, len(slots)), steps = usize(0)) {
        if (steps < len(slots)) {
            if (i < len(slots)) {
                let e = read(element(slots, i));
                if (e@state == u8(0)) { return Option<usize>::None; } else {
                    let live = e@state == u8(1);
                    let close = live && e@hash == hash;
                    let same = if (close) { piece_is(pool, e@key_at, e@key_len, key) } else { false };
                    if (same) { return Option<usize>::Some(i); } else {
                        continue(next_slot(i, len(slots)), steps + usize(1));
                    }
                }
            } else { return Option<usize>::None; }
        } else { return Option<usize>::None; }
    }
}

fn open_slot(slots: span<read,Entry>, hash: u32) -> Option<usize> {
    loop (i = first_slot(hash, len(slots)), steps = usize(0)) {
        if (steps < len(slots)) {
            if (i < len(slots)) {
                let e = element(slots, i);
                if (read(e@state) == u8(1)) {
                    continue(next_slot(i, len(slots)), steps + usize(1));
                } else { return Option<usize>::Some(i); }
            } else { return Option<usize>::None; }
        } else { return Option<usize>::None; }
    }
}

fn store_bytes(t: ref<write,Table>, from: span<read,u8>) -> Option<usize> {
    let pool = array_span(t@pool);
    let at = read(t@pool_used);
    if (at <= len(pool)) {
        let room = len(pool) - at;
        if (len(from) <= room) {
            store(t@pool_used, at + len(from));
            copy_elements(subspan(pool, read(t@pool_used), len(from)), from);
            Option<usize>::Some(at)
        } else { Option<usize>::None }
    } else { Option<usize>::None }
}

fn put(t: ref<write,Table>, key: span<read,u8>, val: span<read,u8>, kind: u8, line: u32) -> Put {
    match find_slot(array_span(t@slots), array_span(t@pool), key) {
        Some(i) => { put_again(t, i, val, kind, line) },
        None => { put_fresh(t, key, val, kind, line) },
    }
}

fn put_again(t: ref<write,Table>, i: usize, val: span<read,u8>, kind: u8, line: u32) -> Put {
    match store_bytes(t, val) {
        None => { Put::NoRoom },
        Some(at) => {
            let slots = array_span(t@slots);
            if (i < len(slots)) {
                let e = element(slots, i);
                store(e@val_at, at);
                store(e@val_len, len(val));
                store(e@kind, kind);
                store(e@line, line);
                let n = read(t@replaced);
                if (n < usize(1000000)) { store(t@replaced, n + usize(1)) } else { unit };
                Put::Replaced
            } else { Put::NoRoom }
        },
    }
}

fn put_fresh(t: ref<write,Table>, key: span<read,u8>, val: span<read,u8>, kind: u8, line: u32) -> Put {
    let hash = hash_bytes(key);
    let i = match open_slot(array_span(t@slots), hash) {
        None => { return Put::NoRoom; },
        Some(v) => { v },
    };
    let key_at = match store_bytes(t, key) {
        None => { return Put::NoRoom; },
        Some(v) => { v },
    };
    let val_at = match store_bytes(t, val) {
        None => { return Put::NoRoom; },
        Some(v) => { v },
    };
    let slots = array_span(t@slots);
    if (i < len(slots)) {
        store(element(slots, i), Entry {
            key_at: key_at,
            key_len: len(key),
            val_at: val_at,
            val_len: len(val),
            hash: hash,
            line: line,
            kind: kind,
            state: u8(1),
        });
        let n = read(t@live);
        if (n < len(slots)) { store(t@live, n + usize(1)) } else { unit };
        Put::Added
    } else { Put::NoRoom }
}

fn remove(t: ref<write,Table>, key: span<read,u8>) -> bool {
    let slots = array_span(t@slots);
    match find_slot(slots, array_span(t@pool), key) {
        None => { false },
        Some(i) => {
            if (i < len(slots)) {
                let e = element(slots, i);
                store(e@state, u8(2));
                let n = read(t@live);
                if (n > usize(0)) { store(t@live, n - usize(1)) } else { unit };
                let d = read(t@dead);
                if (d < len(slots)) { store(t@dead, d + usize(1)) } else { unit };
                true
            } else { false }
        },
    }
}

fn move_entry(from: ref<read,Table>, i: usize, to: ref<write,Table>) -> bool {
    let slots = array_span(from@slots);
    let pool = array_span(from@pool);
    if (i < len(slots)) {
        let e = read(element(slots, i));
        if (e@state == u8(1)) {
            let key_at = e@key_at;
            let key_len = e@key_len;
            let val_at = e@val_at;
            let val_len = e@val_len;
            if (key_at <= len(pool)) {
                if (val_at <= len(pool)) {
                    let key_room = len(pool) - key_at;
                    let val_room = len(pool) - val_at;
                    if (key_len <= key_room) {
                        if (val_len <= val_room) {
                            let done = put(
                                to,
                                subspan(pool, key_at, key_len),
                                subspan(pool, val_at, val_len),
                                e@kind,
                                e@line
                            );
                            match done {
                                Added => { true },
                                Replaced => { false },
                                NoRoom => { false },
                            }
                        } else { false }
                    } else { false }
                } else { false }
            } else { false }
        } else { true }
    } else { false }
}

fn move_all(from: ref<read,Table>, to: ref<write,Table>) -> bool {
    let n = len(array_span(from@slots));
    loop (i = usize(0)) {
        if (i < n) {
            if (move_entry(from, i, to)) { continue(i + usize(1)); } else { return false; }
        } else { return true; }
    }
}

fn rebuild(t: Table, slots: usize) -> Table {
    let bytes = loan_read(t) { |r| len(array_span(r@pool)) };
    match new_table(slots, bytes) {
        None => { t },
        Some(fresh) => {
            let moved = loan_read(t) { |from| loan_write(fresh) { |to| move_all(from, to) } };
            if (moved) {
                let old = end_table(t);
                fresh
            } else {
                let partial = end_table(fresh);
                t
            }
        },
    }
}

fn append_value(t: ref<read,Table>, key: span<read,u8>, out: ref<write,Text>) -> bool {
    let slots = array_span(t@slots);
    let pool = array_span(t@pool);
    match find_slot(slots, pool, key) {
        None => { false },
        Some(i) => {
            if (i < len(slots)) {
                let e = read(element(slots, i));
                append_piece(out, pool, e@val_at, e@val_len);
                true
            } else { false }
        },
    }
}

fn unquote(s: span<read,u8>, out: ref<write,Text>) -> bool {
    loop (i = usize(1)) {
        if (i < len(s)) {
            let x = read(element(s, i));
            if (x == u8(34)) {
                let next = i + usize(1);
                return next == len(s);
            } else {
                if (x == u8(92)) {
                    let j = i + usize(1);
                    if (j < len(s)) {
                        push(out, escape(read(element(s, j))));
                        continue(j + usize(1));
                    } else { return false; }
                } else {
                    push(out, x);
                    continue(i + usize(1));
                }
            }
        } else { return false; }
    }
}

fn escape(x: u8) -> u8 {
    if (x == u8(110)) { u8(10) } else {
        if (x == u8(116)) { u8(9) } else { x }
    }
}

fn expand(t: ref<read,Table>, s: span<read,u8>, out: ref<write,Text>) -> bool {
    loop (i = usize(0)) {
        if (i < len(s)) {
            let x = read(element(s, i));
            let next = i + usize(1);
            let opens = if (next < len(s)) { x == u8(36) && read(element(s, next)) == u8(40) } else { false };
            if (opens) {
                let from = smaller(next + usize(1), len(s));
                let stop = find_byte(s, from, u8(41));
                if (stop < len(s)) {
                    let size = if (stop >= from) { stop - from } else { usize(0) };
                    let found = if (from <= len(s)) {
                        let room = len(s) - from;
                        if (size <= room) { append_value(t, subspan(s, from, size), out) } else { false }
                    } else { false };
                    if (found) { continue(stop + usize(1)); } else { return false; }
                } else { return false; }
            } else {
                push(out, x);
                continue(next);
            }
        } else { return true; }
    }
}

fn clean_value(t: ref<read,Table>, raw: span<read,u8>, out: ref<write,Text>) -> u8 {
    clear(out);
    if (len(raw) == usize(0)) { return u8(0); } else { unit };
    let head = if (usize(0) < len(raw)) { read(element(raw, usize(0))) } else { u8(0) };
    if (head == u8(34)) {
        if (unquote(raw, out)) { return u8(3); } else { return u8(100); }
    } else { unit };
    if (is_digit(head) || head == u8(45)) {
        match read_number(raw) {
            Exact(v) => { push_number(out, v); return u8(1); },
            NotNumber => { return u8(101); },
            TooLarge => { return u8(102); },
        }
    } else { unit };
    match read_flag(raw) {
        Some(on) => {
            let yes = Array<u8,4>{u8(116), u8(114), u8(117), u8(101)};
            let no = Array<u8,5>{u8(102), u8(97), u8(108), u8(115), u8(101)};
            if (on) {
                loan_read(yes) { |r| append(out, array_span(r)) }
            } else {
                loan_read(no) { |r| append(out, array_span(r)) }
            };
            u8(2)
        },
        None => { if (expand(t, raw, out)) { u8(3) } else { u8(103) } },
    }
}

fn add_bad(r: Report, code: u8) -> Report {
    let first = r@bad == u32(0);
    Report {
        lines: r@lines,
        pairs: r@pairs,
        sections: r@sections,
        blank: r@blank,
        bad: count_more(r@bad),
        first_bad: if (first) { r@lines } else { r@first_bad },
        first_code: if (first) { code } else { r@first_code },
    }
}

fn add_line(r: Report) -> Report {
    let Report { lines, pairs, sections, blank, bad, first_bad, first_code } = r;
    Report {
        lines: count_more(lines), pairs: pairs, sections: sections, blank: blank,
        bad: bad, first_bad: first_bad, first_code: first_code,
    }
}

fn add_kind(r: Report, pairs: u32, sections: u32, blank: u32) -> Report {
    let p = if (pairs > u32(0)) { count_more(r@pairs) } else { r@pairs };
    let s = if (sections > u32(0)) { count_more(r@sections) } else { r@sections };
    let b = if (blank > u32(0)) { count_more(r@blank) } else { r@blank };
    Report {
        lines: r@lines,
        pairs: p,
        sections: s,
        blank: b,
        bad: r@bad,
        first_bad: r@first_bad,
        first_code: r@first_code,
    }
}

fn take_pair(
    t: ref<write,Table>,
    line: span<read,u8>,
    at: PairAt,
    section: ref<read,Text>,
    key: ref<write,Text>,
    val: ref<write,Text>,
    number: u32
) -> u8 {
    let PairAt { key: name, val: body } = at;
    let prefix = array_span(section@bytes);
    let size = read(section@used);
    let named = if (size <= len(prefix)) {
        make_key(key, subspan(prefix, usize(0), size), line, name)
    } else { false };
    if (not(named)) { return u8(4); } else { unit };
    let from = body@at;
    let count = body@count;
    if (from > len(line)) { return u8(4); } else { unit };
    let room = if (from <= len(line)) { len(line) - from } else { usize(0) };
    let kind = if (from <= len(line)) {
        if (count <= room) { clean_value(t, subspan(line, from, count), val) } else { u8(104) }
    } else { u8(104) };
    if (kind >= u8(100)) { return kind; } else { unit };
    if (read(val@lost) > usize(0)) { return u8(4); } else { unit };
    let keys = array_span(key@bytes);
    let vals = array_span(val@bytes);
    let key_len = read(key@used);
    let val_len = read(val@used);
    if (key_len <= len(keys)) {
        if (val_len <= len(vals)) {
            match put(t, subspan(keys, usize(0), key_len), subspan(vals, usize(0), val_len), kind, number) {
                Added => { u8(0) },
                Replaced => { u8(0) },
                NoRoom => { u8(8) },
            }
        } else { u8(4) }
    } else { u8(4) }
}

fn take_line(
    t: ref<write,Table>,
    line: span<read,u8>,
    section: ref<write,Text>,
    key: ref<write,Text>,
    val: ref<write,Text>,
    report: Report
) -> Report {
    let r = add_line(report);
    match split_line(line) {
        Blank => { add_kind(r, u32(0), u32(0), u32(1)) },
        Section(p) => {
            clear(section);
            append_piece(section, line, p@at, p@count);
            if (read(section@lost) == usize(0)) {
                add_kind(r, u32(0), u32(1), u32(0))
            } else { add_bad(r, u8(4)) }
        },
        Pair(at) => {
            let code = take_pair(t, line, at, section, key, val, r@lines);
            if (code == u8(0)) { add_kind(r, u32(1), u32(0), u32(0)) } else { add_bad(r, code) }
        },
        Wrong(code) => { add_bad(r, code) },
    }
}

fn take_all(
    t: ref<write,Table>,
    text: span<read,u8>,
    section: ref<write,Text>,
    key: ref<write,Text>,
    val: ref<write,Text>
) -> Report {
    let none = Report {
        lines: u32(0), pairs: u32(0), sections: u32(0), blank: u32(0),
        bad: u32(0), first_bad: u32(0), first_code: u8(0),
    };
    loop (at = usize(0), report = none) {
        if (at < len(text)) {
            let stop = find_byte(text, at, u8(10));
            if (stop >= at) {
                let size = stop - at;
                let room = len(text) - at;
                if (size <= room) {
                    let r = take_line(t, subspan(text, at, size), section, key, val, report);
                    if (stop < len(text)) { continue(stop + usize(1), r); } else { break r; }
                } else { break report; }
            } else { break report; }
        } else { break report; }
    }
}

fn new_text(room: usize) -> Option<Text> {
    match try_heap_array<u8>(room) {
        None => { Option<Text>::None },
        Some(b) => { Option<Text>::Some(Text { bytes: b, used: usize(0), lost: usize(0) }) },
    }
}

fn load(text: span<read,u8>) -> Option<Loaded> {
    let lines = count_lines(text);
    let slots = if (lines < usize(1000000)) { lines * usize(2) } else { usize(2000000) };
    let bytes = if (len(text) < usize(100000000)) { len(text) * usize(4) } else { usize(400000000) };
    let table = match new_table(slots, bytes) {
        None => { return Option<Loaded>::None; },
        Some(t) => { t },
    };
    let section = match new_text(usize(32)) {
        None => {
            let gone = end_table(table);
            return Option<Loaded>::None;
        },
        Some(t) => { t },
    };
    let key = match new_text(usize(64)) {
        None => {
            let gone = end_table(table);
            let used = end_text(section);
            return Option<Loaded>::None;
        },
        Some(t) => { t },
    };
    let val = match new_text(usize(128)) {
        None => {
            let gone = end_table(table);
            let used = end_text(section);
            let more = end_text(key);
            return Option<Loaded>::None;
        },
        Some(t) => { t },
    };
    let report = loan_write(table) { |t| loan_write(section) { |s| loan_write(key) { |k| loan_write(val) { |v|
        take_all(t, text, s, k, v)
    } } } };
    let a = end_text(section);
    let b = end_text(key);
    let c = end_text(val);
    let Table { slots: s, pool, pool_used, live, dead, replaced } = table;
    Option<Loaded>::Some(Loaded {
        slots: s, pool: pool, pool_used: pool_used, live: live, replaced: replaced, report: report,
    })
}

fn table_of(l: Loaded) -> Table {
    let Loaded { slots, pool, pool_used, live, replaced, report } = l;
    Table { slots: slots, pool: pool, pool_used: pool_used, live: live, dead: usize(0), replaced: replaced }
}

fn number_of(t: ref<read,Table>, key: span<read,u8>) -> Option<i64> {
    let slots = array_span(t@slots);
    let pool = array_span(t@pool);
    match find_slot(slots, pool, key) {
        None => { Option<i64>::None },
        Some(i) => {
            if (i < len(slots)) {
                let e = read(element(slots, i));
                let at = e@val_at;
                let count = e@val_len;
                if (e@kind == u8(1)) {
                    if (at <= len(pool)) {
                        let room = len(pool) - at;
                        if (count <= room) {
                            match read_number(subspan(pool, at, count)) {
                                Exact(v) => { Option<i64>::Some(v) },
                                NotNumber => { Option<i64>::None },
                                TooLarge => { Option<i64>::None },
                            }
                        } else { Option<i64>::None }
                    } else { Option<i64>::None }
                } else { Option<i64>::None }
            } else { Option<i64>::None }
        },
    }
}

fn kind_of(t: ref<read,Table>, key: span<read,u8>) -> u8 {
    let slots = array_span(t@slots);
    match find_slot(slots, array_span(t@pool), key) {
        None => { u8(255) },
        Some(i) => { if (i < len(slots)) { let e = element(slots, i); read(e@kind) } else { u8(254) } },
    }
}

fn flag_of(t: ref<read,Table>, key: span<read,u8>, out: ref<write,Text>) -> Option<bool> {
    clear(out);
    if (kind_of(t, key) == u8(2)) {
        if (append_value(t, key, out)) {
            Option<bool>::Some(read(out@used) == usize(4))
        } else { Option<bool>::None }
    } else { Option<bool>::None }
}

fn check(t: ref<read,Table>, out: ref<write,Text>) -> Checked {
    let width_key = Array<u8,5>{u8(119), u8(105), u8(100), u8(116), u8(104)};
    let height_key = Array<u8,6>{u8(104), u8(101), u8(105), u8(103), u8(104), u8(116)};
    let port_key = Array<u8,8>{u8(110), u8(101), u8(116), u8(46), u8(112), u8(111), u8(114), u8(116)};
    let retry_key = Array<u8,9>{u8(110), u8(101), u8(116), u8(46), u8(114), u8(101), u8(116), u8(114), u8(121)};
    let limit_key = Array<u8,9>{u8(110), u8(101), u8(116), u8(46), u8(108), u8(105), u8(109), u8(105), u8(116)};
    let width = match loan_read(width_key) { |k| number_of(t, array_span(k)) } {
        None => { return Checked::Missing(u8(1)); },
        Some(v) => { v },
    };
    if (width < i64(1) || width > i64(10000)) { return Checked::OutOfRange(u8(1)); } else { unit };
    let height = match loan_read(height_key) { |k| number_of(t, array_span(k)) } {
        None => { return Checked::Missing(u8(2)); },
        Some(v) => { v },
    };
    if (height < i64(1) || height > i64(10000)) { return Checked::OutOfRange(u8(2)); } else { unit };
    let port = match loan_read(port_key) { |k| number_of(t, array_span(k)) } {
        None => { i64(80) },
        Some(v) => { v },
    };
    if (port < i64(1) || port > i64(65535)) { return Checked::OutOfRange(u8(3)); } else { unit };
    let retry = match loan_read(retry_key) { |k| flag_of(t, array_span(k), out) } {
        None => { false },
        Some(v) => { v },
    };
    let limit = match loan_read(limit_key) { |k| number_of(t, array_span(k)) } {
        None => { i64(0) },
        Some(v) => { v },
    };
    Checked::Good(Settings {
        width: u32(width),
        height: u32(height),
        port: u16(port),
        retry: retry,
        limit: limit,
    })
}

fn entry_before(pool: span<read,u8>, a: Entry, b: Entry) -> bool {
    let a_at = a@key_at;
    let a_len = a@key_len;
    let b_at = b@key_at;
    let b_len = b@key_len;
    if (a_at <= len(pool)) {
        if (b_at <= len(pool)) {
            let a_room = len(pool) - a_at;
            let b_room = len(pool) - b_at;
            if (a_len <= a_room) {
                if (b_len <= b_room) {
                    before(subspan(pool, a_at, a_len), subspan(pool, b_at, b_len))
                } else { false }
            } else { false }
        } else { false }
    } else { false }
}

fn gather(slots: span<read,Entry>, order: span<write,usize>) -> usize {
    loop (i = usize(0), n = usize(0)) {
        if (i < len(slots)) {
            let e = element(slots, i);
            if (read(e@state) == u8(1)) {
                if (n < len(order)) {
                    store(element(order, n), i);
                    continue(i + usize(1), n + usize(1));
                } else { break n; }
            } else { continue(i + usize(1), n); }
        } else { break n; }
    }
}

fn sink(slots: span<read,Entry>, pool: span<read,u8>, order: span<write,usize>, from: usize) -> unit {
    loop (j = from) {
        if (j > usize(0)) {
            let i = j - usize(1);
            if (j < len(order)) {
                let hi = read(element(order, j));
                let lo = read(element(order, i));
                if (hi < len(slots)) {
                    if (lo < len(slots)) {
                        if (entry_before(pool, read(element(slots, hi)), read(element(slots, lo)))) {
                            swap(element(order, i), element(order, j));
                            continue(i);
                        } else { break unit; }
                    } else { break unit; }
                } else { break unit; }
            } else { break unit; }
        } else { break unit; }
    }
}

fn sort_order(slots: span<read,Entry>, pool: span<read,u8>, order: span<write,usize>) -> unit {
    loop (i = usize(1)) {
        if (i < len(order)) {
            sink(slots, pool, order, i);
            continue(i + usize(1));
        } else { break unit; }
    }
}

fn write_entry(e: Entry, pool: span<read,u8>, out: ref<write,Text>) -> unit {
    append_piece(out, pool, e@key_at, e@key_len);
    push(out, u8(61));
    append_piece(out, pool, e@val_at, e@val_len);
    push(out, u8(10))
}

fn write_all(t: ref<read,Table>, order: span<read,usize>, out: ref<write,Text>) -> unit {
    let slots = array_span(t@slots);
    let pool = array_span(t@pool);
    loop (i = usize(0)) {
        if (i < len(order)) {
            let k = read(element(order, i));
            if (k < len(slots)) { write_entry(read(element(slots, k)), pool, out) } else { unit };
            continue(i + usize(1));
        } else { break unit; }
    }
}

fn dump(t: ref<read,Table>, room: usize) -> Option<Text> {
    let order = match try_heap_array<usize>(read(t@live)) {
        None => { return Option<Text>::None; },
        Some(v) => { v },
    };
    let out = match new_text(room) {
        None => { release_heap(order); return Option<Text>::None; },
        Some(v) => { v },
    };
    loan_write(order) { |o|
        let all = array_span(o);
        let slots = array_span(t@slots);
        let n = gather(slots, all);
        if (n <= len(all)) {
            let used = subspan(all, usize(0), n);
            sort_order(slots, array_span(t@pool), used);
            loan_write(out) { |w| write_all(t, used, w) }
        } else { unit }
    };
    release_heap(order);
    Option<Text>::Some(out)
}

fn test_first(text: span<read,u8>, want: span<read,u8>) -> u32 {
    let loaded = match load(text) {
        None => { return u32(1); },
        Some(l) => { l },
    };
    let r = loan_read(loaded) { |l| read(l@report) };
    let table = table_of(loaded);
    let live = table@live;
    let replaced = table@replaced;
    let good = r@lines == u32(16) && r@pairs == u32(9) && r@sections == u32(2) && r@blank == u32(2) && r@bad == u32(3);
    let where = r@first_bad == u32(14) && r@first_code == u8(2) && live == usize(8) && replaced == usize(1);
    let shown = match loan_read(table) { |t| dump(t, usize(200)) } {
        None => { let n = end_table(table); return u32(2); },
        Some(s) => { s },
    };
    let same = loan_read(shown) { |s| text_is(s, want) };
    let size = end_text(shown);
    let end = end_table(table);
    if (not(good)) { return u32(3); } else { unit };
    if (not(where)) { return u32(4); } else { unit };
    if (not(same)) { return u32(5); } else { unit };
    if (size == usize(125)) { u32(0) } else { u32(6) }
}

fn test_again(text: span<read,u8>) -> u32 {
    let table = match load(text) {
        None => { return u32(1); },
        Some(l) => { table_of(l) },
    };
    let shown = match loan_read(table) { |t| dump(t, usize(200)) } {
        None => { let n = end_table(table); return u32(2); },
        Some(s) => { s },
    };
    let same = loan_read(shown) { |s| text_is(s, text) };
    let size = end_text(shown);
    let live = end_table(table);
    if (same) { if (live == usize(8)) { u32(0) } else { u32(3) } } else { u32(4) }
}

fn area(s: Settings) -> u32 {
    let w = s@width;
    let h = s@height;
    if (w <= u32(10000)) { if (h <= u32(10000)) { w * h } else { u32(0) } } else { u32(0) }
}

fn test_settings(text: span<read,u8>, drop: span<read,u8>) -> i64 {
    let table = match load(text) {
        None => { return i64(1); },
        Some(l) => { table_of(l) },
    };
    let room = match new_text(usize(16)) {
        None => { let n = end_table(table); return i64(2); },
        Some(v) => { v },
    };
    let one = loan_read(table) { |t| loan_write(room) { |o| check(t, o) } };
    let gone = loan_write(table) { |t| remove(t, drop) };
    let missing = loan_write(table) { |t| remove(t, drop) };
    let small = rebuild(table, usize(11));
    let two = loan_read(small) { |t| loan_write(room) { |o| check(t, o) } };
    let slots = loan_read(small) { |t| len(array_span(t@slots)) };
    let used = end_text(room);
    let live = end_table(small);
    if (not(gone)) { return i64(3); } else { unit };
    if (missing) { return i64(4); } else { unit };
    if (slots != usize(11) || live != usize(7)) { return i64(5); } else { unit };
    let first = match one {
        Good(s) => { s },
        Missing(k) => { return i64(6); },
        OutOfRange(k) => { return i64(7); },
    };
    let second = match two {
        Good(s) => { s },
        Missing(k) => { return i64(8); },
        OutOfRange(k) => { return i64(9); },
    };
    if (first@port != u16(9090) || second@port != u16(80)) { return i64(10); } else { unit };
    if (first@retry) { unit } else { return i64(11); };
    let limit = second@limit;
    let size = i64(area(first));
    if (limit < i64(0)) { if (limit > i64(-1000)) { size + limit } else { i64(12) } } else { i64(13) }
}

fn test_full() -> u8 {
    let table = match new_table(usize(2), usize(7)) {
        None => { return u8(1); },
        Some(t) => { t },
    };
    let a = Array<u8,1>{u8(97)};
    let b = Array<u8,2>{u8(98), u8(98)};
    let c = Array<u8,1>{u8(99)};
    let codes = loan_read(a) { |x| loan_read(b) { |y| loan_read(c) { |z| loan_write(table) { |t|
        let p = put_code(put(t, array_span(x), array_span(z), u8(3), u32(1)));
        let q = put_code(put(t, array_span(y), array_span(y), u8(3), u32(2)));
        let r = put_code(put(t, array_span(x), array_span(z), u8(3), u32(3)));
        let s = put_code(put(t, array_span(z), array_span(z), u8(3), u32(4)));
        let high = p * u8(27);
        let mid = q * u8(9);
        let low = r * u8(3);
        let top = high + mid;
        let rest = low + s;
        top + rest
    } } } };
    let live = end_table(table);
    if (live == usize(2)) { codes } else { u8(200) }
}

fn put_code(p: Put) -> u8 {
    match p {
        Added => { u8(0) },
        Replaced => { u8(1) },
        NoRoom => { u8(2) },
    }
}

fn main() -> unit {
    let source = Array<u8,198>{
        u8(35), u8(32), u8(115), u8(97), u8(109), u8(112), u8(108), u8(101), u8(10), u8(119), u8(105), u8(100), u8(116), u8(104),
        u8(32), u8(61), u8(32), u8(54), u8(52), u8(48), u8(10), u8(104), u8(101), u8(105), u8(103), u8(104), u8(116), u8(61),
        u8(52), u8(56), u8(48), u8(10), u8(10), u8(91), u8(110), u8(101), u8(116), u8(93), u8(10), u8(112), u8(111), u8(114),
        u8(116), u8(32), u8(61), u8(32), u8(56), u8(95), u8(48), u8(56), u8(48), u8(10), u8(104), u8(111), u8(115), u8(116),
        u8(32), u8(61), u8(32), u8(34), u8(100), u8(98), u8(32), u8(92), u8(34), u8(111), u8(110), u8(101), u8(92), u8(34),
        u8(34), u8(10), u8(114), u8(101), u8(116), u8(114), u8(121), u8(32), u8(61), u8(32), u8(79), u8(110), u8(10), u8(108),
        u8(105), u8(109), u8(105), u8(116), u8(32), u8(61), u8(32), u8(45), u8(50), u8(53), u8(32), u8(32), u8(10), u8(112),
        u8(111), u8(114), u8(116), u8(32), u8(61), u8(32), u8(57), u8(48), u8(57), u8(48), u8(10), u8(91), u8(112), u8(97),
        u8(116), u8(104), u8(93), u8(10), u8(114), u8(111), u8(111), u8(116), u8(32), u8(61), u8(32), u8(47), u8(115), u8(114),
        u8(118), u8(47), u8(97), u8(112), u8(112), u8(10), u8(100), u8(97), u8(116), u8(97), u8(32), u8(61), u8(32), u8(36),
        u8(40), u8(112), u8(97), u8(116), u8(104), u8(46), u8(114), u8(111), u8(111), u8(116), u8(41), u8(47), u8(100), u8(97),
        u8(116), u8(97), u8(10), u8(98), u8(97), u8(100), u8(32), u8(108), u8(105), u8(110), u8(101), u8(10), u8(61), u8(32),
        u8(53), u8(10), u8(104), u8(117), u8(103), u8(101), u8(32), u8(61), u8(32), u8(57), u8(57), u8(57), u8(57), u8(57),
        u8(57), u8(57), u8(57), u8(57), u8(57), u8(57), u8(57), u8(57), u8(57), u8(57), u8(57), u8(57), u8(57), u8(57),
        u8(57), u8(10)
    };
    let sorted = Array<u8,125>{
        u8(104), u8(101), u8(105), u8(103), u8(104), u8(116), u8(61), u8(52), u8(56), u8(48), u8(10), u8(110), u8(101), u8(116),
        u8(46), u8(104), u8(111), u8(115), u8(116), u8(61), u8(100), u8(98), u8(32), u8(34), u8(111), u8(110), u8(101), u8(34),
        u8(10), u8(110), u8(101), u8(116), u8(46), u8(108), u8(105), u8(109), u8(105), u8(116), u8(61), u8(45), u8(50), u8(53),
        u8(10), u8(110), u8(101), u8(116), u8(46), u8(112), u8(111), u8(114), u8(116), u8(61), u8(57), u8(48), u8(57), u8(48),
        u8(10), u8(110), u8(101), u8(116), u8(46), u8(114), u8(101), u8(116), u8(114), u8(121), u8(61), u8(116), u8(114), u8(117),
        u8(101), u8(10), u8(112), u8(97), u8(116), u8(104), u8(46), u8(100), u8(97), u8(116), u8(97), u8(61), u8(47), u8(115),
        u8(114), u8(118), u8(47), u8(97), u8(112), u8(112), u8(47), u8(100), u8(97), u8(116), u8(97), u8(10), u8(112), u8(97),
        u8(116), u8(104), u8(46), u8(114), u8(111), u8(111), u8(116), u8(61), u8(47), u8(115), u8(114), u8(118), u8(47), u8(97),
        u8(112), u8(112), u8(10), u8(119), u8(105), u8(100), u8(116), u8(104), u8(61), u8(54), u8(52), u8(48), u8(10)
    };
    let port = Array<u8,8>{u8(110), u8(101), u8(116), u8(46), u8(112), u8(111), u8(114), u8(116)};
    let a = loan_read(source) { |s| loan_read(sorted) { |w| test_first(array_span(s), array_span(w)) } };
    assert(a == u32(0));
    let b = loan_read(sorted) { |w| test_again(array_span(w)) };
    assert(b == u32(0));
    let c = loan_read(source) { |s| loan_read(port) { |p| test_settings(array_span(s), array_span(p)) } };
    assert(c == i64(307175));
    let d = test_full();
    assert(d == u8(5));
}
