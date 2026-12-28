struct Field {
    start: usize,
    count: usize
}

struct Piece {
    after: usize,
    used: usize
}

struct Day {
    year: u32,
    month: u32,
    day: u32
}

struct Category {
    name_start: usize,
    name_count: usize,
    total: u64,
    rows: u64
}

struct Problem {
    line: u64,
    reason: u8
}

struct Book {
    names: HeapArray<u8>,
    names_used: usize,
    categories: HeapArray<Category>,
    category_count: usize,
    months: HeapArray<u64>,
    problems: HeapArray<Problem>,
    problem_count: usize,
    problems_lost: u64,
    note: HeapArray<u8>,
    note_used: usize,
    largest: u64,
    rows: u64,
    grand_total: u64
}

struct Page {
    text: HeapArray<u8>,
    used: usize,
    clipped: bool
}

struct Entry {
    day: Day,
    category: Field,
    cents: u64,
    note: Field
}

sum Reason {
    WrongFields,
    BadDate,
    NoCategory,
    BadAmount,
    NoRoom,
    BadQuotes,
}

sum LineResult {
    Stored,
    Rejected(Reason),
}

fn reason_code(reason: Reason) -> u8 {
    match reason {
        WrongFields => { u8(1) },
        BadDate => { u8(2) },
        NoCategory => { u8(3) },
        BadAmount => { u8(4) },
        NoRoom => { u8(5) },
        BadQuotes => { u8(6) },
    }
}

fn open_book(category_limit: usize, name_limit: usize, problem_limit: usize) -> Option<Book> {
    let months_needed = if (category_limit <= usize(1000)) {
        category_limit * usize(12)
    } else {
        return Option<Book>::None;
    };
    match try_heap_array<u8>(name_limit) {
        None => { Option<Book>::None },
        Some(names) => {
            match try_heap_array<Category>(category_limit) {
                None => {
                    release_heap(names);
                    Option<Book>::None
                },
                Some(categories) => {
                    match try_heap_array<u64>(months_needed) {
                        None => {
                            release_heap(names);
                            release_heap(categories);
                            Option<Book>::None
                        },
                        Some(months) => {
                            match try_heap_array<Problem>(problem_limit) {
                                None => {
                                    release_heap(names);
                                    release_heap(categories);
                                    release_heap(months);
                                    Option<Book>::None
                                },
                                Some(problems) => {
                                    finish_book(names, categories, months, problems)
                                },
                            }
                        },
                    }
                },
            }
        },
    }
}

fn finish_book(
    names: HeapArray<u8>,
    categories: HeapArray<Category>,
    months: HeapArray<u64>,
    problems: HeapArray<Problem>
) -> Option<Book> {
    match try_heap_array<u8>(usize(80)) {
        None => {
            release_heap(names);
            release_heap(categories);
            release_heap(months);
            release_heap(problems);
            Option<Book>::None
        },
        Some(note) => {
            Option<Book>::Some(Book {
                names: names,
                names_used: usize(0),
                categories: categories,
                category_count: usize(0),
                months: months,
                problems: problems,
                problem_count: usize(0),
                problems_lost: u64(0),
                note: note,
                note_used: usize(0),
                largest: u64(0),
                rows: u64(0),
                grand_total: u64(0)
            })
        },
    }
}

fn close_book(book: Book) -> unit {
    let Book {
        names, names_used, categories, category_count, months, problems,
        problem_count, problems_lost, note, note_used, largest, rows, grand_total
    } = book;
    release_heap(names);
    release_heap(categories);
    release_heap(months);
    release_heap(problems);
    release_heap(note)
}

fn plus(a: u64, b: u64) -> Option<u64> {
    if (a <= u64(18446744073709551615) - b) {
        Option<u64>::Some(a + b)
    } else {
        Option<u64>::None
    }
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


fn find_byte(text: span<read,u8>, start: usize, wanted: u8) -> usize {
    loop (i = start) {
        if (i < len(text)) {
            if (read(element(text, i)) == wanted) {
                return i;
            } else {
                continue(i + usize(1));
            }
        } else {
            return len(text);
        }
    }
}

fn copy_plain(line: span<read,u8>, start: usize, out: span<write,u8>, used: usize) -> Option<Piece> {
    let end = find_byte(line, start, u8(44));
    if (start > end || end > len(line) || used > len(out)) {
        return Option<Piece>::None;
    } else {
    };
    let count = end - start;
    if (count > len(out) - used) {
        return Option<Piece>::None;
    } else {
    };
    copy_elements(subspan(out, used, count), subspan(line, start, count));
    Option<Piece>::Some(Piece { after: end, used: used + count })
}

fn copy_quoted(line: span<read,u8>, start: usize, out: span<write,u8>, used: usize) -> Option<Piece> {
    loop (i = start, filled = used) {
        if (i >= len(line) || filled >= len(out)) {
            return Option<Piece>::None;
        } else {
        };
        let c = read(element(line, i));
        let next = i + usize(1);
        if (c != u8(34)) {
            store(element(out, filled), c);
            continue(next, filled + usize(1));
        } else {
        };
        if (next >= len(line)) {
            return Option<Piece>::Some(Piece { after: next, used: filled });
        } else {
        };
        let following = read(element(line, next));
        if (following == u8(34)) {
            store(element(out, filled), c);
            continue(next + usize(1), filled + usize(1));
        } else {
        };
        if (following == u8(44)) {
            return Option<Piece>::Some(Piece { after: next, used: filled });
        } else {
            return Option<Piece>::None;
        }
    }
}

fn split_fields(line: span<read,u8>, out: span<write,u8>, fields: span<write,Field>) -> Option<usize> {
    loop (start = usize(0), used = usize(0), found = usize(0)) {
        let first = if (start < len(line)) { read(element(line, start)) } else { u8(0) };
        let copied = if (first == u8(34) && start < len(line)) {
            copy_quoted(line, start + usize(1), out, used)
        } else {
            copy_plain(line, start, out, used)
        };
        let piece = match copied {
            None => { return Option<usize>::None; },
            Some(p) => { p },
        };
        if (found < len(fields) && used <= piece@used) {
            store(element(fields, found), Field { start: used, count: piece@used - used });
        } else {
        };
        let next_found = if (found <= len(fields)) { found + usize(1) } else { found };
        if (piece@after < len(line)) {
            continue(piece@after + usize(1), piece@used, next_found);
        } else {
            return Option<usize>::Some(next_found);
        }
    }
}

fn whole_number(text: span<read,u8>, limit: u64) -> Option<u64> {
    if (len(text) == usize(0)) {
        return Option<u64>::None;
    } else {
    };
    loop (i = usize(0), value = u64(0)) {
        if (i < len(text)) {
            let c = read(element(text, i));
            if (c < u8(48) || c > u8(57)) {
                return Option<u64>::None;
            } else {
            };
            let digit = u64(c - u8(48));
            if (value > u64(1000000000000000)) {
                return Option<u64>::None;
            } else {
            };
            let next = value * u64(10) + digit;
            if (next > limit) {
                return Option<u64>::None;
            } else {
                continue(i + usize(1), next);
            }
        } else {
            return Option<u64>::Some(value);
        }
    }
}

fn is_leap(year: u32) -> bool {
    if (year % u32(400) == u32(0)) {
        true
    } else {
        year % u32(4) == u32(0) && year % u32(100) != u32(0)
    }
}

fn days_in_month(year: u32, month: u32) -> u32 {
    if (month == u32(2)) {
        if (is_leap(year)) { u32(29) } else { u32(28) }
    } else {
        if (month == u32(4) || month == u32(6) || month == u32(9) || month == u32(11)) {
            u32(30)
        } else {
            u32(31)
        }
    }
}

fn small_number(text: span<read,u8>, limit: u64) -> Option<u32> {
    match whole_number(text, limit) {
        None => { Option<u32>::None },
        Some(n) => {
            if (n <= u64(4294967295)) {
                Option<u32>::Some(u32(n))
            } else {
                Option<u32>::None
            }
        },
    }
}

fn parse_day(text: span<read,u8>) -> Option<Day> {
    if (len(text) != usize(10)) {
        return Option<Day>::None;
    } else {
    };
    let first_dash = read(element(text, usize(4)));
    let second_dash = read(element(text, usize(7)));
    if (first_dash != u8(45) || second_dash != u8(45)) {
        return Option<Day>::None;
    } else {
    };
    let year = match small_number(subspan(text, usize(0), usize(4)), u64(9999)) {
        None => { return Option<Day>::None; },
        Some(y) => { y },
    };
    let month = match small_number(subspan(text, usize(5), usize(2)), u64(12)) {
        None => { return Option<Day>::None; },
        Some(m) => { m },
    };
    let day = match small_number(subspan(text, usize(8), usize(2)), u64(31)) {
        None => { return Option<Day>::None; },
        Some(d) => { d },
    };
    if (month == u32(0) || day == u32(0)) {
        return Option<Day>::None;
    } else {
    };
    if (day <= days_in_month(year, month)) {
        Option<Day>::Some(Day { year: year, month: month, day: day })
    } else {
        Option<Day>::None
    }
}

fn parse_cents(text: span<read,u8>) -> Option<u64> {
    let point = find_byte(text, usize(0), u8(46));
    if (point > len(text)) {
        return Option<u64>::None;
    } else {
    };
    let units = match whole_number(subspan(text, usize(0), point), u64(1000000000)) {
        None => { return Option<u64>::None; },
        Some(n) => { n },
    };
    if (units > u64(1000000000)) {
        return Option<u64>::None;
    } else {
    };
    if (point == len(text)) {
        return Option<u64>::Some(units * u64(100));
    } else {
    };
    let places = len(text) - point - usize(1);
    if (places == usize(0) || places > usize(2)) {
        return Option<u64>::None;
    } else {
    };
    let fraction = match whole_number(subspan(text, point + usize(1), places), u64(99)) {
        None => { return Option<u64>::None; },
        Some(n) => { n },
    };
    if (fraction > u64(99)) {
        return Option<u64>::None;
    } else {
    };
    let hundredths = if (places == usize(1)) { fraction * u64(10) } else { fraction };
    Option<u64>::Some(units * u64(100) + hundredths)
}

fn category_at(book: ref<write,Book>, name: span<read,u8>) -> Option<usize> {
    let names = array_span(book@names);
    let categories = array_span(book@categories);
    let count = read(book@category_count);
    loop (i = usize(0)) {
        if (i < count && i < len(categories)) {
            let known = read(element(categories, i));
            let start = known@name_start;
            let size = known@name_count;
            if (start <= len(names) && size <= len(names) - start) {
                if (same_text(subspan(names, start, size), name)) {
                    return Option<usize>::Some(i);
                } else {
                    continue(i + usize(1));
                }
            } else {
                return Option<usize>::None;
            }
        } else {
            break unit;
        }
    };
    let used = read(book@names_used);
    if (count >= len(categories) || used > len(names)) {
        return Option<usize>::None;
    } else {
    };
    let size = len(name);
    if (size > len(names) - used) {
        return Option<usize>::None;
    } else {
    };
    copy_elements(subspan(names, used, size), name);
    store(element(categories, count), Category {
        name_start: used,
        name_count: size,
        total: u64(0),
        rows: u64(0)
    });
    store(book@names_used, used + size);
    store(book@category_count, count + usize(1));
    Option<usize>::Some(count)
}

fn keep_largest(book: ref<write,Book>, cents: u64, note: span<read,u8>) -> unit {
    if (cents > read(book@largest)) {
        let room = array_span(book@note);
        let size = if (len(note) <= len(room)) { len(note) } else { len(room) };
        if (size <= len(note) && size <= len(room)) {
            copy_elements(subspan(room, usize(0), size), subspan(note, usize(0), size));
            store(book@note_used, size);
            store(book@largest, cents);
        } else {
        };
    } else {
    };
}

fn add_entry(book: ref<write,Book>, line: span<read,u8>, entry: Entry) -> LineResult {
    let name = entry@category;
    let note = entry@note;
    let day = entry@day;
    if (name@start > len(line) || note@start > len(line)) {
        return LineResult::Rejected(Reason::WrongFields);
    } else {
    };
    if (name@count > len(line) - name@start || note@count > len(line) - note@start) {
        return LineResult::Rejected(Reason::WrongFields);
    } else {
    };
    let at = match category_at(book, subspan(line, name@start, name@count)) {
        None => { return LineResult::Rejected(Reason::NoRoom); },
        Some(found) => { found },
    };
    let categories = array_span(book@categories);
    let months = array_span(book@months);
    if (at >= len(categories) || at > usize(1000)) {
        return LineResult::Rejected(Reason::NoRoom);
    } else {
    };
    let month = usize(day@month);
    if (month == usize(0) || month > usize(12)) {
        return LineResult::Rejected(Reason::BadDate);
    } else {
    };
    let cell = at * usize(12) + {month - usize(1)};
    if (cell >= len(months)) {
        return LineResult::Rejected(Reason::NoRoom);
    } else {
    };
    let category = read(element(categories, at));
    let grand_total = match plus(read(book@grand_total), entry@cents) {
        None => { return LineResult::Rejected(Reason::NoRoom); },
        Some(t) => { t },
    };
    let category_total = match plus(category@total, entry@cents) {
        None => { return LineResult::Rejected(Reason::NoRoom); },
        Some(t) => { t },
    };
    let month_total = match plus(read(element(months, cell)), entry@cents) {
        None => { return LineResult::Rejected(Reason::NoRoom); },
        Some(t) => { t },
    };
    let rows = match plus(category@rows, u64(1)) {
        None => { return LineResult::Rejected(Reason::NoRoom); },
        Some(n) => { n },
    };
    let all_rows = match plus(read(book@rows), u64(1)) {
        None => { return LineResult::Rejected(Reason::NoRoom); },
        Some(n) => { n },
    };
    let place = element(categories, at);
    store(place@total, category_total);
    store(place@rows, rows);
    store(element(months, cell), month_total);
    store(book@grand_total, grand_total);
    store(book@rows, all_rows);
    keep_largest(book, entry@cents, subspan(line, note@start, note@count));
    LineResult::Stored
}

fn field_text_is_empty(field: Field) -> bool {
    field@count == usize(0)
}

fn read_entry(line: span<read,u8>, fields: span<read,Field>) -> Result<Entry,u8> {
    if (len(fields) != usize(4)) {
        return Result<Entry,u8>::Err(u8(1));
    } else {
    };
    let date = read(element(fields, usize(0)));
    let category = read(element(fields, usize(1)));
    let amount = read(element(fields, usize(2)));
    let note = read(element(fields, usize(3)));
    if (date@start > len(line) || amount@start > len(line)) {
        return Result<Entry,u8>::Err(u8(1));
    } else {
    };
    if (date@count > len(line) - date@start || amount@count > len(line) - amount@start) {
        return Result<Entry,u8>::Err(u8(1));
    } else {
    };
    let day = match parse_day(subspan(line, date@start, date@count)) {
        None => { return Result<Entry,u8>::Err(u8(2)); },
        Some(d) => { d },
    };
    if (field_text_is_empty(category)) {
        return Result<Entry,u8>::Err(u8(3));
    } else {
    };
    match parse_cents(subspan(line, amount@start, amount@count)) {
        None => { Result<Entry,u8>::Err(u8(4)) },
        Some(cents) => {
            Result<Entry,u8>::Ok(Entry {
                day: day,
                category: category,
                cents: cents,
                note: note
            })
        },
    }
}

fn reason_from_code(code: u8) -> Reason {
    if (code == u8(1)) { return Reason::WrongFields; } else { };
    if (code == u8(2)) { return Reason::BadDate; } else { };
    if (code == u8(3)) { return Reason::NoCategory; } else { };
    if (code == u8(6)) { return Reason::BadQuotes; } else { };
    Reason::BadAmount
}

fn read_line(book: ref<write,Book>, line: span<read,u8>, scratch: span<write,u8>) -> LineResult {
    let blank = Field { start: usize(0), count: usize(0) };
    let fields = Array<Field,4>{blank, blank, blank, blank};
    let entry = loan_write(fields) { |w|
        let places = array_span(w);
        match split_fields(line, scratch, places) {
            None => { Result<Entry,u8>::Err(u8(6)) },
            Some(count) => {
                if (count == usize(4)) {
                    read_entry(scratch, places)
                } else {
                    Result<Entry,u8>::Err(u8(1))
                }
            },
        }
    };
    match entry {
        Ok(good) => { add_entry(book, scratch, good) },
        Err(code) => { LineResult::Rejected(reason_from_code(code)) },
    }
}

fn note_problem(book: ref<write,Book>, line: u64, reason: Reason) -> unit {
    let problems = array_span(book@problems);
    let count = read(book@problem_count);
    if (count < len(problems)) {
        store(element(problems, count), Problem { line: line, reason: reason_code(reason) });
        store(book@problem_count, count + usize(1));
    } else {
        match plus(read(book@problems_lost), u64(1)) {
            None => { unit },
            Some(n) => { store(book@problems_lost, n) },
        };
    };
}

fn read_lines(book: ref<write,Book>, text: span<read,u8>, scratch: span<write,u8>) -> unit {
    let header_end = find_byte(text, usize(0), u8(10));
    if (header_end >= len(text)) {
        return unit;
    } else {
    };
    loop (start = header_end + usize(1), number = u64(2)) {
        if (start >= len(text)) {
            break unit;
        } else {
        };
        let end = find_byte(text, start, u8(10));
        if (end < start || end > len(text)) {
            break unit;
        } else {
        };
        if (end > start) {
            match read_line(book, subspan(text, start, end - start), scratch) {
                Stored => { unit },
                Rejected(reason) => { note_problem(book, number, reason) },
            };
        } else {
        };
        if (end < len(text) && number < u64(18446744073709551615)) {
            continue(end + usize(1), number + u64(1));
        } else {
            break unit;
        }
    }
}

fn read_all(book: ref<write,Book>, text: span<read,u8>) -> bool {
    match try_heap_array<u8>(len(text)) {
        None => { false },
        Some(scratch) => {
            loan_write(scratch) { |w| read_lines(book, text, array_span(w)) };
            release_heap(scratch);
            true
        },
    }
}

fn put_byte(page: ref<write,Page>, c: u8) -> unit {
    let text = array_span(page@text);
    let used = read(page@used);
    if (used < len(text)) {
        store(element(text, used), c);
        store(page@used, used + usize(1));
    } else {
        store(page@clipped, true);
    };
}

fn put_text(page: ref<write,Page>, words: span<read,u8>) -> unit {
    let text = array_span(page@text);
    let used = read(page@used);
    if (used <= len(text)) {
        let room = len(text) - used;
        if (len(words) <= room) {
            copy_elements(subspan(text, used, len(words)), words);
            store(page@used, used + len(words));
        } else {
            store(page@clipped, true);
        };
    } else {
        store(page@clipped, true);
    };
}

fn put_spaces(page: ref<write,Page>, count: usize) -> unit {
    loop (left = count) {
        if (left > usize(0)) {
            put_byte(page, u8(32));
            continue(left - usize(1));
        } else {
            break unit;
        }
    }
}

fn put_left(page: ref<write,Page>, words: span<read,u8>, width: usize) -> unit {
    put_text(page, words);
    if (len(words) < width) {
        put_spaces(page, width - len(words));
    } else {
    };
}

fn put_right(page: ref<write,Page>, words: span<read,u8>, width: usize) -> unit {
    if (len(words) < width) {
        put_spaces(page, width - len(words));
    } else {
    };
    put_text(page, words);
}

fn write_digits(out: span<write,u8>, value: u64) -> usize {
    loop (at = len(out), rest = value) {
        if (at == usize(0) || at > len(out)) {
            return usize(0);
        } else {
        };
        let here = at - usize(1);
        store(element(out, here), u8(48) + u8(rest % u64(10)));
        if (rest < u64(10)) {
            return here;
        } else {
            continue(here, rest / u64(10));
        }
    }
}

fn blank_digits() -> Array<u8,24> {
    let z = u8(48);
    Array<u8,24>{z, z, z, z, z, z, z, z, z, z, z, z, z, z, z, z, z, z, z, z, z, z, z, z}
}

fn put_count(page: ref<write,Page>, value: u64, width: usize) -> unit {
    let digits = blank_digits();
    loan_write(digits) { |w|
        let out = array_span(w);
        let first = write_digits(out, value);
        if (first <= len(out)) {
            put_right(page, subspan(out, first, len(out) - first), width);
        } else {
        };
    }
}

fn put_money(page: ref<write,Page>, cents: u64, width: usize) -> unit {
    let digits = blank_digits();
    loan_write(digits) { |w|
        let out = array_span(w);
        let hundredths = u8(cents % u64(100));
        store(element(out, usize(23)), u8(48) + hundredths % u8(10));
        store(element(out, usize(22)), u8(48) + hundredths / u8(10));
        store(element(out, usize(21)), u8(46));
        let first = write_digits(subspan(out, usize(0), usize(21)), cents / u64(100));
        if (first <= len(out)) {
            put_right(page, subspan(out, first, len(out) - first), width);
        } else {
        };
    }
}

fn word_heading() -> Array<u8,27> {
    Array<u8,27>{
        u8(99), u8(97), u8(116), u8(101), u8(103), u8(111), u8(114), u8(121), u8(32), u8(32), u8(114), u8(111),
        u8(119), u8(115), u8(32), u8(32), u8(32), u8(32), u8(32), u8(32), u8(32), u8(116), u8(111), u8(116),
        u8(97), u8(108), u8(10)
    }
}
fn word_all() -> Array<u8,3> {
    Array<u8,3>{
        u8(97), u8(108), u8(108)
    }
}
fn word_month() -> Array<u8,6> {
    Array<u8,6>{
        u8(109), u8(111), u8(110), u8(116), u8(104), u8(32)
    }
}
fn word_largest() -> Array<u8,7> {
    Array<u8,7>{
        u8(108), u8(97), u8(114), u8(103), u8(101), u8(115), u8(116)
    }
}
fn word_line() -> Array<u8,5> {
    Array<u8,5>{
        u8(108), u8(105), u8(110), u8(101), u8(32)
    }
}
fn word_wrong_fields() -> Array<u8,15> {
    Array<u8,15>{
        u8(58), u8(32), u8(119), u8(114), u8(111), u8(110), u8(103), u8(32), u8(102), u8(105), u8(101), u8(108),
        u8(100), u8(115), u8(10)
    }
}
fn word_bad_date() -> Array<u8,11> {
    Array<u8,11>{
        u8(58), u8(32), u8(98), u8(97), u8(100), u8(32), u8(100), u8(97), u8(116), u8(101), u8(10)
    }
}
fn word_no_category() -> Array<u8,14> {
    Array<u8,14>{
        u8(58), u8(32), u8(110), u8(111), u8(32), u8(99), u8(97), u8(116), u8(101), u8(103), u8(111), u8(114),
        u8(121), u8(10)
    }
}
fn word_bad_amount() -> Array<u8,13> {
    Array<u8,13>{
        u8(58), u8(32), u8(98), u8(97), u8(100), u8(32), u8(97), u8(109), u8(111), u8(117), u8(110), u8(116),
        u8(10)
    }
}
fn word_no_room() -> Array<u8,10> {
    Array<u8,10>{
        u8(58), u8(32), u8(110), u8(111), u8(32), u8(114), u8(111), u8(111), u8(109), u8(10)
    }
}
fn word_bad_quotes() -> Array<u8,14> {
    Array<u8,14>{
        u8(58), u8(32), u8(98), u8(97), u8(100), u8(32), u8(113), u8(117), u8(111), u8(116), u8(105), u8(110),
        u8(103), u8(10)
    }
}

fn put_reason(page: ref<write,Page>, code: u8) -> unit {
    if (code == u8(1)) {
        let words = word_wrong_fields();
        return loan_read(words) { |r| put_text(page, array_span(r)) };
    } else {
    };
    if (code == u8(2)) {
        let words = word_bad_date();
        return loan_read(words) { |r| put_text(page, array_span(r)) };
    } else {
    };
    if (code == u8(3)) {
        let words = word_no_category();
        return loan_read(words) { |r| put_text(page, array_span(r)) };
    } else {
    };
    if (code == u8(4)) {
        let words = word_bad_amount();
        return loan_read(words) { |r| put_text(page, array_span(r)) };
    } else {
    };
    if (code == u8(6)) {
        let words = word_bad_quotes();
        return loan_read(words) { |r| put_text(page, array_span(r)) };
    } else {
    };
    let words = word_no_room();
    loan_read(words) { |r| put_text(page, array_span(r)) }
}

fn total_of(categories: span<read,Category>, at: usize) -> u64 {
    if (at < len(categories)) {
        let category = read(element(categories, at));
        category@total
    } else {
        u64(0)
    }
}

fn place_in_order(categories: span<read,Category>, order: span<write,usize>, item: usize) -> unit {
    let total = total_of(categories, item);
    loop (at = item) {
        if (at >= len(order)) {
            break unit;
        } else {
        };
        if (at == usize(0)) {
            store(element(order, at), item);
            break unit;
        } else {
        };
        let before = read(element(order, at - usize(1)));
        if (total_of(categories, before) < total) {
            store(element(order, at), before);
            continue(at - usize(1));
        } else {
            store(element(order, at), item);
            break unit;
        }
    }
}

fn put_row(page: ref<write,Page>, name: span<read,u8>, rows: u64, total: u64) -> unit {
    put_left(page, name, usize(10));
    put_count(page, rows, usize(4));
    put_money(page, total, usize(12));
    put_byte(page, u8(10));
}

fn put_categories(page: ref<write,Page>, book: ref<read,Book>, order: span<write,usize>) -> unit {
    let names = array_span(book@names);
    let categories = array_span(book@categories);
    let count = read(book@category_count);
    loop (i = usize(0)) {
        if (i < count && i < len(categories)) {
            place_in_order(categories, order, i);
            continue(i + usize(1));
        } else {
            break unit;
        }
    };
    loop (i = usize(0)) {
        if (i < count && i < len(order)) {
            let at = read(element(order, i));
            if (at < len(categories)) {
                let category = read(element(categories, at));
                let start = category@name_start;
                let size = category@name_count;
                if (start <= len(names) && size <= len(names) - start) {
                    put_row(page, subspan(names, start, size), category@rows, category@total);
                } else {
                };
            } else {
            };
            continue(i + usize(1));
        } else {
            break unit;
        }
    }
}

fn month_sum(months: span<read,u64>, month: usize) -> u64 {
    loop (cell = month, sum_so_far = u64(0)) {
        if (cell < len(months)) {
            let next = match plus(sum_so_far, read(element(months, cell))) {
                None => { return sum_so_far; },
                Some(t) => { t },
            };
            if (cell <= usize(100000)) {
                continue(cell + usize(12), next);
            } else {
                return next;
            }
        } else {
            return sum_so_far;
        }
    }
}

fn put_months(page: ref<write,Page>, book: ref<read,Book>) -> unit {
    let months = array_span(book@months);
    let word = word_month();
    loop (month = usize(0)) {
        if (month < usize(12)) {
            let cents = month_sum(months, month);
            if (cents > u64(0)) {
                loan_read(word) { |r| put_text(page, array_span(r)) };
                let shown = u8(month + usize(1));
                put_byte(page, u8(48) + shown / u8(10));
                put_byte(page, u8(48) + shown % u8(10));
                put_spaces(page, usize(6));
                put_money(page, cents, usize(12));
                put_byte(page, u8(10));
            } else {
            };
            continue(month + usize(1));
        } else {
            break unit;
        }
    }
}

fn put_largest(page: ref<write,Page>, book: ref<read,Book>) -> unit {
    let word = word_largest();
    loan_read(word) { |r| put_left(page, array_span(r), usize(14)) };
    put_money(page, read(book@largest), usize(12));
    put_byte(page, u8(32));
    let note = array_span(book@note);
    let used = read(book@note_used);
    if (used <= len(note)) {
        put_text(page, subspan(note, usize(0), used));
    } else {
    };
    put_byte(page, u8(10));
}

fn put_problems(page: ref<write,Page>, book: ref<read,Book>) -> unit {
    let problems = array_span(book@problems);
    let count = read(book@problem_count);
    let word = word_line();
    loop (i = usize(0)) {
        if (i < count && i < len(problems)) {
            let problem = read(element(problems, i));
            loan_read(word) { |r| put_text(page, array_span(r)) };
            put_count(page, problem@line, usize(0));
            put_reason(page, problem@reason);
            continue(i + usize(1));
        } else {
            break unit;
        }
    }
}

fn write_report(page: ref<write,Page>, book: ref<read,Book>, order: span<write,usize>) -> unit {
    let heading = word_heading();
    loan_read(heading) { |r| put_text(page, array_span(r)) };
    put_categories(page, book, order);
    let all = word_all();
    loan_read(all) { |r| put_row(page, array_span(r), read(book@rows), read(book@grand_total)) };
    put_months(page, book);
    if (read(book@rows) > u64(0)) {
        put_largest(page, book);
    } else {
    };
    put_problems(page, book);
}

fn sample_text() -> Array<u8,484> {
    Array<u8,484>{
        u8(100), u8(97), u8(116), u8(101), u8(44), u8(99), u8(97), u8(116), u8(101), u8(103), u8(111), u8(114),
        u8(121), u8(44), u8(97), u8(109), u8(111), u8(117), u8(110), u8(116), u8(44), u8(110), u8(111), u8(116),
        u8(101), u8(10), u8(50), u8(48), u8(50), u8(54), u8(45), u8(48), u8(49), u8(45), u8(48), u8(53),
        u8(44), u8(116), u8(114), u8(97), u8(118), u8(101), u8(108), u8(44), u8(49), u8(50), u8(53), u8(48),
        u8(46), u8(53), u8(48), u8(44), u8(34), u8(116), u8(114), u8(97), u8(105), u8(110), u8(32), u8(116),
        u8(111), u8(32), u8(79), u8(115), u8(97), u8(107), u8(97), u8(44), u8(32), u8(34), u8(34), u8(78),
        u8(111), u8(122), u8(111), u8(109), u8(105), u8(34), u8(34), u8(34), u8(10), u8(50), u8(48), u8(50),
        u8(54), u8(45), u8(48), u8(49), u8(45), u8(48), u8(57), u8(44), u8(109), u8(101), u8(97), u8(108),
        u8(115), u8(44), u8(51), u8(56), u8(46), u8(50), u8(48), u8(44), u8(108), u8(117), u8(110), u8(99),
        u8(104), u8(32), u8(119), u8(105), u8(116), u8(104), u8(32), u8(99), u8(108), u8(105), u8(101), u8(110),
        u8(116), u8(10), u8(50), u8(48), u8(50), u8(54), u8(45), u8(48), u8(50), u8(45), u8(51), u8(48),
        u8(44), u8(109), u8(101), u8(97), u8(108), u8(115), u8(44), u8(49), u8(50), u8(46), u8(48), u8(48),
        u8(44), u8(100), u8(105), u8(110), u8(110), u8(101), u8(114), u8(10), u8(50), u8(48), u8(50), u8(54),
        u8(45), u8(48), u8(50), u8(45), u8(49), u8(49), u8(44), u8(111), u8(102), u8(102), u8(105), u8(99),
        u8(101), u8(44), u8(50), u8(52), u8(48), u8(44), u8(112), u8(97), u8(112), u8(101), u8(114), u8(32),
        u8(97), u8(110), u8(100), u8(32), u8(105), u8(110), u8(107), u8(10), u8(50), u8(48), u8(50), u8(54),
        u8(45), u8(48), u8(50), u8(45), u8(49), u8(52), u8(44), u8(116), u8(114), u8(97), u8(118), u8(101),
        u8(108), u8(44), u8(54), u8(48), u8(46), u8(48), u8(48), u8(44), u8(116), u8(97), u8(120), u8(105),
        u8(10), u8(50), u8(48), u8(50), u8(54), u8(45), u8(48), u8(51), u8(45), u8(48), u8(50), u8(44),
        u8(109), u8(101), u8(97), u8(108), u8(115), u8(44), u8(97), u8(98), u8(99), u8(44), u8(115), u8(110),
        u8(97), u8(99), u8(107), u8(10), u8(50), u8(48), u8(50), u8(54), u8(45), u8(48), u8(51), u8(45),
        u8(48), u8(51), u8(44), u8(111), u8(102), u8(102), u8(105), u8(99), u8(101), u8(44), u8(49), u8(57),
        u8(46), u8(57), u8(44), u8(112), u8(101), u8(110), u8(115), u8(10), u8(50), u8(48), u8(50), u8(54),
        u8(45), u8(48), u8(51), u8(45), u8(48), u8(56), u8(44), u8(44), u8(53), u8(46), u8(48), u8(48),
        u8(44), u8(117), u8(110), u8(107), u8(110), u8(111), u8(119), u8(110), u8(10), u8(50), u8(48), u8(50),
        u8(54), u8(45), u8(48), u8(51), u8(45), u8(50), u8(49), u8(44), u8(116), u8(114), u8(97), u8(118),
        u8(101), u8(108), u8(44), u8(57), u8(48), u8(48), u8(46), u8(50), u8(53), u8(10), u8(50), u8(48),
        u8(50), u8(54), u8(45), u8(48), u8(51), u8(45), u8(50), u8(56), u8(44), u8(109), u8(101), u8(97),
        u8(108), u8(115), u8(44), u8(52), u8(53), u8(46), u8(56), u8(48), u8(44), u8(116), u8(101), u8(97),
        u8(109), u8(32), u8(98), u8(114), u8(101), u8(97), u8(107), u8(102), u8(97), u8(115), u8(116), u8(10),
        u8(10), u8(50), u8(48), u8(50), u8(52), u8(45), u8(48), u8(50), u8(45), u8(50), u8(57), u8(44),
        u8(111), u8(102), u8(102), u8(105), u8(99), u8(101), u8(44), u8(49), u8(48), u8(48), u8(48), u8(46),
        u8(48), u8(48), u8(44), u8(111), u8(108), u8(100), u8(32), u8(105), u8(110), u8(118), u8(111), u8(105),
        u8(99), u8(101), u8(10), u8(50), u8(48), u8(50), u8(54), u8(45), u8(48), u8(51), u8(45), u8(48),
        u8(53), u8(44), u8(109), u8(101), u8(97), u8(108), u8(115), u8(44), u8(57), u8(46), u8(48), u8(48),
        u8(44), u8(34), u8(111), u8(112), u8(101), u8(110), u8(10), u8(34), u8(50), u8(48), u8(50), u8(54),
        u8(45), u8(48), u8(49), u8(45), u8(50), u8(48), u8(34), u8(44), u8(34), u8(102), u8(111), u8(111),
        u8(100), u8(44), u8(32), u8(101), u8(116), u8(99), u8(34), u8(44), u8(51), u8(46), u8(48), u8(53),
        u8(44), u8(10), u8(50), u8(48), u8(50), u8(54), u8(45), u8(48), u8(49), u8(45), u8(50), u8(49),
        u8(44), u8(109), u8(101), u8(97), u8(108), u8(115), u8(44), u8(49), u8(46), u8(48), u8(48), u8(44),
        u8(34), u8(120), u8(34), u8(121)
    }
}
fn expected_report() -> Array<u8,415> {
    Array<u8,415>{
        u8(99), u8(97), u8(116), u8(101), u8(103), u8(111), u8(114), u8(121), u8(32), u8(32), u8(114), u8(111),
        u8(119), u8(115), u8(32), u8(32), u8(32), u8(32), u8(32), u8(32), u8(32), u8(116), u8(111), u8(116),
        u8(97), u8(108), u8(10), u8(116), u8(114), u8(97), u8(118), u8(101), u8(108), u8(32), u8(32), u8(32),
        u8(32), u8(32), u8(32), u8(32), u8(50), u8(32), u8(32), u8(32), u8(32), u8(32), u8(49), u8(51),
        u8(49), u8(48), u8(46), u8(53), u8(48), u8(10), u8(111), u8(102), u8(102), u8(105), u8(99), u8(101),
        u8(32), u8(32), u8(32), u8(32), u8(32), u8(32), u8(32), u8(51), u8(32), u8(32), u8(32), u8(32),
        u8(32), u8(49), u8(50), u8(53), u8(57), u8(46), u8(57), u8(48), u8(10), u8(109), u8(101), u8(97),
        u8(108), u8(115), u8(32), u8(32), u8(32), u8(32), u8(32), u8(32), u8(32), u8(32), u8(50), u8(32),
        u8(32), u8(32), u8(32), u8(32), u8(32), u8(32), u8(56), u8(52), u8(46), u8(48), u8(48), u8(10),
        u8(102), u8(111), u8(111), u8(100), u8(44), u8(32), u8(101), u8(116), u8(99), u8(32), u8(32), u8(32),
        u8(32), u8(49), u8(32), u8(32), u8(32), u8(32), u8(32), u8(32), u8(32), u8(32), u8(51), u8(46),
        u8(48), u8(53), u8(10), u8(97), u8(108), u8(108), u8(32), u8(32), u8(32), u8(32), u8(32), u8(32),
        u8(32), u8(32), u8(32), u8(32), u8(56), u8(32), u8(32), u8(32), u8(32), u8(32), u8(50), u8(54),
        u8(53), u8(55), u8(46), u8(52), u8(53), u8(10), u8(109), u8(111), u8(110), u8(116), u8(104), u8(32),
        u8(48), u8(49), u8(32), u8(32), u8(32), u8(32), u8(32), u8(32), u8(32), u8(32), u8(32), u8(32),
        u8(32), u8(49), u8(50), u8(57), u8(49), u8(46), u8(55), u8(53), u8(10), u8(109), u8(111), u8(110),
        u8(116), u8(104), u8(32), u8(48), u8(50), u8(32), u8(32), u8(32), u8(32), u8(32), u8(32), u8(32),
        u8(32), u8(32), u8(32), u8(32), u8(49), u8(51), u8(48), u8(48), u8(46), u8(48), u8(48), u8(10),
        u8(109), u8(111), u8(110), u8(116), u8(104), u8(32), u8(48), u8(51), u8(32), u8(32), u8(32), u8(32),
        u8(32), u8(32), u8(32), u8(32), u8(32), u8(32), u8(32), u8(32), u8(32), u8(54), u8(53), u8(46),
        u8(55), u8(48), u8(10), u8(108), u8(97), u8(114), u8(103), u8(101), u8(115), u8(116), u8(32), u8(32),
        u8(32), u8(32), u8(32), u8(32), u8(32), u8(32), u8(32), u8(32), u8(32), u8(32), u8(49), u8(50),
        u8(53), u8(48), u8(46), u8(53), u8(48), u8(32), u8(116), u8(114), u8(97), u8(105), u8(110), u8(32),
        u8(116), u8(111), u8(32), u8(79), u8(115), u8(97), u8(107), u8(97), u8(44), u8(32), u8(34), u8(78),
        u8(111), u8(122), u8(111), u8(109), u8(105), u8(34), u8(10), u8(108), u8(105), u8(110), u8(101), u8(32),
        u8(52), u8(58), u8(32), u8(98), u8(97), u8(100), u8(32), u8(100), u8(97), u8(116), u8(101), u8(10),
        u8(108), u8(105), u8(110), u8(101), u8(32), u8(55), u8(58), u8(32), u8(98), u8(97), u8(100), u8(32),
        u8(97), u8(109), u8(111), u8(117), u8(110), u8(116), u8(10), u8(108), u8(105), u8(110), u8(101), u8(32),
        u8(57), u8(58), u8(32), u8(110), u8(111), u8(32), u8(99), u8(97), u8(116), u8(101), u8(103), u8(111),
        u8(114), u8(121), u8(10), u8(108), u8(105), u8(110), u8(101), u8(32), u8(49), u8(48), u8(58), u8(32),
        u8(119), u8(114), u8(111), u8(110), u8(103), u8(32), u8(102), u8(105), u8(101), u8(108), u8(100), u8(115),
        u8(10), u8(108), u8(105), u8(110), u8(101), u8(32), u8(49), u8(52), u8(58), u8(32), u8(98), u8(97),
        u8(100), u8(32), u8(113), u8(117), u8(111), u8(116), u8(105), u8(110), u8(103), u8(10), u8(108), u8(105),
        u8(110), u8(101), u8(32), u8(49), u8(54), u8(58), u8(32), u8(98), u8(97), u8(100), u8(32), u8(113),
        u8(117), u8(111), u8(116), u8(105), u8(110), u8(103), u8(10)
    }
}

fn check_totals(book: ref<read,Book>) -> unit {
    let rows = read(book@rows);
    assert(rows == u64(8));
    let grand_total = read(book@grand_total);
    assert(grand_total == u64(265745));
    let categories = read(book@category_count);
    assert(categories == usize(4));
    let problems = read(book@problem_count);
    assert(problems == usize(6));
    let lost = read(book@problems_lost);
    assert(lost == u64(0));
    let largest = read(book@largest);
    assert(largest == u64(125050));
}

fn check_dates() -> unit {
    let leap = days_in_month(u32(2000), u32(2));
    assert(leap == u32(29));
    let century = days_in_month(u32(1900), u32(2));
    assert(century == u32(28));
    let short_month = days_in_month(u32(2026), u32(11));
    assert(short_month == u32(30));
}

fn check_page(page: ref<read,Page>) -> unit {
    let clipped = read(page@clipped);
    assert(!clipped);
    let text = array_span(page@text);
    let used = read(page@used);
    let wanted = expected_report();
    let same = loan_read(wanted) { |r|
        if (used <= len(text)) {
            same_text(subspan(text, usize(0), used), array_span(r))
        } else {
            false
        }
    };
    assert(same);
}

fn report_and_check(book: ref<read,Book>) -> bool {
    match try_heap_array<usize>(usize(20)) {
        None => { false },
        Some(order) => {
            match try_heap_array<u8>(usize(2000)) {
                None => {
                    release_heap(order);
                    false
                },
                Some(text) => {
                    let page = Page { text: text, used: usize(0), clipped: false };
                    loan_write(page) { |p|
                        loan_write(order) { |o| write_report(p, book, array_span(o)) }
                    };
                    loan_read(page) { |p| check_page(p) };
                    let Page { text: done, used, clipped } = page;
                    release_heap(done);
                    release_heap(order);
                    true
                },
            }
        },
    }
}

fn main() -> unit {
    check_dates();
    match open_book(usize(20), usize(400), usize(16)) {
        None => { unit },
        Some(book) => {
            let sample = sample_text();
            let read_done = loan_write(book) { |w|
                loan_read(sample) { |r| read_all(w, array_span(r)) }
            };
            assert(read_done);
            loan_read(book) { |r| check_totals(r) };
            let reported = loan_read(book) { |r| report_and_check(r) };
            assert(reported);
            close_book(book)
        },
    }
}
