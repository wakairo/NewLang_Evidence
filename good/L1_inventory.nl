struct Item { code: u32, quantity: u32, price: u32, received: u32, shipped: u32, name_size: usize }
struct Move { line: usize, code: u32, amount: u32, incoming: bool }
struct Ledger {
    items: HeapArray<Item>,
    item_count: usize,
    names: HeapArray<u8>,
    moves: HeapArray<Move>,
    move_count: usize,
    errors: HeapArray<u32>,
    days: u32
}
struct Text { data: HeapArray<u8>, used: usize }
struct Field { start: usize, size: usize }
struct Totals { quantity: u64, value: u64, incoming: u64, outgoing: u64 }

sum LineError {
    UnknownCommand,
    MissingField,
    ExtraField,
    BadNumber,
    BadName,
    UnknownItem,
    DuplicateItem,
    Shortage,
    TooMuch,
    TableFull,
}

fn name_room() -> usize {
    usize(12)
}

fn error_kinds() -> usize {
    usize(10)
}

fn error_index(e: LineError) -> usize {
    match e {
        UnknownCommand => { usize(0) },
        MissingField => { usize(1) },
        ExtraField => { usize(2) },
        BadNumber => { usize(3) },
        BadName => { usize(4) },
        UnknownItem => { usize(5) },
        DuplicateItem => { usize(6) },
        Shortage => { usize(7) },
        TooMuch => { usize(8) },
        TableFull => { usize(9) },
    }
}

fn success() -> Result<u32,LineError> {
    Result<u32,LineError>::Ok(u32(0))
}

fn failure(e: LineError) -> Result<u32,LineError> {
    Result<u32,LineError>::Err(e)
}

fn new_text(room: usize) -> Option<Text> {
    match try_heap_array<u8>(room) {
        None => { Option<Text>::None },
        Some(data) => { Option<Text>::Some(Text { data: data, used: usize(0) }) },
    }
}

fn end_text(t: Text) -> unit {
    let Text { data, used } = t;
    release_heap(data)
}

fn reserve(t: ref<write,Text>, need: usize) -> bool {
    if (need <= len(array_span(t@data))) { return true; } else { };
    if (need > usize(100000000)) { return false; } else { };
    match try_heap_array<u8>(need * usize(2)) {
        None => { false },
        Some(bigger) => {
            let copied = loan_write(bigger) { |w|
                let to = array_span(w);
                let from = array_span(t@data);
                if (len(from) <= len(to)) {
                    copy_elements(subspan(to, usize(0), len(from)), from);
                    true
                } else { false }
            };
            if (copied) {
                release_heap(replace(t@data, bigger));
                true
            } else {
                release_heap(bigger);
                false
            }
        },
    }
}

fn append(t: ref<write,Text>, piece: span<read,u8>) -> bool {
    let used = read(t@used);
    if (used > usize(100000000) || len(piece) > usize(100000000)) { return false; } else { };
    let end = used + len(piece);
    if (!reserve(t, end)) { return false; } else { };
    let all = array_span(t@data);
    if (used <= len(all) && len(piece) <= len(all) - used) {
        copy_elements(subspan(all, used, len(piece)), piece);
        store(t@used, end);
        true
    } else { false }
}

fn append_byte(t: ref<write,Text>, c: u8) -> bool {
    let one = Array<u8,1>{c};
    loan_read(one) { |r| append(t, array_span(r)) }
}

fn append_repeated(t: ref<write,Text>, c: u8, count: usize) -> bool {
    loop (i = usize(0)) {
        if (i < count) {
            if (append_byte(t, c)) { continue(i + usize(1)); } else { break false; }
        } else { break true; }
    }
}

fn digits_of(value: u64) -> usize {
    loop (rest = value / u64(10), count = usize(1)) {
        if (rest == u64(0) || count >= usize(20)) { break count; } else {
            continue(rest / u64(10), count + usize(1));
        }
    }
}

fn write_digits(out: span<write,u8>, value: u64) -> unit {
    loop (left = len(out), rest = value) {
        if (left > usize(0) && left <= len(out)) {
            let at = left - usize(1);
            store(element(out, at), u8(rest % u64(10)) + u8(48));
            continue(at, rest / u64(10));
        } else { break unit; }
    }
}

fn append_number(t: ref<write,Text>, value: u64, width: usize) -> bool {
    let size = digits_of(value);
    let padded = if (size < width) { append_repeated(t, u8(32), width - size) } else { true };
    if (!padded || size > usize(20)) { return false; } else { };
    let digits = Array<u8,20>{
        u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0),
        u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0)
    };
    loan_write(digits) { |w|
        let part = subspan(array_span(w), usize(0), size);
        write_digits(part, value);
        append(t, part)
    }
}

fn is_blank(c: u8) -> bool {
    c == u8(32) || c == u8(9)
}

fn next_field(line: span<read,u8>, from: usize) -> Field {
    let start = loop (i = from) {
        if (i < len(line)) {
            if (is_blank(read(element(line, i)))) { continue(i + usize(1)); } else { break i; }
        } else { break len(line); }
    };
    loop (size = usize(0)) {
        assert(start <= len(line));
        if (size < len(line) - start) {
            if (is_blank(read(element(line, start + size)))) {
                break Field { start: start, size: size };
            } else { continue(size + usize(1)); }
        } else { break Field { start: start, size: size }; }
    }
}

fn after(f: Field) -> usize {
    let start = f@start;
    let size = f@size;
    if (start < usize(1000000000) && size < usize(1000000000)) { start + size } else { usize(2000000000) }
}

fn parse_number(line: span<read,u8>, f: Field) -> Result<u32,LineError> {
    let start = f@start;
    let size = f@size;
    if (size == usize(0)) { return failure(LineError::MissingField); } else { };
    if (start > len(line) || size > len(line) - start) { return failure(LineError::MissingField); } else { };
    let digits = subspan(line, start, size);
    loop (i = usize(0), value = u64(0)) {
        if (i < len(digits)) {
            let c = read(element(digits, i));
            if (c < u8(48) || c > u8(57)) { break failure(LineError::BadNumber); } else { };
            if (value > u64(1000000000)) { break failure(LineError::BadNumber); } else { };
            continue(i + usize(1), value * u64(10) + u64(c - u8(48)));
        } else {
            break if (value <= u64(1000000000)) {
                Result<u32,LineError>::Ok(u32(value))
            } else { failure(LineError::BadNumber) };
        }
    }
}

fn no_more(line: span<read,u8>, from: usize) -> bool {
    let rest = next_field(line, from);
    rest@size == usize(0)
}

fn find_item(items: span<read,Item>, code: u32) -> Option<usize> {
    loop (i = usize(0)) {
        if (i < len(items)) {
            let item = read(element(items, i));
            if (item@code == code) { break Option<usize>::Some(i); } else { continue(i + usize(1)); }
        } else { break Option<usize>::None; }
    }
}

fn find_in_ledger(l: ref<read,Ledger>, code: u32) -> Option<usize> {
    let items = array_span(l@items);
    let count = read(l@item_count);
    if (count <= len(items)) { find_item(subspan(items, usize(0), count), code) } else { Option<usize>::None }
}

fn record_move(l: ref<write,Ledger>, line: usize, code: u32, amount: u32, incoming: bool) -> bool {
    let moves = array_span(l@moves);
    let at = read(l@move_count);
    if (at < len(moves)) {
        store(element(moves, at), Move { line: line, code: code, amount: amount, incoming: incoming });
        store(l@move_count, at + usize(1));
        true
    } else { false }
}

fn store_name(l: ref<write,Ledger>, item: usize, name: span<read,u8>) -> bool {
    let names = array_span(l@names);
    if (item >= usize(1000) || len(name) > name_room() || len(name) > usize(12)) { return false; } else { };
    let start = item * usize(12);
    if (start <= len(names) && usize(12) <= len(names) - start) {
        copy_elements(subspan(names, start, len(name)), name);
        true
    } else { false }
}

fn define_item(l: ref<write,Ledger>, line: span<read,u8>, from: usize) -> Result<u32,LineError> {
    let code_field = next_field(line, from);
    let name_field = next_field(line, after(code_field));
    let quantity_field = next_field(line, after(name_field));
    let price_field = next_field(line, after(quantity_field));
    let code = match parse_number(line, code_field) { Err(e) => { return failure(e); }, Ok(v) => { v }, };
    let quantity = match parse_number(line, quantity_field) { Err(e) => { return failure(e); }, Ok(v) => { v }, };
    let price = match parse_number(line, price_field) { Err(e) => { return failure(e); }, Ok(v) => { v }, };
    if (!no_more(line, after(price_field))) { return failure(LineError::ExtraField); } else { };
    match find_in_ledger(l, code) {
        Some(at) => { return failure(LineError::DuplicateItem); },
        None => { },
    };
    let start = name_field@start;
    let size = name_field@size;
    if (start > len(line) || size > len(line) - start || size > name_room()) {
        return failure(LineError::BadName);
    } else { };
    let at = read(l@item_count);
    let items = array_span(l@items);
    if (at >= len(items)) { return failure(LineError::TableFull); } else { };
    if (!store_name(l, at, subspan(line, start, size))) { return failure(LineError::BadName); } else { };
    store(element(items, at), Item {
        code: code,
        quantity: quantity,
        price: price,
        received: u32(0),
        shipped: u32(0),
        name_size: size
    });
    store(l@item_count, at + usize(1));
    success()
}

fn receive(item: ref<write,Item>, amount: u32) -> Result<u32,LineError> {
    let now = read(item@quantity);
    let received = read(item@received);
    if (now > u32(2000000000) || amount > u32(2000000000) || received > u32(2000000000)) {
        return failure(LineError::TooMuch);
    } else { };
    store(item@quantity, now + amount);
    store(item@received, received + amount);
    success()
}

fn ship(item: ref<write,Item>, amount: u32) -> Result<u32,LineError> {
    let now = read(item@quantity);
    let shipped = read(item@shipped);
    if (amount > now) { return failure(LineError::Shortage); } else { };
    if (shipped > u32(2000000000) || amount > u32(2000000000)) { return failure(LineError::TooMuch); } else { };
    store(item@quantity, now - amount);
    store(item@shipped, shipped + amount);
    success()
}

fn move_stock(l: ref<write,Ledger>, line: span<read,u8>, from: usize, number: usize, incoming: bool) -> Result<u32,LineError> {
    let code_field = next_field(line, from);
    let amount_field = next_field(line, after(code_field));
    let code = match parse_number(line, code_field) { Err(e) => { return failure(e); }, Ok(v) => { v }, };
    let amount = match parse_number(line, amount_field) { Err(e) => { return failure(e); }, Ok(v) => { v }, };
    if (!no_more(line, after(amount_field))) { return failure(LineError::ExtraField); } else { };
    let at = match find_in_ledger(l, code) {
        None => { return failure(LineError::UnknownItem); },
        Some(found) => { found },
    };
    let items = array_span(l@items);
    assert(at < len(items));
    let item = element(items, at);
    let result = if (incoming) { receive(item, amount) } else { ship(item, amount) };
    match result {
        Err(e) => { failure(e) },
        Ok(v) => {
            if (record_move(l, number, code, amount, incoming)) { success() } else { failure(LineError::TableFull) }
        },
    }
}

fn change_price(l: ref<write,Ledger>, line: span<read,u8>, from: usize) -> Result<u32,LineError> {
    let code_field = next_field(line, from);
    let price_field = next_field(line, after(code_field));
    let code = match parse_number(line, code_field) { Err(e) => { return failure(e); }, Ok(v) => { v }, };
    let price = match parse_number(line, price_field) { Err(e) => { return failure(e); }, Ok(v) => { v }, };
    if (!no_more(line, after(price_field))) { return failure(LineError::ExtraField); } else { };
    match find_in_ledger(l, code) {
        None => { failure(LineError::UnknownItem) },
        Some(at) => {
            let items = array_span(l@items);
            assert(at < len(items));
            let item = element(items, at);
            store(item@price, price);
            success()
        },
    }
}

fn close_day(l: ref<write,Ledger>, line: span<read,u8>, from: usize) -> Result<u32,LineError> {
    if (!no_more(line, from)) { return failure(LineError::ExtraField); } else { };
    let days = read(l@days);
    if (days >= u32(100000)) { return failure(LineError::TooMuch); } else { };
    store(l@days, days + u32(1));
    success()
}

fn apply_line(l: ref<write,Ledger>, line: span<read,u8>, number: usize) -> Result<u32,LineError> {
    let command = next_field(line, usize(0));
    if (command@size == usize(0)) { return success(); } else { };
    let start = command@start;
    if (start >= len(line)) { return success(); } else { };
    let c = read(element(line, start));
    if (c == u8(35)) { return success(); } else { };
    if (command@size != usize(1)) { return failure(LineError::UnknownCommand); } else { };
    let rest = after(command);
    if (c == u8(73)) { return define_item(l, line, rest); } else { };
    if (c == u8(82)) { return move_stock(l, line, rest, number, true); } else { };
    if (c == u8(83)) { return move_stock(l, line, rest, number, false); } else { };
    if (c == u8(80)) { return change_price(l, line, rest); } else { };
    if (c == u8(67)) { return close_day(l, line, rest); } else { };
    failure(LineError::UnknownCommand)
}

fn count_error(l: ref<write,Ledger>, e: LineError) -> unit {
    let errors = array_span(l@errors);
    let at = error_index(e);
    if (at < len(errors)) {
        let old = read(element(errors, at));
        if (old < u32(4000000000)) { store(element(errors, at), old + u32(1)); } else { };
    } else { };
}

fn line_size(text: span<read,u8>, start: usize) -> usize {
    if (start > len(text)) { return usize(0); } else { };
    let rest = len(text) - start;
    loop (size = usize(0)) {
        if (size < rest) {
            if (read(element(text, start + size)) == u8(10)) { break size; } else { continue(size + usize(1)); }
        } else { break size; }
    }
}

fn apply_all(l: ref<write,Ledger>, text: span<read,u8>) -> usize {
    loop (start = usize(0), number = usize(1)) {
        if (start < len(text)) {
            let size = line_size(text, start);
            assert(size <= len(text) - start && number <= start + usize(1));
            match apply_line(l, subspan(text, start, size), number) {
                Ok(v) => { },
                Err(e) => { count_error(l, e); },
            };
            let end = start + size;
            if (end < len(text)) {
                continue(end + usize(1), number + usize(1));
            } else { break number; }
        } else { break number - usize(1); }
    }
}

fn item_value(item: Item) -> u64 {
    u64(item@quantity) * u64(item@price)
}

fn ranks_before(items: span<read,Item>, a: usize, b: usize) -> bool {
    assert(a < len(items) && b < len(items));
    let left = read(element(items, a));
    let right = read(element(items, b));
    let left_value = item_value(left);
    let right_value = item_value(right);
    if (left_value == right_value) { left@code < right@code } else { left_value > right_value }
}

fn place_in_order(items: span<read,Item>, order: span<write,usize>, at: usize) -> unit {
    loop (i = at) {
        if (i > usize(0) && i < len(order)) {
            let here = element(order, i);
            let before = element(order, i - usize(1));
            if (ranks_before(items, read(here), read(before))) {
                swap(here, before);
                continue(i - usize(1));
            } else { break unit; }
        } else { break unit; }
    }
}

fn sort_order(items: span<read,Item>, order: span<write,usize>) -> unit {
    loop (i = usize(0)) {
        if (i < len(order)) {
            store(element(order, i), i);
            place_in_order(items, order, i);
            continue(i + usize(1));
        } else { break unit; }
    }
}

fn append_name(t: ref<write,Text>, l: ref<read,Ledger>, item: usize, size: usize) -> bool {
    let names = array_span(l@names);
    if (item >= usize(1000) || size > usize(12)) { return false; } else { };
    let start = item * usize(12);
    if (start <= len(names) && size <= len(names) - start) {
        append(t, subspan(names, start, size)) && append_repeated(t, u8(32), usize(12) - size)
    } else { false }
}

fn report_item(t: ref<write,Text>, l: ref<read,Ledger>, at: usize) -> bool {
    let items = array_span(l@items);
    if (at >= len(items)) { return false; } else { };
    let item = read(element(items, at));
    append_number(t, u64(item@code), usize(6))
        && append_byte(t, u8(32))
        && append_name(t, l, at, item@name_size)
        && append_number(t, u64(item@quantity), usize(6))
        && append_number(t, u64(item@price), usize(7))
        && append_number(t, item_value(item), usize(10))
        && append_byte(t, u8(10))
}

fn report_items(t: ref<write,Text>, l: ref<read,Ledger>, order: span<read,usize>) -> bool {
    loop (i = usize(0)) {
        if (i < len(order)) {
            if (report_item(t, l, read(element(order, i)))) { continue(i + usize(1)); } else { break false; }
        } else { break true; }
    }
}

fn limited_add(a: u64, b: u64) -> u64 {
    let top = u64(18446744073709551615);
    if (b <= top - a) { a + b } else { top }
}

fn total_items(items: span<read,Item>) -> Totals {
    loop (i = usize(0), sum = Totals { quantity: u64(0), value: u64(0), incoming: u64(0), outgoing: u64(0) }) {
        if (i < len(items)) {
            let item = read(element(items, i));
            continue(i + usize(1), Totals {
                quantity: limited_add(sum@quantity, u64(item@quantity)),
                value: limited_add(sum@value, item_value(item)),
                incoming: limited_add(sum@incoming, u64(item@received)),
                outgoing: limited_add(sum@outgoing, u64(item@shipped))
            });
        } else { break sum; }
    }
}

fn ledger_totals(l: ref<read,Ledger>) -> Totals {
    let items = array_span(l@items);
    let count = read(l@item_count);
    assert(count <= len(items));
    total_items(subspan(items, usize(0), count))
}

fn moved(moves: span<read,Move>, incoming: bool) -> u64 {
    loop (i = usize(0), sum = u64(0)) {
        if (i < len(moves)) {
            let one = read(element(moves, i));
            let same = if (incoming) { one@incoming } else { !one@incoming };
            continue(i + usize(1), if (same) { limited_add(sum, u64(one@amount)) } else { sum });
        } else { break sum; }
    }
}

fn is_consistent(l: ref<read,Ledger>) -> bool {
    let totals = ledger_totals(l);
    let moves = array_span(l@moves);
    let count = read(l@move_count);
    if (count > len(moves)) { return false; } else { };
    let used = subspan(moves, usize(0), count);
    moved(used, true) == totals@incoming && moved(used, false) == totals@outgoing
}

fn total_errors(errors: span<read,u32>) -> u64 {
    loop (i = usize(0), sum = u64(0)) {
        if (i < len(errors)) {
            continue(i + usize(1), limited_add(sum, u64(read(element(errors, i)))));
        } else { break sum; }
    }
}

fn append_total_line(t: ref<write,Text>, l: ref<read,Ledger>) -> bool {
    let label = Array<u8,6>{u8(116), u8(111), u8(116), u8(97), u8(108), u8(32)};
    let totals = ledger_totals(l);
    let labelled = loan_read(label) { |r| append(t, array_span(r)) };
    labelled
        && append_number(t, totals@quantity, usize(0))
        && append_byte(t, u8(32))
        && append_number(t, totals@value, usize(0))
        && append_byte(t, u8(10))
}

fn append_error_line(t: ref<write,Text>, l: ref<read,Ledger>) -> bool {
    let label = Array<u8,5>{u8(100), u8(97), u8(121), u8(115), u8(32)};
    let middle = Array<u8,8>{u8(32), u8(101), u8(114), u8(114), u8(111), u8(114), u8(115), u8(32)};
    let first = loan_read(label) { |r| append(t, array_span(r)) };
    let second = append_number(t, u64(read(l@days)), usize(0));
    let third = loan_read(middle) { |r| append(t, array_span(r)) };
    let fourth = append_number(t, total_errors(array_span(l@errors)), usize(0));
    first && second && third && fourth && append_byte(t, u8(10))
}

fn write_report(t: ref<write,Text>, l: ref<read,Ledger>) -> bool {
    let items = array_span(l@items);
    let count = read(l@item_count);
    if (count > len(items)) { return false; } else { };
    match try_heap_array<usize>(count) {
        None => { false },
        Some(order) => {
            loan_write(order) { |w| sort_order(subspan(items, usize(0), count), array_span(w)) };
            let listed = loan_read(order) { |r| report_items(t, l, array_span(r)) };
            release_heap(order);
            listed && append_total_line(t, l) && append_error_line(t, l)
        },
    }
}

fn new_ledger(items: usize, moves: usize) -> Option<Ledger> {
    if (items > usize(1000)) { return Option<Ledger>::None; } else { };
    let item_array = match try_heap_array<Item>(items) {
        None => { return Option<Ledger>::None; },
        Some(a) => { a },
    };
    let name_array = match try_heap_array<u8>(items * usize(12)) {
        None => { release_heap(item_array); return Option<Ledger>::None; },
        Some(a) => { a },
    };
    let move_array = match try_heap_array<Move>(moves) {
        None => {
            release_heap(name_array);
            release_heap(item_array);
            return Option<Ledger>::None;
        },
        Some(a) => { a },
    };
    match try_heap_array<u32>(error_kinds()) {
        None => {
            release_heap(move_array);
            release_heap(name_array);
            release_heap(item_array);
            Option<Ledger>::None
        },
        Some(error_array) => {
            Option<Ledger>::Some(Ledger {
                items: item_array,
                item_count: usize(0),
                names: name_array,
                moves: move_array,
                move_count: usize(0),
                errors: error_array,
                days: u32(0)
            })
        },
    }
}

fn end_ledger(l: Ledger) -> unit {
    let Ledger { items, item_count, names, moves, move_count, errors, days } = l;
    release_heap(errors);
    release_heap(moves);
    release_heap(names);
    release_heap(items);
}

fn error_count(l: ref<read,Ledger>, e: LineError) -> u32 {
    let errors = array_span(l@errors);
    let at = error_index(e);
    if (at < len(errors)) { read(element(errors, at)) } else { u32(0) }
}

fn quantity_of(l: ref<read,Ledger>, code: u32) -> u32 {
    match find_in_ledger(l, code) {
        None => { u32(4294967295) },
        Some(at) => {
            let items = array_span(l@items);
            if (at < len(items)) {
                let item = read(element(items, at));
                item@quantity
            } else { u32(4294967295) }
        },
    }
}

fn equals(t: ref<read,Text>, want: span<read,u8>) -> bool {
    let all = array_span(t@data);
    let used = read(t@used);
    if (used != len(want) || used > len(all)) { return false; } else { };
    loop (i = usize(0)) {
        if (i < used) {
            if (read(element(all, i)) == read(element(want, i))) { continue(i + usize(1)); } else { break false; }
        } else { break true; }
    }
}

fn report_matches(l: ref<read,Ledger>, want: span<read,u8>) -> bool {
    match new_text(usize(16)) {
        None => { false },
        Some(t) => {
            let written = loan_write(t) { |w| write_report(w, l) };
            let same = loan_read(t) { |r| equals(r, want) };
            end_text(t);
            written && same
        },
    }
}

fn check_errors(l: ref<read,Ledger>) -> bool {
    error_count(l, LineError::UnknownCommand) == u32(1)
        && error_count(l, LineError::MissingField) == u32(1)
        && error_count(l, LineError::ExtraField) == u32(1)
        && error_count(l, LineError::BadNumber) == u32(1)
        && error_count(l, LineError::BadName) == u32(1)
        && error_count(l, LineError::UnknownItem) == u32(1)
        && error_count(l, LineError::DuplicateItem) == u32(1)
        && error_count(l, LineError::Shortage) == u32(1)
        && error_count(l, LineError::TooMuch) == u32(0)
        && error_count(l, LineError::TableFull) == u32(1)
}

fn first_day(l: ref<write,Ledger>) -> usize {
    let text = Array<u8,116>{
        u8(35), u8(32), u8(111), u8(112), u8(101), u8(110), u8(105), u8(110), u8(103), u8(32), u8(115), u8(116), u8(111), u8(99), u8(107), u8(10),
        u8(73), u8(32), u8(49), u8(48), u8(48), u8(49), u8(32), u8(98), u8(111), u8(108), u8(116), u8(32), u8(53), u8(48), u8(48), u8(32),
        u8(49), u8(50), u8(10), u8(73), u8(32), u8(49), u8(48), u8(48), u8(50), u8(32), u8(104), u8(97), u8(109), u8(109), u8(101), u8(114),
        u8(32), u8(50), u8(48), u8(32), u8(49), u8(52), u8(53), u8(48), u8(10), u8(73), u8(32), u8(49), u8(48), u8(48), u8(51), u8(32),
        u8(115), u8(97), u8(119), u8(32), u8(56), u8(32), u8(50), u8(51), u8(48), u8(48), u8(10), u8(10), u8(82), u8(32), u8(49), u8(48),
        u8(48), u8(49), u8(32), u8(50), u8(53), u8(48), u8(10), u8(83), u8(32), u8(49), u8(48), u8(48), u8(50), u8(32), u8(51), u8(10),
        u8(83), u8(32), u8(49), u8(48), u8(48), u8(51), u8(32), u8(57), u8(10), u8(82), u8(32), u8(49), u8(48), u8(48), u8(57), u8(32),
        u8(49), u8(10), u8(67), u8(10)
    };
    loan_read(text) { |r| apply_all(l, array_span(r)) }
}

fn second_day(l: ref<write,Ledger>) -> usize {
    let text = Array<u8,144>{
        u8(73), u8(32), u8(49), u8(48), u8(48), u8(50), u8(32), u8(109), u8(97), u8(108), u8(108), u8(101), u8(116), u8(32), u8(49), u8(32),
        u8(49), u8(10), u8(73), u8(32), u8(49), u8(48), u8(48), u8(52), u8(32), u8(115), u8(99), u8(114), u8(101), u8(119), u8(100), u8(114),
        u8(105), u8(118), u8(101), u8(114), u8(45), u8(115), u8(101), u8(116), u8(32), u8(50), u8(32), u8(57), u8(48), u8(48), u8(10), u8(73),
        u8(32), u8(49), u8(48), u8(48), u8(52), u8(32), u8(100), u8(114), u8(105), u8(118), u8(101), u8(114), u8(32), u8(51), u8(48), u8(32),
        u8(55), u8(56), u8(48), u8(10), u8(73), u8(32), u8(49), u8(48), u8(48), u8(53), u8(32), u8(116), u8(97), u8(112), u8(101), u8(32),
        u8(53), u8(32), u8(53), u8(10), u8(80), u8(32), u8(49), u8(48), u8(48), u8(51), u8(32), u8(50), u8(49), u8(53), u8(48), u8(10),
        u8(83), u8(32), u8(49), u8(48), u8(48), u8(49), u8(32), u8(50), u8(53), u8(120), u8(10), u8(83), u8(32), u8(49), u8(48), u8(48),
        u8(49), u8(10), u8(88), u8(32), u8(49), u8(10), u8(83), u8(32), u8(49), u8(48), u8(48), u8(49), u8(32), u8(52), u8(48), u8(10),
        u8(82), u8(32), u8(49), u8(48), u8(48), u8(51), u8(32), u8(52), u8(10), u8(67), u8(32), u8(110), u8(111), u8(119), u8(10), u8(67)
    };
    loan_read(text) { |r| apply_all(l, array_span(r)) }
}

fn run_checks(l: ref<write,Ledger>) -> bool {
    let first = first_day(l);
    let second = second_day(l);
    assert(first == usize(10));
    assert(second == usize(12));
    let bolts = quantity_of(l, u32(1001));
    let hammers = quantity_of(l, u32(1002));
    let saws = quantity_of(l, u32(1003));
    let tapes = quantity_of(l, u32(1005));
    assert(bolts == u32(710));
    assert(hammers == u32(17));
    assert(saws == u32(12));
    assert(tapes == u32(4294967295));
    let consistent = is_consistent(l);
    assert(consistent);
    check_errors(l)
}

fn main() -> unit {
    match new_ledger(usize(4), usize(16)) {
        None => { assert(false); },
        Some(l) => {
            let errors_ok = loan_write(l) { |w| run_checks(w) };
            assert(errors_ok);
            assert(l@days == u32(2));
            assert(l@move_count == usize(4));
            let want = Array<u8,204>{
                u8(32), u8(32), u8(49), u8(48), u8(48), u8(51), u8(32), u8(115), u8(97), u8(119), u8(32), u8(32), u8(32), u8(32), u8(32), u8(32),
                u8(32), u8(32), u8(32), u8(32), u8(32), u8(32), u8(32), u8(49), u8(50), u8(32), u8(32), u8(32), u8(50), u8(49), u8(53), u8(48),
                u8(32), u8(32), u8(32), u8(32), u8(32), u8(50), u8(53), u8(56), u8(48), u8(48), u8(10), u8(32), u8(32), u8(49), u8(48), u8(48),
                u8(50), u8(32), u8(104), u8(97), u8(109), u8(109), u8(101), u8(114), u8(32), u8(32), u8(32), u8(32), u8(32), u8(32), u8(32), u8(32),
                u8(32), u8(32), u8(49), u8(55), u8(32), u8(32), u8(32), u8(49), u8(52), u8(53), u8(48), u8(32), u8(32), u8(32), u8(32), u8(32),
                u8(50), u8(52), u8(54), u8(53), u8(48), u8(10), u8(32), u8(32), u8(49), u8(48), u8(48), u8(52), u8(32), u8(100), u8(114), u8(105),
                u8(118), u8(101), u8(114), u8(32), u8(32), u8(32), u8(32), u8(32), u8(32), u8(32), u8(32), u8(32), u8(32), u8(51), u8(48), u8(32),
                u8(32), u8(32), u8(32), u8(55), u8(56), u8(48), u8(32), u8(32), u8(32), u8(32), u8(32), u8(50), u8(51), u8(52), u8(48), u8(48),
                u8(10), u8(32), u8(32), u8(49), u8(48), u8(48), u8(49), u8(32), u8(98), u8(111), u8(108), u8(116), u8(32), u8(32), u8(32), u8(32),
                u8(32), u8(32), u8(32), u8(32), u8(32), u8(32), u8(32), u8(55), u8(49), u8(48), u8(32), u8(32), u8(32), u8(32), u8(32), u8(49),
                u8(50), u8(32), u8(32), u8(32), u8(32), u8(32), u8(32), u8(56), u8(53), u8(50), u8(48), u8(10), u8(116), u8(111), u8(116), u8(97),
                u8(108), u8(32), u8(55), u8(54), u8(57), u8(32), u8(56), u8(50), u8(51), u8(55), u8(48), u8(10), u8(100), u8(97), u8(121), u8(115),
                u8(32), u8(50), u8(32), u8(101), u8(114), u8(114), u8(111), u8(114), u8(115), u8(32), u8(57), u8(10)
            };
            let report_ok = loan_read(l) { |r| loan_read(want) { |s| report_matches(r, array_span(s)) } };
            assert(report_ok);
            end_ledger(l);
        },
    };
    let none = match new_ledger(usize(1001), usize(1)) {
        None => { true },
        Some(l) => { end_ledger(l); false },
    };
    assert(none);
}
