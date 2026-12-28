struct Range {
    start: usize,
    count: usize
}

struct Setting {
    section: Range,
    name: Range,
    kind: u8,
    number: i64,
    text: Range,
    line: u32
}

struct Config {
    pool: HeapArray<u8>,
    pool_used: usize,
    settings: HeapArray<Setting>,
    count: usize
}

struct Fault {
    line: u32,
    earlier_line: u32,
    code: u8
}

sum Value {
    Number(i64),
    Flag(bool),
    Text(Range),
}

sum Syntax {
    MissingBracket,
    EmptyName,
    MissingEquals,
    BadValue,
    OpenQuote,
    TooMany,
    DuplicateName(u32),
}

sum Put {
    Placed,
    AlreadyAt(u32),
    Full,
}

sum Loaded {
    Ready(usize),
    Failed(Fault),
}

fn syntax_code(problem: Syntax) -> u8 {
    match problem {
        MissingBracket => { u8(1) },
        EmptyName => { u8(2) },
        MissingEquals => { u8(3) },
        BadValue => { u8(4) },
        OpenQuote => { u8(5) },
        TooMany => { u8(6) },
        DuplicateName(_) => { u8(7) },
    }
}

fn open_config(pool_size: usize, limit: usize) -> Option<Config> {
    match try_heap_array<u8>(pool_size) {
        None => { Option<Config>::None },
        Some(pool) => {
            match try_heap_array<Setting>(limit) {
                None => {
                    release_heap(pool);
                    Option<Config>::None
                },
                Some(settings) => {
                    Option<Config>::Some(Config {
                        pool: pool,
                        pool_used: usize(0),
                        settings: settings,
                        count: usize(0)
                    })
                },
            }
        },
    }
}

fn close_config(config: Config) -> unit {
    let Config { pool, pool_used, settings, count } = config;
    release_heap(pool);
    release_heap(settings)
}

fn is_blank(c: u8) -> bool {
    c == u8(32) || c == u8(9) || c == u8(13)
}

fn same_text(a: span<read,u8>, b: span<read,u8>) -> bool {
    if (len(a) == len(b)) {
        loop (i = usize(0)) {
            if (i < len(a) && i < len(b)) {
                if (read(element(a, i)) != read(element(b, i))) {
                    return false;
                } else {
                    continue(i + usize(1));
                }
            } else {
                return true;
            }
        }
    } else {
        false
    }
}

fn same_range(pool: span<read,u8>, range: Range, text: span<read,u8>) -> bool {
    if (range@start <= len(pool) && range@count <= len(pool) - range@start) {
        same_text(subspan(pool, range@start, range@count), text)
    } else {
        false
    }
}

fn trim(text: span<read,u8>, start: usize, end: usize) -> Range {
    let first = loop (i = start) {
        if (i < end && i < len(text)) {
            if (is_blank(read(element(text, i)))) {
                continue(i + usize(1));
            } else {
                break i;
            }
        } else {
            break i;
        }
    };
    let last = loop (i = end) {
        if (i > first && i <= len(text)) {
            if (is_blank(read(element(text, i - usize(1))))) {
                continue(i - usize(1));
            } else {
                break i;
            }
        } else {
            break i;
        }
    };
    if (first <= last) {
        Range { start: first, count: last - first }
    } else {
        Range { start: first, count: usize(0) }
    }
}

fn find_in(text: span<read,u8>, range: Range, wanted: u8) -> Option<usize> {
    if (range@start > len(text)) {
        return Option<usize>::None;
    } else {
    };
    if (range@count > len(text) - range@start) {
        return Option<usize>::None;
    } else {
    };
    let end = range@start + range@count;
    loop (i = range@start) {
        if (i < end && i < len(text)) {
            if (read(element(text, i)) == wanted) {
                return Option<usize>::Some(i);
            } else {
                continue(i + usize(1));
            }
        } else {
            return Option<usize>::None;
        }
    }
}

fn keep(config: ref<write,Config>, text: span<read,u8>, range: Range) -> Option<Range> {
    if (range@start > len(text)) {
        return Option<Range>::None;
    } else {
    };
    if (range@count > len(text) - range@start) {
        return Option<Range>::None;
    } else {
    };
    let pool = array_span(config@pool);
    let used = read(config@pool_used);
    if (used > len(pool)) {
        return Option<Range>::None;
    } else {
    };
    let size = range@count;
    if (size > len(pool) - used) {
        return Option<Range>::None;
    } else {
    };
    copy_elements(subspan(pool, used, size), subspan(text, range@start, size));
    store(config@pool_used, used + size);
    Option<Range>::Some(Range { start: used, count: size })
}

fn parse_number(text: span<read,u8>) -> Option<i64> {
    if (len(text) == usize(0)) {
        return Option<i64>::None;
    } else {
    };
    let negative = read(element(text, usize(0))) == u8(45);
    let first = if (negative) { usize(1) } else { usize(0) };
    if (first >= len(text)) {
        return Option<i64>::None;
    } else {
    };
    loop (i = first, value = i64(0)) {
        if (i < len(text)) {
            let c = read(element(text, i));
            if (c < u8(48) || c > u8(57)) {
                return Option<i64>::None;
            } else {
            };
            let digit = i64(c - u8(48));
            if (value < i64(-922337203685477579) || value > i64(922337203685477579)) {
                return Option<i64>::None;
            } else {
            };
            let shifted = value * i64(10);
            if (negative) {
                continue(i + usize(1), shifted - digit);
            } else {
                continue(i + usize(1), shifted + digit);
            }
        } else {
            return Option<i64>::Some(value);
        }
    }
}

fn word_true() -> Array<u8,4> {
    Array<u8,4>{
        u8(116), u8(114), u8(117), u8(101)
    }
}
fn word_false() -> Array<u8,5> {
    Array<u8,5>{
        u8(102), u8(97), u8(108), u8(115), u8(101)
    }
}

fn parse_flag(text: span<read,u8>) -> Option<bool> {
    let yes = word_true();
    if (loan_read(yes) { |r| same_text(text, array_span(r)) }) {
        return Option<bool>::Some(true);
    } else {
    };
    let no = word_false();
    if (loan_read(no) { |r| same_text(text, array_span(r)) }) {
        Option<bool>::Some(false)
    } else {
        Option<bool>::None
    }
}

fn parse_value(config: ref<write,Config>, text: span<read,u8>, range: Range) -> Result<Value,Syntax> {
    if (range@count == usize(0) || range@start > len(text)) {
        return Result<Value,Syntax>::Err(Syntax::BadValue);
    } else {
    };
    if (range@count > len(text) - range@start) {
        return Result<Value,Syntax>::Err(Syntax::BadValue);
    } else {
    };
    let body = subspan(text, range@start, range@count);
    if (len(body) == usize(0)) {
        return Result<Value,Syntax>::Err(Syntax::BadValue);
    } else {
    };
    if (read(element(body, usize(0))) == u8(34)) {
        if (len(body) < usize(2)) {
            return Result<Value,Syntax>::Err(Syntax::OpenQuote);
        } else {
        };
        let last = len(body) - usize(1);
        if (read(element(body, last)) != u8(34)) {
            return Result<Value,Syntax>::Err(Syntax::OpenQuote);
        } else {
        };
        return match keep(config, body, Range { start: usize(1), count: last - usize(1) }) {
            None => { Result<Value,Syntax>::Err(Syntax::TooMany) },
            Some(kept) => { Result<Value,Syntax>::Ok(Value::Text(kept)) },
        };
    } else {
    };
    match parse_flag(body) {
        Some(flag) => { Result<Value,Syntax>::Ok(Value::Flag(flag)) },
        None => {
            match parse_number(body) {
                Some(number) => { Result<Value,Syntax>::Ok(Value::Number(number)) },
                None => { Result<Value,Syntax>::Err(Syntax::BadValue) },
            }
        },
    }
}

fn make_setting(section: Range, name: Range, value: Value, line: u32) -> Setting {
    let nothing = Range { start: usize(0), count: usize(0) };
    match value {
        Number(n) => {
            Setting { section: section, name: name, kind: u8(1), number: n, text: nothing, line: line }
        },
        Flag(on) => {
            let number = if (on) { i64(1) } else { i64(0) };
            Setting { section: section, name: name, kind: u8(2), number: number, text: nothing, line: line }
        },
        Text(range) => {
            Setting { section: section, name: name, kind: u8(3), number: i64(0), text: range, line: line }
        },
    }
}

fn setting_value(setting: Setting) -> Value {
    if (setting@kind == u8(1)) {
        Value::Number(setting@number)
    } else {
        if (setting@kind == u8(2)) {
            Value::Flag(setting@number != i64(0))
        } else {
            Value::Text(setting@text)
        }
    }
}

fn locate(config: ref<read,Config>, section: span<read,u8>, name: span<read,u8>) -> Option<usize> {
    let pool = array_span(config@pool);
    let settings = array_span(config@settings);
    let count = read(config@count);
    loop (i = usize(0)) {
        if (i < count && i < len(settings)) {
            let setting = read(element(settings, i));
            if (same_range(pool, setting@section, section) && same_range(pool, setting@name, name)) {
                return Option<usize>::Some(i);
            } else {
                continue(i + usize(1));
            }
        } else {
            return Option<usize>::None;
        }
    }
}

fn put_setting(config: ref<write,Config>, setting: Setting) -> Put {
    let pool = array_span(config@pool);
    let section = setting@section;
    let name = setting@name;
    if (section@start > len(pool) || name@start > len(pool)) {
        return Put::Full;
    } else {
    };
    if (section@count > len(pool) - section@start || name@count > len(pool) - name@start) {
        return Put::Full;
    } else {
    };
    let settings = array_span(config@settings);
    let count = read(config@count);
    let known = locate(
        config,
        subspan(pool, section@start, section@count),
        subspan(pool, name@start, name@count)
    );
    match known {
        Some(at) => {
            if (at < len(settings)) {
                let earlier = read(element(settings, at));
                Put::AlreadyAt(earlier@line)
            } else {
                Put::Full
            }
        },
        None => {
            if (count < len(settings)) {
                store(element(settings, count), setting);
                store(config@count, count + usize(1));
                Put::Placed
            } else {
                Put::Full
            }
        },
    }
}

fn read_section(config: ref<write,Config>, text: span<read,u8>, line: Range) -> Result<Range,Syntax> {
    if (line@start >= len(text) || line@count < usize(2)) {
        return Result<Range,Syntax>::Err(Syntax::MissingBracket);
    } else {
    };
    if (line@count > len(text) - line@start) {
        return Result<Range,Syntax>::Err(Syntax::MissingBracket);
    } else {
    };
    let last = line@start + line@count - usize(1);
    if (read(element(text, last)) != u8(93)) {
        return Result<Range,Syntax>::Err(Syntax::MissingBracket);
    } else {
    };
    let name = trim(text, line@start + usize(1), last);
    if (name@count == usize(0)) {
        return Result<Range,Syntax>::Err(Syntax::EmptyName);
    } else {
    };
    match keep(config, text, name) {
        None => { Result<Range,Syntax>::Err(Syntax::TooMany) },
        Some(kept) => { Result<Range,Syntax>::Ok(kept) },
    }
}

fn read_setting(
    config: ref<write,Config>,
    text: span<read,u8>,
    line: Range,
    section: Range,
    number: u32
) -> Option<Syntax> {
    let equals = match find_in(text, line, u8(61)) {
        None => { return Option<Syntax>::Some(Syntax::MissingEquals); },
        Some(at) => { at },
    };
    if (line@start > len(text) || equals >= len(text)) {
        return Option<Syntax>::Some(Syntax::MissingEquals);
    } else {
    };
    if (line@count > len(text) - line@start) {
        return Option<Syntax>::Some(Syntax::MissingEquals);
    } else {
    };
    let name = trim(text, line@start, equals);
    if (name@count == usize(0)) {
        return Option<Syntax>::Some(Syntax::EmptyName);
    } else {
    };
    let value_range = trim(text, equals + usize(1), line@start + line@count);
    let value = match parse_value(config, text, value_range) {
        Ok(v) => { v },
        Err(problem) => { return Option<Syntax>::Some(problem); },
    };
    let kept = match keep(config, text, name) {
        None => { return Option<Syntax>::Some(Syntax::TooMany); },
        Some(k) => { k },
    };
    match put_setting(config, make_setting(section, kept, value, number)) {
        Placed => { Option<Syntax>::None },
        AlreadyAt(earlier) => { Option<Syntax>::Some(Syntax::DuplicateName(earlier)) },
        Full => { Option<Syntax>::Some(Syntax::TooMany) },
    }
}

fn earlier_line(problem: Syntax) -> u32 {
    match problem {
        MissingBracket => { u32(0) },
        EmptyName => { u32(0) },
        MissingEquals => { u32(0) },
        BadValue => { u32(0) },
        OpenQuote => { u32(0) },
        TooMany => { u32(0) },
        DuplicateName(line) => { line },
    }
}

fn fault(line: u32, problem: Syntax) -> Loaded {
    Loaded::Failed(Fault {
        line: line,
        earlier_line: earlier_line(problem),
        code: syntax_code(problem)
    })
}

fn line_end(text: span<read,u8>, start: usize) -> usize {
    loop (i = start) {
        if (i < len(text)) {
            if (read(element(text, i)) == u8(10)) {
                return i;
            } else {
                continue(i + usize(1));
            }
        } else {
            return len(text);
        }
    }
}

fn load(config: ref<write,Config>, text: span<read,u8>) -> Loaded {
    let top = Range { start: usize(0), count: usize(0) };
    loop (start = usize(0), number = u32(1), section = top) {
        if (start >= len(text) || number == u32(4294967295)) {
            return Loaded::Ready(read(config@count));
        } else {
        };
        let end = line_end(text, start);
        let line = trim(text, start, end);
        let first = if (line@count > usize(0) && line@start < len(text)) {
            read(element(text, line@start))
        } else {
            u8(35)
        };
        let next_section = if (first == u8(35)) {
            section
        } else {
            if (first == u8(91)) {
                match read_section(config, text, line) {
                    Ok(kept) => { kept },
                    Err(problem) => { return fault(number, problem); },
                }
            } else {
                match read_setting(config, text, line, section, number) {
                    None => { section },
                    Some(problem) => { return fault(number, problem); },
                }
            }
        };
        if (end < len(text)) {
            continue(end + usize(1), number + u32(1), next_section);
        } else {
            return Loaded::Ready(read(config@count));
        }
    }
}

fn get(config: ref<read,Config>, section: span<read,u8>, name: span<read,u8>) -> Option<Value> {
    match locate(config, section, name) {
        None => { Option<Value>::None },
        Some(at) => {
            let settings = array_span(config@settings);
            if (at < len(settings)) {
                Option<Value>::Some(setting_value(read(element(settings, at))))
            } else {
                Option<Value>::None
            }
        },
    }
}

fn number_or(config: ref<read,Config>, section: span<read,u8>, name: span<read,u8>, missing: i64) -> i64 {
    match get(config, section, name) {
        None => { missing },
        Some(value) => {
            match value {
                Number(n) => { n },
                Flag(_) => { missing },
                Text(_) => { missing },
            }
        },
    }
}

fn flag_or(config: ref<read,Config>, section: span<read,u8>, name: span<read,u8>, missing: bool) -> bool {
    match get(config, section, name) {
        None => { missing },
        Some(value) => {
            match value {
                Number(_) => { missing },
                Flag(on) => { on },
                Text(_) => { missing },
            }
        },
    }
}

fn text_is(config: ref<read,Config>, section: span<read,u8>, name: span<read,u8>, wanted: span<read,u8>) -> bool {
    match get(config, section, name) {
        None => { false },
        Some(value) => {
            match value {
                Number(_) => { false },
                Flag(_) => { false },
                Text(range) => { same_range(array_span(config@pool), range, wanted) },
            }
        },
    }
}

fn good_text() -> Array<u8,161> {
    Array<u8,161>{
        u8(35), u8(32), u8(115), u8(101), u8(114), u8(118), u8(105), u8(99), u8(101), u8(10), u8(114), u8(101),
        u8(116), u8(114), u8(105), u8(101), u8(115), u8(32), u8(61), u8(32), u8(51), u8(10), u8(10), u8(91),
        u8(115), u8(101), u8(114), u8(118), u8(101), u8(114), u8(93), u8(10), u8(112), u8(111), u8(114), u8(116),
        u8(32), u8(61), u8(32), u8(56), u8(48), u8(56), u8(48), u8(10), u8(104), u8(111), u8(115), u8(116),
        u8(32), u8(61), u8(32), u8(34), u8(112), u8(97), u8(110), u8(107), u8(46), u8(108), u8(111), u8(99),
        u8(97), u8(108), u8(34), u8(10), u8(32), u8(32), u8(118), u8(101), u8(114), u8(98), u8(111), u8(115),
        u8(101), u8(32), u8(61), u8(32), u8(116), u8(114), u8(117), u8(101), u8(32), u8(32), u8(10), u8(91),
        u8(32), u8(99), u8(108), u8(105), u8(101), u8(110), u8(116), u8(32), u8(93), u8(10), u8(112), u8(111),
        u8(114), u8(116), u8(32), u8(61), u8(32), u8(45), u8(49), u8(10), u8(111), u8(102), u8(102), u8(115),
        u8(101), u8(116), u8(61), u8(45), u8(57), u8(48), u8(48), u8(48), u8(48), u8(48), u8(48), u8(48),
        u8(48), u8(48), u8(10), u8(91), u8(115), u8(101), u8(114), u8(118), u8(101), u8(114), u8(93), u8(10),
        u8(98), u8(97), u8(99), u8(107), u8(108), u8(111), u8(103), u8(32), u8(61), u8(32), u8(57), u8(48),
        u8(57), u8(48), u8(10), u8(115), u8(101), u8(99), u8(117), u8(114), u8(101), u8(32), u8(61), u8(32),
        u8(102), u8(97), u8(108), u8(115), u8(101)
    }
}
fn name_server() -> Array<u8,6> {
    Array<u8,6>{
        u8(115), u8(101), u8(114), u8(118), u8(101), u8(114)
    }
}
fn name_client() -> Array<u8,6> {
    Array<u8,6>{
        u8(99), u8(108), u8(105), u8(101), u8(110), u8(116)
    }
}
fn name_port() -> Array<u8,4> {
    Array<u8,4>{
        u8(112), u8(111), u8(114), u8(116)
    }
}
fn name_host() -> Array<u8,4> {
    Array<u8,4>{
        u8(104), u8(111), u8(115), u8(116)
    }
}
fn name_verbose() -> Array<u8,7> {
    Array<u8,7>{
        u8(118), u8(101), u8(114), u8(98), u8(111), u8(115), u8(101)
    }
}
fn name_secure() -> Array<u8,6> {
    Array<u8,6>{
        u8(115), u8(101), u8(99), u8(117), u8(114), u8(101)
    }
}
fn name_offset() -> Array<u8,6> {
    Array<u8,6>{
        u8(111), u8(102), u8(102), u8(115), u8(101), u8(116)
    }
}
fn name_retries() -> Array<u8,7> {
    Array<u8,7>{
        u8(114), u8(101), u8(116), u8(114), u8(105), u8(101), u8(115)
    }
}
fn host_value() -> Array<u8,10> {
    Array<u8,10>{
        u8(112), u8(97), u8(110), u8(107), u8(46), u8(108), u8(111), u8(99), u8(97), u8(108)
    }
}
fn bad_bracket() -> Array<u8,17> {
    Array<u8,17>{
        u8(91), u8(115), u8(101), u8(114), u8(118), u8(101), u8(114), u8(10), u8(112), u8(111), u8(114), u8(116),
        u8(32), u8(61), u8(32), u8(49), u8(10)
    }
}
fn bad_equals() -> Array<u8,23> {
    Array<u8,23>{
        u8(97), u8(32), u8(61), u8(32), u8(49), u8(10), u8(35), u8(32), u8(110), u8(111), u8(116), u8(101),
        u8(10), u8(112), u8(111), u8(114), u8(116), u8(32), u8(56), u8(48), u8(56), u8(48), u8(10)
    }
}
fn bad_value() -> Array<u8,14> {
    Array<u8,14>{
        u8(97), u8(32), u8(61), u8(32), u8(49), u8(10), u8(98), u8(32), u8(61), u8(32), u8(49), u8(50),
        u8(120), u8(10)
    }
}
fn bad_quote() -> Array<u8,11> {
    Array<u8,11>{
        u8(10), u8(97), u8(32), u8(61), u8(32), u8(34), u8(111), u8(112), u8(101), u8(110), u8(10)
    }
}
fn bad_name() -> Array<u8,5> {
    Array<u8,5>{
        u8(32), u8(61), u8(32), u8(52), u8(10)
    }
}
fn bad_twice() -> Array<u8,30> {
    Array<u8,30>{
        u8(91), u8(97), u8(93), u8(10), u8(120), u8(32), u8(61), u8(32), u8(49), u8(10), u8(91), u8(98),
        u8(93), u8(10), u8(120), u8(32), u8(61), u8(32), u8(50), u8(10), u8(91), u8(97), u8(93), u8(10),
        u8(120), u8(32), u8(61), u8(32), u8(51), u8(10)
    }
}

fn check_server(config: ref<read,Config>) -> unit {
    let server = name_server();
    let port = name_port();
    let port_value = loan_read(server) { |s|
        loan_read(port) { |n| number_or(config, array_span(s), array_span(n), i64(0)) }
    };
    assert(port_value == i64(8080));
    let host = name_host();
    let wanted = host_value();
    let host_matches = loan_read(server) { |s|
        loan_read(host) { |n|
            loan_read(wanted) { |w| text_is(config, array_span(s), array_span(n), array_span(w)) }
        }
    };
    assert(host_matches);
    let verbose = name_verbose();
    let is_verbose = loan_read(server) { |s|
        loan_read(verbose) { |n| flag_or(config, array_span(s), array_span(n), false) }
    };
    assert(is_verbose);
    let secure = name_secure();
    let is_secure = loan_read(server) { |s|
        loan_read(secure) { |n| flag_or(config, array_span(s), array_span(n), true) }
    };
    assert(!is_secure);
}

fn check_others(config: ref<read,Config>) -> unit {
    let client = name_client();
    let port = name_port();
    let client_port = loan_read(client) { |s|
        loan_read(port) { |n| number_or(config, array_span(s), array_span(n), i64(0)) }
    };
    assert(client_port == i64(-1));
    let offset = name_offset();
    let client_offset = loan_read(client) { |s|
        loan_read(offset) { |n| number_or(config, array_span(s), array_span(n), i64(0)) }
    };
    assert(client_offset == i64(-9000000000));
    let retries = name_retries();
    let nowhere = Array<u8,0>{};
    let top_retries = loan_read(nowhere) { |s|
        loan_read(retries) { |n| number_or(config, array_span(s), array_span(n), i64(0)) }
    };
    assert(top_retries == i64(3));
    let missing = loan_read(client) { |s|
        loan_read(retries) { |n| number_or(config, array_span(s), array_span(n), i64(77)) }
    };
    assert(missing == i64(77));
}

fn first_fault(text: span<read,u8>) -> Option<Fault> {
    match open_config(usize(64), usize(4)) {
        None => { Option<Fault>::None },
        Some(config) => {
            let outcome = loan_write(config) { |w| load(w, text) };
            close_config(config);
            match outcome {
                Ready(_) => { Option<Fault>::None },
                Failed(found) => { Option<Fault>::Some(found) },
            }
        },
    }
}

fn expect_fault(text: span<read,u8>, line: u32, code: u8) -> unit {
    match first_fault(text) {
        None => { assert(false) },
        Some(found) => {
            assert(found@line == line);
            assert(found@code == code)
        },
    }
}

fn check_duplicate() -> unit {
    let twice = bad_twice();
    match loan_read(twice) { |r| first_fault(array_span(r)) } {
        None => { assert(false) },
        Some(found) => {
            assert(found@line == u32(6));
            assert(found@earlier_line == u32(2));
            assert(found@code == u8(7))
        },
    }
}

fn check_faults() -> unit {
    let bracket = bad_bracket();
    loan_read(bracket) { |r| expect_fault(array_span(r), u32(1), u8(1)) };
    let equals = bad_equals();
    loan_read(equals) { |r| expect_fault(array_span(r), u32(3), u8(3)) };
    let value = bad_value();
    loan_read(value) { |r| expect_fault(array_span(r), u32(2), u8(4)) };
    let quote = bad_quote();
    loan_read(quote) { |r| expect_fault(array_span(r), u32(2), u8(5)) };
    let name = bad_name();
    loan_read(name) { |r| expect_fault(array_span(r), u32(1), u8(2)) };
}

fn main() -> unit {
    match open_config(usize(256), usize(16)) {
        None => { unit },
        Some(config) => {
            let text = good_text();
            let outcome = loan_write(config) { |w|
                loan_read(text) { |r| load(w, array_span(r)) }
            };
            match outcome {
                Ready(count) => { assert(count == usize(8)) },
                Failed(_) => { assert(false) },
            };
            loan_read(config) { |r| check_server(r) };
            loan_read(config) { |r| check_others(r) };
            close_config(config);
            check_faults();
            check_duplicate()
        },
    }
}
