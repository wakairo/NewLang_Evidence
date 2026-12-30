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
    let slots = array_span(table@slots);
    match find_place(slots, text, path, hash) {
        Full => { count_other(table, request@bytes) },
        Known(at) => {
            if (at < len(slots)) {
                let slot = element(slots, at);
                store(slot@hits, plus(read(slot@hits), u64(1)));
                store(slot@bytes, plus(read(slot@bytes), request@bytes));
            } else {
            };
        },
        Free(at) => {
            let paths = read(table@paths);
            if (at < len(slots) && paths < len(slots)) {
                store(element(slots, at), Slot {
                    used: true,
                    hash: hash,
                    path_start: start,
                    path_count: size,
                    hits: u64(1),
                    bytes: request@bytes
                });
                store(table@paths, paths + usize(1));
            } else {
            };
        },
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

fn blank_totals() -> Totals { Totals { lines: u64(0), broken: u64(0), informational: u64(0), success: u64(0), redirect: u64(0), client_error: u64(0), server_error: u64(0) } }
export(c) fn run(nonnull text: span<read,u8>, slots: usize) -> usize {
    match open_table(slots) {
        None => { usize(0) },
        Some(table) => {
            let totals = blank_totals();
            loan_write(table) { |t| loan_write(totals) { |s| read_log(t, s, text) } };
            let n = table@paths;
            close_table(table);
            n
        },
    }
}
