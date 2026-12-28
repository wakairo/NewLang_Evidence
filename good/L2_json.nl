struct Node {
    kind: u8,
    name_start: usize,
    name_size: usize,
    text_start: usize,
    text_size: usize,
    number: i64,
    child: usize,
    next: usize,
    children: usize
}
struct Slice { start: usize, size: usize }
struct State { at: usize, nodes: usize, pool: usize, error: u8, error_at: usize }
struct Document { nodes: HeapArray<Node>, node_count: usize, pool: HeapArray<u8>, pool_used: usize, root: usize }
struct Output { used: usize, full: bool, pretty: bool }
struct Tally { objects: usize, arrays: usize, strings: usize, numbers: usize, others: usize }

sum ParseFailure { Syntax(usize), Number(usize), Text(usize), TooDeep(usize), NoRoom(usize), NoMemory, }
sum Parsed { Good(Document), Bad(ParseFailure), }

fn kind_null() -> u8 { u8(1) }
fn kind_false() -> u8 { u8(2) }
fn kind_true() -> u8 { u8(3) }
fn kind_number() -> u8 { u8(4) }
fn kind_string() -> u8 { u8(5) }
fn kind_array() -> u8 { u8(6) }
fn kind_object() -> u8 { u8(7) }

fn error_syntax() -> u8 { u8(1) }
fn error_number() -> u8 { u8(2) }
fn error_text() -> u8 { u8(3) }
fn error_depth() -> u8 { u8(4) }
fn error_room() -> u8 { u8(5) }

fn nothing() -> usize {
    usize(4294967295)
}

fn empty_node(kind: u8) -> Node {
    Node {
        kind: kind,
        name_start: usize(0),
        name_size: usize(0),
        text_start: usize(0),
        text_size: usize(0),
        number: i64(0),
        child: nothing(),
        next: nothing(),
        children: usize(0)
    }
}

fn byte_at(text: span<read,u8>, at: usize) -> u8 {
    if (at < len(text)) { read(element(text, at)) } else { u8(0) }
}

fn is_space(c: u8) -> bool {
    c == u8(32) || c == u8(10) || c == u8(13) || c == u8(9)
}

fn is_digit(c: u8) -> bool {
    c >= u8(48) && c <= u8(57)
}

fn failed(s: ref<read,State>) -> bool {
    read(s@error) != u8(0)
}

fn set_error(s: ref<write,State>, error: u8) -> usize {
    if (read(s@error) == u8(0)) {
        store(s@error, error);
        store(s@error_at, read(s@at));
    } else { };
    nothing()
}

fn step(s: ref<write,State>) -> unit {
    let at = read(s@at);
    assert(at < usize(1000000000));
    store(s@at, at + usize(1));
}

fn skip_space(text: span<read,u8>, s: ref<write,State>) -> unit {
    loop (i = read(s@at)) {
        if (i < len(text)) {
            if (is_space(read(element(text, i)))) {
                continue(i + usize(1));
            } else {
                store(s@at, i);
                break unit;
            }
        } else {
            store(s@at, i);
            break unit;
        }
    }
}

fn accept(text: span<read,u8>, s: ref<write,State>, c: u8) -> bool {
    let at = read(s@at);
    if (at < len(text)) {
        if (read(element(text, at)) == c) {
            store(s@at, at + usize(1));
            true
        } else { false }
    } else { false }
}

fn add_node(nodes: span<write,Node>, s: ref<write,State>, node: Node) -> usize {
    let at = read(s@nodes);
    if (at < len(nodes)) {
        store(element(nodes, at), node);
        store(s@nodes, at + usize(1));
        at
    } else { set_error(s, error_room()) }
}

fn add_byte(pool: span<write,u8>, s: ref<write,State>, c: u8) -> bool {
    let at = read(s@pool);
    if (at < len(pool)) {
        store(element(pool, at), c);
        store(s@pool, at + usize(1));
        true
    } else {
        let ignored = set_error(s, error_room());
        false
    }
}

fn parse_word(text: span<read,u8>, s: ref<write,State>, word: span<read,u8>) -> bool {
    loop (i = usize(0)) {
        if (i < len(word)) {
            if (accept(text, s, read(element(word, i)))) {
                continue(i + usize(1));
            } else {
                let ignored = set_error(s, error_syntax());
                break false;
            }
        } else { break true; }
    }
}

fn parse_literal(text: span<read,u8>, s: ref<write,State>, nodes: span<write,Node>, first: u8) -> usize {
    let null_word = Array<u8,4>{u8(110), u8(117), u8(108), u8(108)};
    let true_word = Array<u8,4>{u8(116), u8(114), u8(117), u8(101)};
    let false_word = Array<u8,5>{u8(102), u8(97), u8(108), u8(115), u8(101)};
    if (first == u8(110)) {
        let ok = loan_read(null_word) { |r| parse_word(text, s, array_span(r)) };
        return if (ok) { add_node(nodes, s, empty_node(kind_null())) } else { nothing() };
    } else { };
    if (first == u8(116)) {
        let ok = loan_read(true_word) { |r| parse_word(text, s, array_span(r)) };
        return if (ok) { add_node(nodes, s, empty_node(kind_true())) } else { nothing() };
    } else { };
    if (first == u8(102)) {
        let ok = loan_read(false_word) { |r| parse_word(text, s, array_span(r)) };
        return if (ok) { add_node(nodes, s, empty_node(kind_false())) } else { nothing() };
    } else { };
    set_error(s, error_syntax())
}

fn parse_digits(text: span<read,u8>, s: ref<write,State>) -> Option<i64> {
    let first = byte_at(text, read(s@at));
    if (!is_digit(first)) { return Option<i64>::None; } else { };
    loop (value = i64(0)) {
        let c = byte_at(text, read(s@at));
        if (c >= u8(48) && c <= u8(57)) {
            if (value < i64(0) || value > i64(100000000000)) { break Option<i64>::None; } else { };
            step(s);
            continue(value * i64(10) + i64(c - u8(48)));
        } else { break Option<i64>::Some(value); }
    }
}

fn parse_fraction(text: span<read,u8>, s: ref<write,State>) -> Option<i64> {
    if (!is_digit(byte_at(text, read(s@at)))) { return Option<i64>::None; } else { };
    loop (value = i64(0), scale = i64(100)) {
        let c = byte_at(text, read(s@at));
        if (c >= u8(48) && c <= u8(57)) {
            if (scale == i64(0)) { break Option<i64>::None; } else { };
            assert(value >= i64(0) && value <= i64(999) && scale >= i64(0) && scale <= i64(100));
            step(s);
            continue(value + i64(c - u8(48)) * scale, scale / i64(10));
        } else { break Option<i64>::Some(value); }
    }
}

fn parse_number(text: span<read,u8>, s: ref<write,State>, nodes: span<write,Node>) -> usize {
    let negative = accept(text, s, u8(45));
    let whole = match parse_digits(text, s) {
        None => { return set_error(s, error_number()); },
        Some(v) => { v },
    };
    let thousandths = if (accept(text, s, u8(46))) {
        match parse_fraction(text, s) {
            None => { return set_error(s, error_number()); },
            Some(v) => { v },
        }
    } else { i64(0) };
    if (whole < i64(0) || whole > i64(1000000000000) || thousandths < i64(0) || thousandths > i64(999)) {
        return set_error(s, error_number());
    } else { };
    let scaled = whole * i64(1000) + thousandths;
    let value = if (negative) { i64(0) - scaled } else { scaled };
    let blank = empty_node(kind_number());
    loan_write(blank@number) { |w| store(w, value) };
    add_node(nodes, s, blank)
}

fn escaped(c: u8) -> Option<u8> {
    if (c == u8(110)) { return Option<u8>::Some(u8(10)); } else { };
    if (c == u8(116)) { return Option<u8>::Some(u8(9)); } else { };
    if (c == u8(34) || c == u8(92) || c == u8(47)) { return Option<u8>::Some(c); } else { };
    Option<u8>::None
}

fn parse_text(text: span<read,u8>, s: ref<write,State>, pool: span<write,u8>) -> Option<Slice> {
    if (!accept(text, s, u8(34))) {
        let ignored = set_error(s, error_syntax());
        return Option<Slice>::None;
    } else { };
    let start = read(s@pool);
    loop () {
        let at = read(s@at);
        if (at >= len(text)) {
            let ignored = set_error(s, error_text());
            break Option<Slice>::None;
        } else { };
        let c = read(element(text, at));
        if (c == u8(34)) {
            step(s);
            let end = read(s@pool);
            assert(start <= end);
            break Option<Slice>::Some(Slice { start: start, size: end - start });
        } else { };
        if (c < u8(32)) {
            let ignored = set_error(s, error_text());
            break Option<Slice>::None;
        } else { };
        step(s);
        let plain = if (c == u8(92)) {
            match escaped(byte_at(text, read(s@at))) {
                None => {
                    let ignored = set_error(s, error_text());
                    break Option<Slice>::None;
                },
                Some(decoded) => { step(s); decoded },
            }
        } else { c };
        if (add_byte(pool, s, plain)) { continue(); } else { break Option<Slice>::None; }
    }
}

fn parse_string(text: span<read,u8>, s: ref<write,State>, nodes: span<write,Node>, pool: span<write,u8>) -> usize {
    match parse_text(text, s, pool) {
        None => { nothing() },
        Some(slice) => {
            let node = empty_node(kind_string());
            loan_write(node) { |w|
                store(w@text_start, slice@start);
                store(w@text_size, slice@size);
            };
            add_node(nodes, s, node)
        },
    }
}

fn link_child(nodes: span<write,Node>, parent: usize, previous: usize, child: usize) -> unit {
    if (parent >= len(nodes) || child >= len(nodes)) { return unit; } else { };
    let owner = element(nodes, parent);
    if (previous < len(nodes)) {
        let before = element(nodes, previous);
        store(before@next, child);
    } else {
        store(owner@child, child);
    };
    let count = read(owner@children);
    assert(count < len(nodes));
    store(owner@children, count + usize(1));
}

fn set_name(nodes: span<write,Node>, at: usize, name: Slice) -> unit {
    if (at < len(nodes)) {
        let node = element(nodes, at);
        store(node@name_start, name@start);
        store(node@name_size, name@size);
    } else { }
}

fn parse_array(text: span<read,u8>, s: ref<write,State>, nodes: span<write,Node>, pool: span<write,u8>, depth: u32) -> usize {
    let opened = accept(text, s, u8(91));
    let parent = add_node(nodes, s, empty_node(kind_array()));
    skip_space(text, s);
    if (accept(text, s, u8(93)) || failed(s) || depth == u32(0)) { return parent; } else { };
    loop (previous = nothing()) {
        let child = parse_value(text, s, nodes, pool, depth - u32(1));
        if (failed(s)) { break parent; } else { };
        link_child(nodes, parent, previous, child);
        skip_space(text, s);
        if (accept(text, s, u8(44))) { continue(child); } else {
            if (accept(text, s, u8(93))) { break parent; } else { break set_error(s, error_syntax()); }
        }
    }
}

fn parse_member(text: span<read,u8>, s: ref<write,State>, nodes: span<write,Node>, pool: span<write,u8>, depth: u32) -> usize {
    skip_space(text, s);
    match parse_text(text, s, pool) {
        None => { nothing() },
        Some(name) => {
            skip_space(text, s);
            if (!accept(text, s, u8(58)) || depth == u32(0)) { return set_error(s, error_syntax()); } else { };
            let value = parse_value(text, s, nodes, pool, depth - u32(1));
            set_name(nodes, value, name);
            value
        },
    }
}

fn parse_object(text: span<read,u8>, s: ref<write,State>, nodes: span<write,Node>, pool: span<write,u8>, depth: u32) -> usize {
    let opened = accept(text, s, u8(123));
    let parent = add_node(nodes, s, empty_node(kind_object()));
    skip_space(text, s);
    if (accept(text, s, u8(125)) || failed(s) || depth == u32(0)) { return parent; } else { };
    loop (previous = nothing()) {
        let child = parse_member(text, s, nodes, pool, depth);
        if (failed(s)) { break parent; } else { };
        link_child(nodes, parent, previous, child);
        skip_space(text, s);
        if (accept(text, s, u8(44))) { continue(child); } else {
            if (accept(text, s, u8(125))) { break parent; } else { break set_error(s, error_syntax()); }
        }
    }
}

fn parse_value(text: span<read,u8>, s: ref<write,State>, nodes: span<write,Node>, pool: span<write,u8>, depth: u32) -> usize {
    if (depth == u32(0)) { return set_error(s, error_depth()); } else { };
    skip_space(text, s);
    let c = byte_at(text, read(s@at));
    if (c == u8(123)) { return parse_object(text, s, nodes, pool, depth); } else { };
    if (c == u8(91)) { return parse_array(text, s, nodes, pool, depth); } else { };
    if (c == u8(34)) { return parse_string(text, s, nodes, pool); } else { };
    if (c == u8(45) || is_digit(c)) { return parse_number(text, s, nodes); } else { };
    parse_literal(text, s, nodes, c)
}

fn failure_of(state: State) -> ParseFailure {
    let at = state@error_at;
    if (state@error == error_number()) { return ParseFailure::Number(at); } else { };
    if (state@error == error_text()) { return ParseFailure::Text(at); } else { };
    if (state@error == error_depth()) { return ParseFailure::TooDeep(at); } else { };
    if (state@error == error_room()) { return ParseFailure::NoRoom(at); } else { };
    ParseFailure::Syntax(at)
}

fn parse_into(text: span<read,u8>, d: ref<write,Document>) -> State {
    let state = State { at: usize(0), nodes: usize(0), pool: usize(0), error: u8(0), error_at: usize(0) };
    loan_write(state) { |s|
        let root = parse_value(text, s, array_span(d@nodes), array_span(d@pool), u32(24));
        store(d@root, root);
        skip_space(text, s);
        if (!failed(s) && read(s@at) < len(text)) {
            let ignored = set_error(s, error_syntax());
        } else { };
    };
    store(d@node_count, state@nodes);
    store(d@pool_used, state@pool);
    state
}

fn new_document(nodes: usize, pool: usize) -> Option<Document> {
    match try_heap_array<Node>(nodes) {
        None => { Option<Document>::None },
        Some(node_array) => {
            match try_heap_array<u8>(pool) {
                None => { release_heap(node_array); Option<Document>::None },
                Some(pool_array) => {
                    Option<Document>::Some(Document {
                        nodes: node_array,
                        node_count: usize(0),
                        pool: pool_array,
                        pool_used: usize(0),
                        root: nothing()
                    })
                },
            }
        },
    }
}

fn end_document(d: Document) -> unit {
    let Document { nodes, node_count, pool, pool_used, root } = d;
    release_heap(pool);
    release_heap(nodes);
}

fn parse(text: span<read,u8>, room: usize) -> Parsed {
    match new_document(room, len(text)) {
        None => { Parsed::Bad(ParseFailure::NoMemory) },
        Some(d) => {
            let state = loan_write(d) { |w| parse_into(text, w) };
            if (state@error == u8(0)) { Parsed::Good(d) } else {
                end_document(d);
                Parsed::Bad(failure_of(state))
            }
        },
    }
}

fn same_bytes(a: span<read,u8>, b: span<read,u8>) -> bool {
    if (len(a) != len(b)) { return false; } else { };
    loop (i = usize(0)) {
        if (i < len(a) && i < len(b)) {
            if (read(element(a, i)) == read(element(b, i))) { continue(i + usize(1)); } else { break false; }
        } else { break true; }
    }
}

fn slice_is(pool: span<read,u8>, start: usize, size: usize, want: span<read,u8>) -> bool {
    if (start <= len(pool) && size <= len(pool) - start) {
        same_bytes(subspan(pool, start, size), want)
    } else { false }
}

fn find_member(nodes: span<read,Node>, pool: span<read,u8>, parent: usize, name: span<read,u8>) -> usize {
    if (parent >= len(nodes)) { return nothing(); } else { };
    let owner = read(element(nodes, parent));
    if (owner@kind != kind_object()) { return nothing(); } else { };
    loop (at = owner@child) {
        if (at < len(nodes)) {
            let node = read(element(nodes, at));
            if (slice_is(pool, node@name_start, node@name_size, name)) { break at; } else { continue(node@next); }
        } else { break nothing(); }
    }
}

fn nth_child(nodes: span<read,Node>, parent: usize, index: usize) -> usize {
    if (parent >= len(nodes)) { return nothing(); } else { };
    let owner = read(element(nodes, parent));
    if (owner@kind != kind_array()) { return nothing(); } else { };
    loop (at = owner@child, left = index) {
        if (at < len(nodes) && left > usize(0)) {
            let node = read(element(nodes, at));
            continue(node@next, left - usize(1));
        } else { break at; }
    }
}

fn index_in(part: span<read,u8>) -> Option<usize> {
    if (len(part) == usize(0) || len(part) > usize(6)) { return Option<usize>::None; } else { };
    loop (i = usize(0), value = usize(0)) {
        if (i < len(part)) {
            let c = read(element(part, i));
            if (c < u8(48) || c > u8(57)) { break Option<usize>::None; } else { };
            assert(value <= usize(1000000));
            continue(i + usize(1), value * usize(10) + usize(c - u8(48)));
        } else { break Option<usize>::Some(value); }
    }
}

fn part_size(path: span<read,u8>, start: usize) -> usize {
    if (start > len(path)) { return usize(0); } else { };
    let rest = len(path) - start;
    loop (size = usize(0)) {
        if (size < rest) {
            if (read(element(path, start + size)) == u8(46)) { break size; } else { continue(size + usize(1)); }
        } else { break size; }
    }
}

fn lookup(d: ref<read,Document>, path: span<read,u8>) -> usize {
    let nodes = array_span(d@nodes);
    let pool = array_span(d@pool);
    loop (at = read(d@root), start = usize(0)) {
        if (start < len(path) && at < len(nodes)) {
            let size = part_size(path, start);
            assert(size <= len(path) - start);
            let part = subspan(path, start, size);
            let next = match index_in(part) {
                Some(index) => { nth_child(nodes, at, index) },
                None => { find_member(nodes, pool, at, part) },
            };
            let end = start + size;
            if (end < len(path)) { continue(next, end + usize(1)); } else { break next; }
        } else { break at; }
    }
}

fn number_at(d: ref<read,Document>, path: span<read,u8>, missing: i64) -> i64 {
    let nodes = array_span(d@nodes);
    let at = lookup(d, path);
    if (at < len(nodes)) {
        let node = read(element(nodes, at));
        if (node@kind == kind_number()) { node@number } else { missing }
    } else { missing }
}

fn text_is(d: ref<read,Document>, path: span<read,u8>, want: span<read,u8>) -> bool {
    let nodes = array_span(d@nodes);
    let at = lookup(d, path);
    if (at < len(nodes)) {
        let node = read(element(nodes, at));
        node@kind == kind_string() && slice_is(array_span(d@pool), node@text_start, node@text_size, want)
    } else { false }
}

fn limited_sum(a: i64, b: i64) -> i64 {
    let limit = i64(4000000000000000000);
    if (a > limit || b > limit || a < i64(-4000000000000000000) || b < i64(-4000000000000000000)) { limit } else { a + b }
}

fn sum_numbers(nodes: span<read,Node>, at: usize, depth: u32) -> i64 {
    if (at >= len(nodes) || depth == u32(0)) { return i64(0); } else { };
    let node = read(element(nodes, at));
    if (node@kind == kind_number()) { return node@number; } else { };
    loop (child = node@child, sum = i64(0)) {
        if (child < len(nodes)) {
            let one = read(element(nodes, child));
            continue(one@next, limited_sum(sum, sum_numbers(nodes, child, depth - u32(1))));
        } else { break sum; }
    }
}

fn deepest(nodes: span<read,Node>, at: usize, above: u32) -> u32 {
    if (at >= len(nodes) || above >= u32(100)) { return above; } else { };
    let node = read(element(nodes, at));
    let here = above + u32(1);
    loop (child = node@child, most = here) {
        if (child < len(nodes)) {
            let one = read(element(nodes, child));
            let below = deepest(nodes, child, here);
            continue(one@next, if (below > most) { below } else { most });
        } else { break most; }
    }
}

fn count_if(count: usize, yes: bool) -> usize {
    if (yes && count < usize(1000000)) { count + usize(1) } else { count }
}

fn add_kind(t: Tally, kind: u8) -> Tally {
    let known = kind == kind_object() || kind == kind_array() || kind == kind_string() || kind == kind_number();
    Tally {
        objects: count_if(t@objects, kind == kind_object()),
        arrays: count_if(t@arrays, kind == kind_array()),
        strings: count_if(t@strings, kind == kind_string()),
        numbers: count_if(t@numbers, kind == kind_number()),
        others: count_if(t@others, !known)
    }
}

fn tally(d: ref<read,Document>) -> Tally {
    let nodes = array_span(d@nodes);
    loop (i = usize(0), t = Tally { objects: usize(0), arrays: usize(0), strings: usize(0), numbers: usize(0), others: usize(0) }) {
        if (i < read(d@node_count) && i < len(nodes)) {
            let node = read(element(nodes, i));
            continue(i + usize(1), add_kind(t, node@kind));
        } else { break t; }
    }
}

fn put(out: span<write,u8>, o: ref<write,Output>, c: u8) -> unit {
    let at = read(o@used);
    if (at < len(out)) {
        store(element(out, at), c);
        store(o@used, at + usize(1));
    } else { store(o@full, true); }
}

fn put_all(out: span<write,u8>, o: ref<write,Output>, piece: span<read,u8>) -> unit {
    loop (i = usize(0)) {
        if (i < len(piece)) {
            put(out, o, read(element(piece, i)));
            continue(i + usize(1));
        } else { break unit; }
    }
}

fn new_line(out: span<write,u8>, o: ref<write,Output>, indent: usize) -> unit {
    if (!read(o@pretty)) { return unit; } else { };
    put(out, o, u8(10));
    loop (i = usize(0)) {
        if (i < indent) {
            put(out, o, u8(32));
            put(out, o, u8(32));
            continue(i + usize(1));
        } else { break unit; }
    }
}

fn put_text(out: span<write,u8>, o: ref<write,Output>, pool: span<read,u8>, start: usize, size: usize) -> unit {
    if (start > len(pool) || size > len(pool) - start) { return unit; } else { };
    let text = subspan(pool, start, size);
    put(out, o, u8(34));
    loop (i = usize(0)) {
        if (i < len(text)) {
            let c = read(element(text, i));
            if (c == u8(10)) { put(out, o, u8(92)); put(out, o, u8(110)); } else {
                if (c == u8(9)) { put(out, o, u8(92)); put(out, o, u8(116)); } else {
                    if (c == u8(34) || c == u8(92)) { put(out, o, u8(92)); } else { };
                    put(out, o, c);
                }
            };
            continue(i + usize(1));
        } else { break unit; }
    };
    put(out, o, u8(34));
}

fn put_whole(out: span<write,u8>, o: ref<write,Output>, value: u64, divisor: u64) -> unit {
    loop (scale = divisor, started = false) {
        if (scale == u64(0)) { break unit; } else {
            let digit = value / scale % u64(10);
            let show = started || digit != u64(0) || scale == u64(1);
            if (show) { put(out, o, u8(digit) + u8(48)); } else { };
            continue(scale / u64(10), show);
        }
    }
}

fn put_number(out: span<write,u8>, o: ref<write,Output>, value: i64) -> unit {
    if (value == i64(-9223372036854775808)) { store(o@full, true); return unit; } else { };
    if (value < i64(0)) { put(out, o, u8(45)); } else { };
    let size = if (value < i64(0)) { u64(i64(0) - value) } else { u64(value) };
    put_whole(out, o, size / u64(1000), u64(10000000000000000));
    let rest = size % u64(1000);
    if (rest == u64(0)) { return unit; } else { };
    put(out, o, u8(46));
    put(out, o, u8(rest / u64(100)) + u8(48));
    if (rest % u64(100) == u64(0)) { return unit; } else { };
    put(out, o, u8(rest / u64(10) % u64(10)) + u8(48));
    if (rest % u64(10) == u64(0)) { return unit; } else { };
    put(out, o, u8(rest % u64(10)) + u8(48));
}

fn write_children(out: span<write,u8>, o: ref<write,Output>, nodes: span<read,Node>, pool: span<read,u8>, parent: Node, depth: u32, indent: usize) -> unit {
    if (depth == u32(0) || indent > usize(100)) { store(o@full, true); return unit; } else { };
    let named = parent@kind == kind_object();
    loop (at = parent@child, first = true) {
        if (at < len(nodes)) {
            let node = read(element(nodes, at));
            if (first) { } else { put(out, o, u8(44)); };
            new_line(out, o, indent + usize(1));
            if (named) {
                put_text(out, o, pool, node@name_start, node@name_size);
                put(out, o, u8(58));
                if (read(o@pretty)) { put(out, o, u8(32)); } else { };
            } else { };
            write_value(out, o, nodes, pool, at, depth - u32(1), indent + usize(1));
            continue(node@next, false);
        } else { break unit; }
    };
    if (parent@children > usize(0)) { new_line(out, o, indent); } else { };
}

fn write_value(out: span<write,u8>, o: ref<write,Output>, nodes: span<read,Node>, pool: span<read,u8>, at: usize, depth: u32, indent: usize) -> unit {
    if (at >= len(nodes) || depth == u32(0)) { store(o@full, true); return unit; } else { };
    let null_word = Array<u8,4>{u8(110), u8(117), u8(108), u8(108)};
    let true_word = Array<u8,4>{u8(116), u8(114), u8(117), u8(101)};
    let false_word = Array<u8,5>{u8(102), u8(97), u8(108), u8(115), u8(101)};
    let node = read(element(nodes, at));
    let kind = node@kind;
    if (kind == kind_null()) { loan_read(null_word) { |r| put_all(out, o, array_span(r)) }; } else { };
    if (kind == kind_true()) { loan_read(true_word) { |r| put_all(out, o, array_span(r)) }; } else { };
    if (kind == kind_false()) { loan_read(false_word) { |r| put_all(out, o, array_span(r)) }; } else { };
    if (kind == kind_number()) { put_number(out, o, node@number); } else { };
    if (kind == kind_string()) { put_text(out, o, pool, node@text_start, node@text_size); } else { };
    if (kind == kind_array()) {
        put(out, o, u8(91));
        write_children(out, o, nodes, pool, node, depth, indent);
        put(out, o, u8(93));
    } else { };
    if (kind == kind_object()) {
        put(out, o, u8(123));
        write_children(out, o, nodes, pool, node, depth, indent);
        put(out, o, u8(125));
    } else { };
}

fn write_document(d: ref<read,Document>, out: span<write,u8>, pretty: bool) -> Option<usize> {
    let output = Output { used: usize(0), full: false, pretty: pretty };
    loan_write(output) { |o|
        write_value(out, o, array_span(d@nodes), array_span(d@pool), read(d@root), u32(50), usize(0))
    };
    if (output@full) { Option<usize>::None } else { Option<usize>::Some(output@used) }
}

fn writes_as(d: ref<read,Document>, pretty: bool, want: span<read,u8>) -> bool {
    match try_heap_array<u8>(usize(512)) {
        None => { false },
        Some(buffer) => {
            let same = loan_write(buffer) { |w|
                let out = array_span(w);
                match write_document(d, out, pretty) {
                    None => { false },
                    Some(size) => { slice_is(out, usize(0), size, want) },
                }
            };
            release_heap(buffer);
            same
        },
    }
}

fn failure_code(f: ParseFailure) -> usize {
    let kind = match f {
        Syntax(at) => { usize(1000) },
        Number(at) => { usize(2000) },
        Text(at) => { usize(3000) },
        TooDeep(at) => { usize(4000) },
        NoRoom(at) => { usize(5000) },
        NoMemory => { usize(6000) },
    };
    let place = match f {
        Syntax(at) => { at },
        Number(at) => { at },
        Text(at) => { at },
        TooDeep(at) => { at },
        NoRoom(at) => { at },
        NoMemory => { usize(0) },
    };
    if (place < usize(1000)) { kind + place } else { kind }
}

fn code_of(text: span<read,u8>, room: usize) -> usize {
    match parse(text, room) {
        Good(d) => { end_document(d); usize(0) },
        Bad(f) => { failure_code(f) },
    }
}

fn check_queries(d: ref<read,Document>) -> unit {
    let price_path = Array<u8,13>{
        u8(105), u8(116), u8(101), u8(109), u8(115), u8(46), u8(49), u8(46), u8(112), u8(114), u8(105), u8(99), u8(101)
    };
    let name_path = Array<u8,12>{
        u8(105), u8(116), u8(101), u8(109), u8(115), u8(46), u8(48), u8(46), u8(110), u8(97), u8(109), u8(101)
    };
    let missing_path = Array<u8,12>{
        u8(105), u8(116), u8(101), u8(109), u8(115), u8(46), u8(50), u8(46), u8(110), u8(97), u8(109), u8(101)
    };
    let name = Array<u8,9>{u8(98), u8(111), u8(108), u8(116), u8(32), u8(34), u8(77), u8(52), u8(34)};
    let price = loan_read(price_path) { |p| number_at(d, array_span(p), i64(-1)) };
    assert(price == i64(-12500));
    let found = loan_read(name_path) { |p| loan_read(name) { |n| text_is(d, array_span(p), array_span(n)) } };
    assert(found);
    let missing = loan_read(missing_path) { |p| loan_read(name) { |n| text_is(d, array_span(p), array_span(n)) } };
    assert(!missing);
    let sum = sum_numbers(array_span(d@nodes), read(d@root), u32(30));
    assert(sum == i64(-9445));
    let depth = deepest(array_span(d@nodes), read(d@root), u32(0));
    assert(depth == u32(4));
    let kinds = tally(d);
    assert(kinds@objects == usize(3) && kinds@arrays == usize(2) && kinds@strings == usize(2));
    assert(kinds@numbers == usize(3) && kinds@others == usize(2));
}

fn check_writing(d: ref<read,Document>) -> unit {
    let compact = Array<u8,126>{
        u8(123), u8(34), u8(105), u8(116), u8(101), u8(109), u8(115), u8(34), u8(58), u8(91), u8(123), u8(34), u8(110), u8(97), u8(109), u8(101),
        u8(34), u8(58), u8(34), u8(98), u8(111), u8(108), u8(116), u8(32), u8(92), u8(34), u8(77), u8(52), u8(92), u8(34), u8(34), u8(44),
        u8(34), u8(112), u8(114), u8(105), u8(99), u8(101), u8(34), u8(58), u8(51), u8(46), u8(48), u8(53), u8(125), u8(44), u8(123), u8(34),
        u8(110), u8(97), u8(109), u8(101), u8(34), u8(58), u8(34), u8(115), u8(97), u8(119), u8(92), u8(110), u8(34), u8(44), u8(34), u8(112),
        u8(114), u8(105), u8(99), u8(101), u8(34), u8(58), u8(45), u8(49), u8(50), u8(46), u8(53), u8(125), u8(93), u8(44), u8(34), u8(99),
        u8(111), u8(117), u8(110), u8(116), u8(34), u8(58), u8(48), u8(46), u8(48), u8(48), u8(53), u8(44), u8(34), u8(111), u8(112), u8(101),
        u8(110), u8(34), u8(58), u8(116), u8(114), u8(117), u8(101), u8(44), u8(34), u8(110), u8(111), u8(116), u8(101), u8(34), u8(58), u8(110),
        u8(117), u8(108), u8(108), u8(44), u8(34), u8(116), u8(97), u8(103), u8(115), u8(34), u8(58), u8(91), u8(93), u8(125)
    };
    let small = loan_read(compact) { |c| writes_as(d, false, array_span(c)) };
    assert(small);
}

fn check_pretty() -> unit {
    let source = Array<u8,28>{
        u8(123), u8(34), u8(97), u8(34), u8(58), u8(91), u8(49), u8(44), u8(123), u8(34), u8(98), u8(34), u8(58), u8(102), u8(97), u8(108),
        u8(115), u8(101), u8(125), u8(93), u8(44), u8(34), u8(99), u8(34), u8(58), u8(123), u8(125), u8(125)
    };
    let pretty = Array<u8,63>{
        u8(123), u8(10), u8(32), u8(32), u8(34), u8(97), u8(34), u8(58), u8(32), u8(91), u8(10), u8(32), u8(32), u8(32), u8(32), u8(49),
        u8(44), u8(10), u8(32), u8(32), u8(32), u8(32), u8(123), u8(10), u8(32), u8(32), u8(32), u8(32), u8(32), u8(32), u8(34), u8(98),
        u8(34), u8(58), u8(32), u8(102), u8(97), u8(108), u8(115), u8(101), u8(10), u8(32), u8(32), u8(32), u8(32), u8(125), u8(10), u8(32),
        u8(32), u8(93), u8(44), u8(10), u8(32), u8(32), u8(34), u8(99), u8(34), u8(58), u8(32), u8(123), u8(125), u8(10), u8(125)
    };
    let ok = loan_read(source) { |s|
        loan_read(pretty) { |p|
            match parse(array_span(s), usize(10)) {
                Bad(f) => { false },
                Good(d) => {
                    let same = loan_read(d) { |r| writes_as(r, true, array_span(p)) };
                    end_document(d);
                    same
                },
            }
        }
    };
    assert(ok);
}

fn check_failures() -> unit {
    let comma = Array<u8,10>{u8(91), u8(49), u8(44), u8(32), u8(50), u8(44), u8(44), u8(32), u8(51), u8(93)};
    let number = Array<u8,9>{u8(123), u8(34), u8(97), u8(34), u8(58), u8(32), u8(49), u8(46), u8(125)};
    let open = Array<u8,5>{u8(91), u8(34), u8(97), u8(98), u8(99)};
    let extra = Array<u8,5>{u8(91), u8(93), u8(32), u8(91), u8(93)};
    let deep = Array<u8,52>{
        u8(91), u8(91), u8(91), u8(91), u8(91), u8(91), u8(91), u8(91), u8(91), u8(91), u8(91), u8(91), u8(91), u8(91), u8(91), u8(91),
        u8(91), u8(91), u8(91), u8(91), u8(91), u8(91), u8(91), u8(91), u8(91), u8(91), u8(93), u8(93), u8(93), u8(93), u8(93), u8(93),
        u8(93), u8(93), u8(93), u8(93), u8(93), u8(93), u8(93), u8(93), u8(93), u8(93), u8(93), u8(93), u8(93), u8(93), u8(93), u8(93),
        u8(93), u8(93), u8(93), u8(93)
    };
    let a = loan_read(comma) { |r| code_of(array_span(r), usize(20)) };
    let b = loan_read(number) { |r| code_of(array_span(r), usize(20)) };
    let c = loan_read(open) { |r| code_of(array_span(r), usize(20)) };
    let d = loan_read(extra) { |r| code_of(array_span(r), usize(20)) };
    let e = loan_read(deep) { |r| code_of(array_span(r), usize(40)) };
    let f = loan_read(comma) { |r| code_of(array_span(r), usize(2)) };
    assert(a == usize(1006));
    assert(b == usize(2008));
    assert(c == usize(3005));
    assert(d == usize(1003));
    assert(e == usize(4024));
    assert(f == usize(5005));
}

fn main() -> unit {
    let text = Array<u8,152>{
        u8(123), u8(32), u8(34), u8(105), u8(116), u8(101), u8(109), u8(115), u8(34), u8(58), u8(32), u8(91), u8(32), u8(123), u8(34), u8(110),
        u8(97), u8(109), u8(101), u8(34), u8(58), u8(32), u8(34), u8(98), u8(111), u8(108), u8(116), u8(32), u8(92), u8(34), u8(77), u8(52),
        u8(92), u8(34), u8(34), u8(44), u8(32), u8(34), u8(112), u8(114), u8(105), u8(99), u8(101), u8(34), u8(58), u8(32), u8(51), u8(46),
        u8(48), u8(53), u8(125), u8(44), u8(10), u8(32), u8(123), u8(34), u8(110), u8(97), u8(109), u8(101), u8(34), u8(58), u8(32), u8(34),
        u8(115), u8(97), u8(119), u8(92), u8(110), u8(34), u8(44), u8(32), u8(34), u8(112), u8(114), u8(105), u8(99), u8(101), u8(34), u8(58),
        u8(32), u8(45), u8(49), u8(50), u8(46), u8(53), u8(48), u8(48), u8(125), u8(32), u8(93), u8(44), u8(10), u8(32), u8(34), u8(99),
        u8(111), u8(117), u8(110), u8(116), u8(34), u8(58), u8(32), u8(48), u8(46), u8(48), u8(48), u8(53), u8(44), u8(32), u8(34), u8(111),
        u8(112), u8(101), u8(110), u8(34), u8(58), u8(32), u8(116), u8(114), u8(117), u8(101), u8(44), u8(32), u8(34), u8(110), u8(111), u8(116),
        u8(101), u8(34), u8(58), u8(32), u8(110), u8(117), u8(108), u8(108), u8(44), u8(32), u8(34), u8(116), u8(97), u8(103), u8(115), u8(34),
        u8(58), u8(32), u8(91), u8(32), u8(93), u8(32), u8(125), u8(10)
    };
    let parsed = loan_read(text) { |r| parse(array_span(r), usize(32)) };
    match parsed {
        Bad(f) => { assert(false); },
        Good(d) => {
            loan_read(d) { |r|
                check_queries(r);
                check_writing(r);
            };
            end_document(d);
        },
    };
    check_pretty();
    check_failures();
}
