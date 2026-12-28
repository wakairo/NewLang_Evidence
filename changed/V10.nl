struct Slot {
    used: bool,
    hash: u32,
    path_start: usize,
    path_count: usize,
    hits: u64,
    bytes: u64
}

struct Table {
    slots: HeapArray<Slot>,
    paths: usize,
    other_hits: u64,
    other_bytes: u64
}

struct Totals {
    lines: u64,
    broken: u64,
    informational: u64,
    success: u64,
    redirect: u64,
    client_error: u64,
    server_error: u64
}

struct Request {
    path_start: usize,
    path_count: usize,
    status: u32,
    bytes: u64
}

struct Row {
    path_start: usize,
    path_count: usize,
    hits: u64,
    bytes: u64
}

struct Word {
    start: usize,
    count: usize
}

sum Place {
    Known(usize),
    Free(usize),
    Full,
}

fn open_table(size: usize) -> Option<Table> {
    match try_heap_array<Slot>(size) {
        None => { Option<Table>::None },
        Some(slots) => {
            Option<Table>::Some(Table {
                slots: slots,
                paths: usize(0),
                other_hits: u64(0),
                other_bytes: u64(0)
            })
        },
    }
}

fn close_table(table: Table) -> unit {
    let Table { slots, paths, other_hits, other_bytes } = table;
    release_heap(slots)
}

fn plus(a: u64, b: u64) -> u64 {
    let largest = u64(18446744073709551615);
    if (a <= largest - b) { a + b } else { largest }
}

fn hash_of(text: span<read,u8>) -> u32 {
    let hash = loop (i = usize(0), h = m32(5381)) {
        if (i < len(text)) {
            let c = usize(read(element(text, i)));
            continue(i + usize(1), h * m32(33) + m32(c));
        } else {
            break h;
        }
    };
    u32(usize(hash))
}

fn same_text(a: span<read,u8>, b: span<read,u8>) -> bool {
    if (len(a) != len(b)) {
        return false;
    } else {
    };
    loop (i = usize(0)) {
        if (i < len(a) && i < len(b)) {
            if (read(element(a, i)) == read(element(b, i))) {
                continue(i + usize(1));
            } else {
                return false;
            }
        } else {
            return true;
        }
    }
}

fn path_is(text: span<read,u8>, slot: Slot, path: span<read,u8>) -> bool {
    let start = slot@path_start;
    let size = slot@path_count;
    if (start <= len(text) && size <= len(text) - start) {
        same_text(subspan(text, start, size), path)
    } else {
        false
    }
}

fn find_place(slots: span<read,Slot>, text: span<read,u8>, path: span<read,u8>, hash: u32) -> Place {
    if (len(slots) == usize(0)) {
        return Place::Full;
    } else {
    };
    let first = usize(hash) % len(slots);
    loop (at = first, tried = usize(0)) {
        if (tried >= len(slots) || at >= len(slots)) {
            return Place::Full;
        } else {
        };
        let slot = read(element(slots, at));
        if (!slot@used) {
            return Place::Free(at);
        } else {
        };
        if (slot@hash == hash && path_is(text, slot, path)) {
            return Place::Known(at);
        } else {
        };
        let next = at + usize(1);
        continue(if (next < len(slots)) { next } else { usize(0) }, tried + usize(1));
    }
}

fn count_other(table: ref<write,Table>, bytes: u64) -> unit {
    store(table@other_hits, plus(read(table@other_hits), u64(1)));
    store(table@other_bytes, plus(read(table@other_bytes), bytes));
}

fn move_slots(from: span<read,Slot>, to: span<write,Slot>) -> bool {
    loop (i = usize(0)) {
        if (i >= len(from)) {
            return true;
        } else {
        };
        let slot = read(element(from, i));
        if (slot@used) {
            match free_place(to, slot@hash) {
                None => { return false; },
                Some(at) => {
                    if (at < len(to)) {
                        store(element(to, at), slot);
                    } else {
                        return false;
                    };
                },
            };
        } else {
        };
        continue(i + usize(1));
    }
}

fn free_place(slots: span<read,Slot>, hash: u32) -> Option<usize> {
    if (len(slots) == usize(0)) {
        return Option<usize>::None;
    } else {
    };
    loop (at = usize(hash) % len(slots), tried = usize(0)) {
        if (tried >= len(slots) || at >= len(slots)) {
            return Option<usize>::None;
        } else {
        };
        let slot = read(element(slots, at));
        if (!slot@used) {
            return Option<usize>::Some(at);
        } else {
        };
        let next = at + usize(1);
        continue(if (next < len(slots)) { next } else { usize(0) }, tried + usize(1));
    }
}

fn is_crowded(paths: usize, size: usize) -> bool {
    if (paths < usize(1000000000) && size <= usize(1000000000)) {
        {paths + usize(1)} * usize(4) > size * usize(3)
    } else {
        false
    }
}

fn grow_if_crowded(table: ref<write,Table>) -> unit {
    let size = len(array_span(table@slots));
    if (size > usize(1000000000) || !is_crowded(read(table@paths), size)) {
        return unit;
    } else {
    };
    let new_size = if (size == usize(0)) { usize(4) } else { size * usize(2) };
    match try_heap_array<Slot>(new_size) {
        None => { unit },
        Some(larger) => {
            let moved = loan_write(larger) { |w| move_slots(array_span(table@slots), array_span(w)) };
            if (moved) {
                release_heap(replace(table@slots, larger));
            } else {
                release_heap(larger);
            };
        },
    }
}

fn add_path(table: ref<write,Table>, hash: u32, request: Request) -> unit {
    grow_if_crowded(table);
    let slots = array_span(table@slots);
    let paths = read(table@paths);
    match free_place(slots, hash) {
        None => { count_other(table, request@bytes) },
        Some(at) => {
            if (at < len(slots) && paths < len(slots)) {
                store(element(slots, at), Slot {
                    used: true,
                    hash: hash,
                    path_start: request@path_start,
                    path_count: request@path_count,
                    hits: u64(1),
                    bytes: request@bytes
                });
                store(table@paths, paths + usize(1));
            } else {
                count_other(table, request@bytes);
            };
        },
    }
}

fn count_known(table: ref<write,Table>, at: usize, bytes: u64) -> unit {
    let slots = array_span(table@slots);
    if (at < len(slots)) {
        let slot = element(slots, at);
        store(slot@hits, plus(read(slot@hits), u64(1)));
        store(slot@bytes, plus(read(slot@bytes), bytes));
    } else {
    };
}

fn count_path(table: ref<write,Table>, text: span<read,u8>, request: Request) -> unit {
    let start = request@path_start;
    let size = request@path_count;
    if (start > len(text)) {
        return unit;
    } else {
    };
    if (size > len(text) - start) {
        return unit;
    } else {
    };
    let path = subspan(text, start, size);
    let hash = hash_of(path);
    match find_place(array_span(table@slots), text, path, hash) {
        Known(at) => { count_known(table, at, request@bytes) },
        Free(_) => { add_path(table, hash, request) },
        Full => { add_path(table, hash, request) },
    }
}

fn next_word(line: span<read,u8>, from: usize) -> Option<Word> {
    let start = loop (i = from) {
        if (i >= len(line)) {
            return Option<Word>::None;
        } else {
        };
        if (read(element(line, i)) == u8(32)) {
            continue(i + usize(1));
        } else {
            break i;
        }
    };
    loop (i = start) {
        if (i < len(line)) {
            if (read(element(line, i)) != u8(32)) {
                continue(i + usize(1));
            } else {
            };
        } else {
        };
        if (i >= start) {
            return Option<Word>::Some(Word { start: start, count: i - start });
        } else {
            return Option<Word>::None;
        }
    }
}

fn number(text: span<read,u8>) -> Option<u64> {
    if (len(text) == usize(0) || len(text) > usize(18)) {
        return Option<u64>::None;
    } else {
    };
    loop (i = usize(0), value = u64(0)) {
        if (i < len(text)) {
            let c = read(element(text, i));
            if (c < u8(48) || c > u8(57) || value > u64(100000000000000000)) {
                return Option<u64>::None;
            } else {
                continue(i + usize(1), value * u64(10) + u64(c - u8(48)));
            }
        } else {
            return Option<u64>::Some(value);
        }
    }
}

fn word_number(line: span<read,u8>, word: Word) -> Option<u64> {
    if (word@start > len(line)) {
        return Option<u64>::None;
    } else {
    };
    if (word@count > len(line) - word@start) {
        return Option<u64>::None;
    } else {
    };
    number(subspan(line, word@start, word@count))
}

fn word_after(line: span<read,u8>, word: Word) -> Option<Word> {
    if (word@start > len(line)) {
        return Option<Word>::None;
    } else {
    };
    if (word@count > len(line) - word@start) {
        return Option<Word>::None;
    } else {
    };
    next_word(line, word@start + word@count)
}

fn parse_request(line: span<read,u8>, line_start: usize) -> Option<Request> {
    let address = match next_word(line, usize(0)) {
        None => { return Option<Request>::None; },
        Some(w) => { w },
    };
    let method = match word_after(line, address) {
        None => { return Option<Request>::None; },
        Some(w) => { w },
    };
    let path = match word_after(line, method) {
        None => { return Option<Request>::None; },
        Some(w) => { w },
    };
    let status_word = match word_after(line, path) {
        None => { return Option<Request>::None; },
        Some(w) => { w },
    };
    let bytes_word = match word_after(line, status_word) {
        None => { return Option<Request>::None; },
        Some(w) => { w },
    };
    let status = match word_number(line, status_word) {
        None => { return Option<Request>::None; },
        Some(n) => { n },
    };
    if (status < u64(100) || status > u64(599)) {
        return Option<Request>::None;
    } else {
    };
    let bytes = match word_number(line, bytes_word) {
        None => { return Option<Request>::None; },
        Some(n) => { n },
    };
    if (path@start > usize(18446744073709551615) - line_start) {
        return Option<Request>::None;
    } else {
    };
    Option<Request>::Some(Request {
        path_start: line_start + path@start,
        path_count: path@count,
        status: u32(status),
        bytes: bytes
    })
}

fn raise(counter: ref<write,u64>) -> unit {
    store(counter, plus(read(counter), u64(1)))
}

fn count_status(totals: ref<write,Totals>, status: u32) -> unit {
    let kind = status / u32(100);
    if (kind == u32(1)) { return raise(totals@informational); } else { };
    if (kind == u32(2)) { return raise(totals@success); } else { };
    if (kind == u32(3)) { return raise(totals@redirect); } else { };
    if (kind == u32(4)) { return raise(totals@client_error); } else { };
    raise(totals@server_error)
}

fn count_line(
    table: ref<write,Table>,
    totals: ref<write,Totals>,
    text: span<read,u8>,
    start: usize,
    end: usize
) -> unit {
    if (start > end || end > len(text)) {
        return unit;
    } else {
    };
    raise(totals@lines);
    match parse_request(subspan(text, start, end - start), start) {
        None => { raise(totals@broken) },
        Some(request) => {
            count_status(totals, request@status);
            count_path(table, text, request)
        },
    }
}

fn read_log(table: ref<write,Table>, totals: ref<write,Totals>, text: span<read,u8>) -> unit {
    loop (start = usize(0), i = usize(0)) {
        if (i < len(text)) {
            if (read(element(text, i)) == u8(10)) {
                count_line(table, totals, text, start, i);
                continue(i + usize(1), i + usize(1));
            } else {
                continue(start, i + usize(1));
            }
        } else {
            if (start < i) {
                count_line(table, totals, text, start, i);
            } else {
            };
            break unit;
        }
    }
}

fn ranks_before(a: Row, b: Row) -> bool {
    a@hits > b@hits || a@hits == b@hits && a@bytes > b@bytes
}

fn insert_row(rows: span<write,Row>, used: usize, row: Row) -> usize {
    let last = if (used < len(rows)) { used } else { len(rows) };
    loop (at = usize(0), carried = row) {
        if (at < last && at < len(rows)) {
            let here = element(rows, at);
            if (ranks_before(carried, read(here))) {
                let pushed = replace(here, carried);
                continue(at + usize(1), pushed);
            } else {
                continue(at + usize(1), carried);
            }
        } else {
            if (at < len(rows)) {
                store(element(rows, at), carried);
                return at + usize(1);
            } else {
                return at;
            }
        }
    }
}

fn top_paths(table: ref<read,Table>, rows: span<write,Row>) -> usize {
    let slots = array_span(table@slots);
    loop (i = usize(0), used = usize(0)) {
        if (i < len(slots)) {
            let slot = read(element(slots, i));
            if (slot@used) {
                let row = Row {
                    path_start: slot@path_start,
                    path_count: slot@path_count,
                    hits: slot@hits,
                    bytes: slot@bytes
                };
                continue(i + usize(1), insert_row(rows, used, row));
            } else {
                continue(i + usize(1), used);
            }
        } else {
            return used;
        }
    }
}

fn log_text() -> Array<u8,389> {
    Array<u8,389>{
        u8(49), u8(48), u8(46), u8(48), u8(46), u8(48), u8(46), u8(49), u8(32), u8(71), u8(69), u8(84),
        u8(32), u8(47), u8(105), u8(110), u8(100), u8(101), u8(120), u8(32), u8(50), u8(48), u8(48), u8(32),
        u8(49), u8(50), u8(48), u8(48), u8(10), u8(49), u8(48), u8(46), u8(48), u8(46), u8(48), u8(46),
        u8(50), u8(32), u8(71), u8(69), u8(84), u8(32), u8(47), u8(97), u8(98), u8(111), u8(117), u8(116),
        u8(32), u8(50), u8(48), u8(48), u8(32), u8(56), u8(48), u8(48), u8(10), u8(49), u8(48), u8(46),
        u8(48), u8(46), u8(48), u8(46), u8(49), u8(32), u8(71), u8(69), u8(84), u8(32), u8(47), u8(105),
        u8(110), u8(100), u8(101), u8(120), u8(32), u8(51), u8(48), u8(52), u8(32), u8(48), u8(10), u8(49),
        u8(48), u8(46), u8(48), u8(46), u8(48), u8(46), u8(51), u8(32), u8(80), u8(79), u8(83), u8(84),
        u8(32), u8(47), u8(108), u8(111), u8(103), u8(105), u8(110), u8(32), u8(51), u8(48), u8(50), u8(32),
        u8(54), u8(52), u8(10), u8(49), u8(48), u8(46), u8(48), u8(46), u8(48), u8(46), u8(51), u8(32),
        u8(71), u8(69), u8(84), u8(32), u8(47), u8(105), u8(110), u8(100), u8(101), u8(120), u8(32), u8(50),
        u8(48), u8(48), u8(32), u8(49), u8(50), u8(48), u8(48), u8(10), u8(98), u8(114), u8(111), u8(107),
        u8(101), u8(110), u8(32), u8(108), u8(105), u8(110), u8(101), u8(10), u8(49), u8(48), u8(46), u8(48),
        u8(46), u8(48), u8(46), u8(52), u8(32), u8(71), u8(69), u8(84), u8(32), u8(47), u8(109), u8(105),
        u8(115), u8(115), u8(105), u8(110), u8(103), u8(32), u8(52), u8(48), u8(52), u8(32), u8(49), u8(50),
        u8(48), u8(10), u8(49), u8(48), u8(46), u8(48), u8(46), u8(48), u8(46), u8(50), u8(32), u8(71),
        u8(69), u8(84), u8(32), u8(47), u8(97), u8(98), u8(111), u8(117), u8(116), u8(32), u8(50), u8(48),
        u8(48), u8(32), u8(56), u8(48), u8(48), u8(10), u8(49), u8(48), u8(46), u8(48), u8(46), u8(48),
        u8(46), u8(53), u8(32), u8(71), u8(69), u8(84), u8(32), u8(47), u8(105), u8(110), u8(100), u8(101),
        u8(120), u8(32), u8(53), u8(48), u8(48), u8(32), u8(55), u8(55), u8(10), u8(49), u8(48), u8(46),
        u8(48), u8(46), u8(48), u8(46), u8(53), u8(32), u8(71), u8(69), u8(84), u8(32), u8(47), u8(105),
        u8(109), u8(103), u8(47), u8(97), u8(46), u8(112), u8(110), u8(103), u8(32), u8(50), u8(48), u8(48),
        u8(32), u8(53), u8(48), u8(48), u8(48), u8(10), u8(49), u8(48), u8(46), u8(48), u8(46), u8(48),
        u8(46), u8(53), u8(32), u8(32), u8(71), u8(69), u8(84), u8(32), u8(32), u8(47), u8(105), u8(109),
        u8(103), u8(47), u8(98), u8(46), u8(112), u8(110), u8(103), u8(32), u8(32), u8(50), u8(48), u8(48),
        u8(32), u8(32), u8(55), u8(48), u8(48), u8(48), u8(10), u8(49), u8(48), u8(46), u8(48), u8(46),
        u8(48), u8(46), u8(54), u8(32), u8(71), u8(69), u8(84), u8(32), u8(47), u8(105), u8(110), u8(100),
        u8(101), u8(120), u8(32), u8(55), u8(48), u8(48), u8(32), u8(49), u8(10), u8(49), u8(48), u8(46),
        u8(48), u8(46), u8(48), u8(46), u8(54), u8(32), u8(71), u8(69), u8(84), u8(32), u8(47), u8(108),
        u8(111), u8(103), u8(105), u8(110), u8(32), u8(50), u8(48), u8(48), u8(32), u8(120), u8(10), u8(10),
        u8(49), u8(48), u8(46), u8(48), u8(46), u8(48), u8(46), u8(55), u8(32), u8(71), u8(69), u8(84),
        u8(32), u8(47), u8(105), u8(109), u8(103), u8(47), u8(98), u8(46), u8(112), u8(110), u8(103), u8(32),
        u8(49), u8(48), u8(48), u8(32), u8(48)
    }
}
fn path_index() -> Array<u8,6> {
    Array<u8,6>{
        u8(47), u8(105), u8(110), u8(100), u8(101), u8(120)
    }
}
fn path_image() -> Array<u8,10> {
    Array<u8,10>{
        u8(47), u8(105), u8(109), u8(103), u8(47), u8(98), u8(46), u8(112), u8(110), u8(103)
    }
}
fn path_about() -> Array<u8,6> {
    Array<u8,6>{
        u8(47), u8(97), u8(98), u8(111), u8(117), u8(116)
    }
}

fn check_totals(totals: Totals) -> unit {
    assert(totals@lines == u64(15));
    assert(totals@broken == u64(4));
    assert(totals@informational == u64(1));
    assert(totals@success == u64(6));
    assert(totals@redirect == u64(2));
    assert(totals@client_error == u64(1));
    assert(totals@server_error == u64(1));
}

fn row_is(text: span<read,u8>, row: Row, path: span<read,u8>) -> bool {
    if (row@path_start > len(text)) {
        return false;
    } else {
    };
    if (row@path_count > len(text) - row@path_start) {
        return false;
    } else {
    };
    same_text(subspan(text, row@path_start, row@path_count), path)
}

fn check_top(table: ref<read,Table>, text: span<read,u8>) -> unit {
    let blank = Row { path_start: usize(0), path_count: usize(0), hits: u64(0), bytes: u64(0) };
    let best = Array<Row,3>{blank, blank, blank};
    let used = loan_write(best) { |w| top_paths(table, array_span(w)) };
    assert(used == usize(3));
    let index = path_index();
    let image = path_image();
    let about = path_about();
    loan_read(best) { |b|
        let rows = array_span(b);
        let first = read(element(rows, usize(0)));
        assert(first@hits == u64(4));
        assert(first@bytes == u64(2477));
        let first_is_index = loan_read(index) { |r| row_is(text, first, array_span(r)) };
        assert(first_is_index);
        let second = read(element(rows, usize(1)));
        assert(second@hits == u64(2));
        assert(second@bytes == u64(7000));
        let second_is_image = loan_read(image) { |r| row_is(text, second, array_span(r)) };
        assert(second_is_image);
        let third = read(element(rows, usize(2)));
        assert(third@hits == u64(2));
        assert(third@bytes == u64(1600));
        let third_is_about = loan_read(about) { |r| row_is(text, third, array_span(r)) };
        assert(third_is_about);
    }
}

fn blank_totals() -> Totals {
    Totals {
        lines: u64(0),
        broken: u64(0),
        informational: u64(0),
        success: u64(0),
        redirect: u64(0),
        client_error: u64(0),
        server_error: u64(0)
    }
}

fn check_large(text: span<read,u8>) -> unit {
    match open_table(usize(16)) {
        None => { unit },
        Some(table) => {
            let totals = blank_totals();
            loan_write(table) { |t|
                loan_write(totals) { |s| read_log(t, s, text) }
            };
            check_totals(totals);
            assert(table@paths == usize(6));
            assert(table@other_hits == u64(0));
            loan_read(table) { |t| check_top(t, text) };
            close_table(table)
        },
    }
}

fn check_small(text: span<read,u8>) -> unit {
    match open_table(usize(2)) {
        None => { unit },
        Some(table) => {
            let totals = blank_totals();
            loan_write(table) { |t|
                loan_write(totals) { |s| read_log(t, s, text) }
            };
            check_totals(totals);
            assert(table@paths == usize(6));
            assert(table@other_hits == u64(0));
            let size = loan_read(table@slots) { |s| len(array_span(s)) };
            assert(size == usize(8));
            loan_read(table) { |t| check_top(t, text) };
            close_table(table)
        },
    }
}

fn main() -> unit {
    let log = log_text();
    loan_read(log) { |r| check_large(array_span(r)) };
    loan_read(log) { |r| check_small(array_span(r)) };
}
