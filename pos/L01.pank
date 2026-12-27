struct Piece { start: usize, size: usize, next: usize }
struct Stock { code: u64, quantity: u32, price: u32 }
struct Item { code: u64, quantity: u32, price: u32, low: u32, received: u64, shipped: u64 }
struct Reject { line: usize, reason: u8 }
struct Ledger {
    items: HeapArray<Item>,
    item_count: usize,
    rejects: HeapArray<Reject>,
    reject_count: usize,
    line_count: usize
}
struct Text { data: HeapArray<u8>, used: usize }
struct Totals { value: u64, received: u64, shipped: u64 }

sum Number { Good(u32), NotNumber, TooLarge, }
sum Command { Receive, Ship, Back, Count, Price, Limit, }
sum Order { Receive(Stock), Ship(Stock), Back(Stock), Count(Stock), Price(Stock), Limit(Stock), }
sum Parsed { Blank, Ready(Order), Bad(u8), }
sum Applied { Done, Refused(u8), NoMemory, }

fn unknown_command() -> u8 { u8(1) }
fn missing_field() -> u8 { u8(2) }
fn bad_number() -> u8 { u8(3) }
fn number_too_large() -> u8 { u8(4) }
fn bad_code() -> u8 { u8(5) }
fn unknown_item() -> u8 { u8(6) }
fn short_stock() -> u8 { u8(7) }
fn extra_field() -> u8 { u8(9) }
fn stock_too_large() -> u8 { u8(10) }

fn is_space(b: u8) -> bool {
    b == u8(32) || b == u8(9) || b == u8(13)
}

fn is_digit(b: u8) -> bool {
    u8(48) <= b && b <= u8(57)
}

fn is_upper(b: u8) -> bool {
    u8(65) <= b && b <= u8(90)
}

fn skip_spaces(line: span<read,u8>, start: usize) -> usize {
    loop (i = start) {
        if (i < len(line)) {
            if (is_space(read(element(line, i)))) { continue(i + usize(1)); } else { break i; }
        } else { break i; }
    }
}

fn next_piece(line: span<read,u8>, from: usize) -> Option<Piece> {
    let start = skip_spaces(line, from);
    if (start >= len(line)) {
        return Option<Piece>::None;
    } else { };
    loop (i = start) {
        if (i < len(line)) {
            if (is_space(read(element(line, i)))) {
                assert(start <= i);
                break Option<Piece>::Some(Piece { start: start, size: i - start, next: i });
            } else { continue(i + usize(1)); }
        } else {
            assert(start <= i);
            break Option<Piece>::Some(Piece { start: start, size: i - start, next: i });
        }
    }
}

fn parse_whole(text: span<read,u8>) -> Number {
    if (len(text) == usize(0)) {
        return Number::NotNumber;
    } else { };
    loop (i = usize(0), value = u32(0)) {
        if (i < len(text)) {
            let b = read(element(text, i));
            if (u8(48) <= b && b <= u8(57)) {
                if (value > u32(100000000)) {
                    break Number::TooLarge;
                } else {
                    continue(i + usize(1), value * u32(10) + u32(b - u8(48)));
                }
            } else { break Number::NotNumber; }
        } else { break Number::Good(value); }
    }
}

fn find_byte(text: span<read,u8>, wanted: u8) -> Option<usize> {
    loop (i = usize(0)) {
        if (i < len(text)) {
            if (read(element(text, i)) == wanted) {
                break Option<usize>::Some(i);
            } else { continue(i + usize(1)); }
        } else { break Option<usize>::None; }
    }
}

fn parse_price(text: span<read,u8>) -> Number {
    match find_byte(text, u8(46)) {
        None => {
            match parse_whole(text) {
                Good(units) => {
                    if (units <= u32(10000000)) { Number::Good(units * u32(100)) } else { Number::TooLarge }
                },
                NotNumber => { Number::NotNumber },
                TooLarge => { Number::TooLarge },
            }
        },
        Some(dot) => {
            if (dot < len(text) && len(text) - dot == usize(3)) {
                let units = parse_whole(subspan(text, usize(0), dot));
                let cents = parse_whole(subspan(text, dot + usize(1), usize(2)));
                match units {
                    NotNumber => { Number::NotNumber },
                    TooLarge => { Number::TooLarge },
                    Good(whole) => {
                        match cents {
                            NotNumber => { Number::NotNumber },
                            TooLarge => { Number::TooLarge },
                            Good(part) => {
                                if (whole <= u32(10000000) && part < u32(100)) {
                                    Number::Good(whole * u32(100) + part)
                                } else { Number::TooLarge }
                            },
                        }
                    },
                }
            } else { Number::NotNumber }
        },
    }
}

fn parse_code(text: span<read,u8>) -> Option<u64> {
    if (len(text) == usize(0) || len(text) > usize(8)) {
        return Option<u64>::None;
    } else { };
    loop (i = usize(0), packed = u64(0)) {
        if (i < usize(8)) {
            let b = if (i < len(text)) { read(element(text, i)) } else { u8(0) };
            if (i < len(text) && !{ is_upper(b) || is_digit(b) }) {
                break Option<u64>::None;
            } else {
                if (packed <= u64(72057594037927935)) {
                    continue(i + usize(1), packed * u64(256) + u64(b));
                } else { break Option<u64>::None; }
            }
        } else { break Option<u64>::Some(packed); }
    }
}

fn same_bytes(a: span<read,u8>, b: span<read,u8>) -> bool {
    if (len(a) != len(b)) {
        return false;
    } else { };
    loop (i = usize(0)) {
        if (i < len(a)) {
            if (read(element(a, i)) == read(element(b, i))) { continue(i + usize(1)); } else { break false; }
        } else { break true; }
    }
}

fn is_word(text: span<read,u8>, word: Array<u8,5>, size: usize) -> bool {
    if (size > usize(5)) {
        false
    } else {
        loan_read(word) { |w| same_bytes(text, subspan(array_span(w), usize(0), size)) }
    }
}

fn parse_command(text: span<read,u8>) -> Option<Command> {
    let receive = Array<u8,5>{u8(73), u8(78), u8(0), u8(0), u8(0)};
    let ship = Array<u8,5>{u8(79), u8(85), u8(84), u8(0), u8(0)};
    let back = Array<u8,5>{u8(66), u8(65), u8(67), u8(75), u8(0)};
    let count = Array<u8,5>{u8(67), u8(79), u8(85), u8(78), u8(84)};
    let price = Array<u8,5>{u8(80), u8(82), u8(73), u8(67), u8(69)};
    let limit = Array<u8,5>{u8(76), u8(73), u8(77), u8(73), u8(84)};
    if (is_word(text, receive, usize(2))) { return Option<Command>::Some(Command::Receive); } else { };
    if (is_word(text, ship, usize(3))) { return Option<Command>::Some(Command::Ship); } else { };
    if (is_word(text, back, usize(4))) { return Option<Command>::Some(Command::Back); } else { };
    if (is_word(text, count, usize(5))) { return Option<Command>::Some(Command::Count); } else { };
    if (is_word(text, price, usize(5))) { return Option<Command>::Some(Command::Price); } else { };
    if (is_word(text, limit, usize(5))) { return Option<Command>::Some(Command::Limit); } else { };
    Option<Command>::None
}

fn piece_text_fits(line: span<read,u8>, piece: Piece) -> bool {
    piece@start <= len(line) && piece@size <= len(line) - piece@start
}

fn parse_piece_number(line: span<read,u8>, piece: Piece, with_cents: bool) -> Number {
    if (piece@start <= len(line) && piece@size <= len(line) - piece@start) {
        let text = subspan(line, piece@start, piece@size);
        if (with_cents) { parse_price(text) } else { parse_whole(text) }
    } else { Number::NotNumber }
}

fn parse_piece_code(line: span<read,u8>, piece: Piece) -> Option<u64> {
    if (piece@start <= len(line) && piece@size <= len(line) - piece@start) {
        parse_code(subspan(line, piece@start, piece@size))
    } else { Option<u64>::None }
}

fn build_order(command: Command, stock: Stock) -> Order {
    match command {
        Receive => { Order::Receive(stock) },
        Ship => { Order::Ship(stock) },
        Back => { Order::Back(stock) },
        Count => { Order::Count(stock) },
        Price => { Order::Price(stock) },
        Limit => { Order::Limit(stock) },
    }
}

fn wants_price_last(command: Command) -> bool {
    match command {
        Receive => { true },
        Ship => { false },
        Back => { false },
        Count => { false },
        Price => { true },
        Limit => { false },
    }
}

fn wants_quantity(command: Command) -> bool {
    match command {
        Receive => { true },
        Ship => { true },
        Back => { true },
        Count => { true },
        Price => { false },
        Limit => { true },
    }
}

fn number_problem(n: Number) -> u8 {
    match n {
        Good(value) => { u8(0) },
        NotNumber => { bad_number() },
        TooLarge => { number_too_large() },
    }
}

fn number_value(n: Number) -> u32 {
    match n {
        Good(value) => { value },
        NotNumber => { u32(0) },
        TooLarge => { u32(0) },
    }
}

fn parse_numbers(line: span<read,u8>, command: Command, code: u64, from: usize) -> Parsed {
    let after_quantity = if (wants_quantity(command)) {
        match next_piece(line, from) {
            None => { return Parsed::Bad(missing_field()); },
            Some(piece) => { piece },
        }
    } else {
        Piece { start: from, size: usize(0), next: from }
    };
    let quantity = if (wants_quantity(command)) {
        parse_piece_number(line, after_quantity, false)
    } else { Number::Good(u32(0)) };
    if (number_problem(quantity) != u8(0)) {
        return Parsed::Bad(number_problem(quantity));
    } else { };
    let last = if (wants_price_last(command)) {
        match next_piece(line, after_quantity@next) {
            None => { return Parsed::Bad(missing_field()); },
            Some(piece) => { piece },
        }
    } else { after_quantity };
    let price = if (wants_price_last(command)) {
        parse_piece_number(line, last, true)
    } else { Number::Good(u32(0)) };
    if (number_problem(price) != u8(0)) {
        return Parsed::Bad(number_problem(price));
    } else { };
    match next_piece(line, last@next) {
        Some(extra) => { Parsed::Bad(extra_field()) },
        None => {
            let stock = Stock { code: code, quantity: number_value(quantity), price: number_value(price) };
            Parsed::Ready(build_order(command, stock))
        },
    }
}

fn parse_line(line: span<read,u8>) -> Parsed {
    let first = match next_piece(line, usize(0)) {
        None => { return Parsed::Blank; },
        Some(piece) => { piece },
    };
    if (!piece_text_fits(line, first)) {
        return Parsed::Blank;
    } else { };
    if (first@start < len(line)) {
        if (read(element(line, first@start)) == u8(35)) { return Parsed::Blank; } else { }
    } else { };
    if (first@start > len(line) || first@size > len(line) - first@start) {
        return Parsed::Blank;
    } else { };
    let command = match parse_command(subspan(line, first@start, first@size)) {
        None => { return Parsed::Bad(unknown_command()); },
        Some(c) => { c },
    };
    let second = match next_piece(line, first@next) {
        None => { return Parsed::Bad(missing_field()); },
        Some(piece) => { piece },
    };
    match parse_piece_code(line, second) {
        None => { Parsed::Bad(bad_code()) },
        Some(code) => { parse_numbers(line, command, code, second@next) },
    }
}

fn find_item(items: span<read,Item>, count: usize, code: u64) -> Option<usize> {
    loop (i = usize(0)) {
        if (i < count && i < len(items)) {
            let item = read(element(items, i));
            if (item@code == code) { break Option<usize>::Some(i); } else { continue(i + usize(1)); }
        } else { break Option<usize>::None; }
    }
}

fn widen_items(ledger: ref<write,Ledger>) -> bool {
    let size = len(array_span(ledger@items));
    if (size > usize(100000)) {
        return false;
    } else { };
    match try_heap_array<Item>(size * usize(2) + usize(2)) {
        None => { false },
        Some(bigger) => {
            let copied = loan_write(bigger) { |w|
                let to = array_span(w);
                let from = array_span(ledger@items);
                if (len(from) <= len(to)) {
                    copy_elements(subspan(to, usize(0), len(from)), from);
                    true
                } else { false }
            };
            if (copied) {
                release_heap(replace(ledger@items, bigger));
            } else {
                release_heap(bigger);
            };
            copied
        },
    }
}

fn widen_rejects(ledger: ref<write,Ledger>) -> bool {
    let size = len(array_span(ledger@rejects));
    if (size > usize(100000)) {
        return false;
    } else { };
    match try_heap_array<Reject>(size + usize(16)) {
        None => { false },
        Some(bigger) => {
            loan_write(bigger) { |w|
                let to = array_span(w);
                let from = array_span(ledger@rejects);
                assert(size == len(from) && size <= len(to));
                copy_elements(subspan(to, usize(0), size), from)
            };
            release_heap(replace(ledger@rejects, bigger));
            true
        },
    }
}

fn add_item(ledger: ref<write,Ledger>, item: Item) -> bool {
    let count = read(ledger@item_count);
    let full = count >= len(array_span(ledger@items));
    if (full && !widen_items(ledger)) {
        return false;
    } else { };
    let items = array_span(ledger@items);
    if (count < len(items)) {
        store(element(items, count), item);
        store(ledger@item_count, count + usize(1));
        true
    } else { false }
}

fn add_reject(ledger: ref<write,Ledger>, reject: Reject) -> bool {
    let count = read(ledger@reject_count);
    let full = count >= len(array_span(ledger@rejects));
    if (full && !widen_rejects(ledger)) {
        return false;
    } else { };
    let rejects = array_span(ledger@rejects);
    if (count < len(rejects)) {
        store(element(rejects, count), reject);
        store(ledger@reject_count, count + usize(1));
        true
    } else { false }
}

fn add_u64(a: u64, b: u64) -> u64 {
    if (a <= u64(18446744073709551615) - b) { a + b } else { u64(18446744073709551615) }
}

fn add_stock(place: ref<write,Item>, amount: u32) -> Applied {
    let quantity = read(place@quantity);
    if (amount <= u32(4294967295) - quantity) {
        store(place@quantity, quantity + amount);
        store(place@received, add_u64(read(place@received), u64(amount)));
        Applied::Done
    } else { Applied::Refused(stock_too_large()) }
}

fn take_stock(place: ref<write,Item>, amount: u32) -> Applied {
    let quantity = read(place@quantity);
    if (amount <= quantity) {
        store(place@quantity, quantity - amount);
        store(place@shipped, add_u64(read(place@shipped), u64(amount)));
        Applied::Done
    } else { Applied::Refused(short_stock()) }
}

fn receive(ledger: ref<write,Ledger>, stock: Stock) -> Applied {
    let found = find_item(array_span(ledger@items), read(ledger@item_count), stock@code);
    match found {
        Some(at) => {
            let items = array_span(ledger@items);
            if (at < len(items)) {
                let place = element(items, at);
                store(place@price, stock@price);
                add_stock(place, stock@quantity)
            } else { Applied::Refused(unknown_item()) }
        },
        None => {
            let item = Item {
                code: stock@code,
                quantity: stock@quantity,
                price: stock@price,
                low: u32(0),
                received: u64(stock@quantity),
                shipped: u64(0)
            };
            if (add_item(ledger, item)) { Applied::Done } else { Applied::NoMemory }
        },
    }
}

fn change_item(ledger: ref<write,Ledger>, order: Order, code: u64) -> Applied {
    let items = array_span(ledger@items);
    match find_item(items, read(ledger@item_count), code) {
        None => { Applied::Refused(unknown_item()) },
        Some(at) => {
            assert(at < len(items));
            let place = element(items, at);
            match order {
                Receive(s) => { add_stock(place, s@quantity) },
                Ship(s) => { take_stock(place, s@quantity) },
                Back(s) => { add_stock(place, s@quantity) },
                Count(s) => {
                    store(place@quantity, s@quantity);
                    Applied::Done
                },
                Price(s) => {
                    store(place@price, s@price);
                    Applied::Done
                },
                Limit(s) => {
                    store(place@low, s@quantity);
                    Applied::Done
                },
            }
        },
    }
}

fn apply(ledger: ref<write,Ledger>, order: Order) -> Applied {
    match order {
        Receive(s) => { receive(ledger, s) },
        Ship(s) => { change_item(ledger, order, s@code) },
        Back(s) => { change_item(ledger, order, s@code) },
        Count(s) => { change_item(ledger, order, s@code) },
        Price(s) => { change_item(ledger, order, s@code) },
        Limit(s) => { change_item(ledger, order, s@code) },
    }
}

fn process_line(ledger: ref<write,Ledger>, line: span<read,u8>, number: usize) -> bool {
    match parse_line(line) {
        Blank => { true },
        Bad(reason) => { add_reject(ledger, Reject { line: number, reason: reason }) },
        Ready(order) => {
            match apply(ledger, order) {
                Done => { true },
                Refused(reason) => { add_reject(ledger, Reject { line: number, reason: reason }) },
                NoMemory => { false },
            }
        },
    }
}

fn line_size(text: span<read,u8>) -> usize {
    match find_byte(text, u8(10)) {
        Some(at) => { at },
        None => { len(text) },
    }
}

fn process_text(ledger: ref<write,Ledger>, text: span<read,u8>) -> bool {
    loop (at = usize(0), number = usize(1)) {
        if (at < len(text)) {
            let rest = subspan(text, at, len(text) - at);
            let size = line_size(rest);
            assert(size <= len(rest));
            if (!process_line(ledger, subspan(rest, usize(0), size), number)) {
                return false;
            } else { };
            store(ledger@line_count, number);
            if (size == len(rest)) {
                break true;
            } else {
                assert(number <= at + usize(1));
                continue(at + size + usize(1), number + usize(1));
            }
        } else { break true; }
    }
}

fn sort_items(items: span<write,Item>) -> unit {
    loop (i = usize(1)) {
        if (i < len(items)) {
            settle_item(items, i);
            continue(i + usize(1));
        } else { break unit; }
    }
}

fn settle_item(items: span<write,Item>, start: usize) -> unit {
    loop (at = start) {
        if (at == usize(0) || at >= len(items)) {
            break unit;
        } else {
            let here = element(items, at);
            let before = element(items, at - usize(1));
            if (read(here@code) < read(before@code)) {
                swap(here, before);
                continue(at - usize(1));
            } else { break unit; }
        }
    }
}

fn item_value(item: Item) -> u64 {
    u64(item@quantity) * u64(item@price)
}

fn total_items(items: span<read,Item>) -> Totals {
    loop (i = usize(0), t = Totals { value: u64(0), received: u64(0), shipped: u64(0) }) {
        if (i < len(items)) {
            let item = read(element(items, i));
            continue(i + usize(1), Totals {
                value: add_u64(t@value, item_value(item)),
                received: add_u64(t@received, item@received),
                shipped: add_u64(t@shipped, item@shipped),
            });
        } else { break t; }
    }
}

fn widen_text(text: ref<write,Text>, extra: usize) -> bool {
    let used = read(text@used);
    if (used > usize(10000000) || extra > usize(10000000)) {
        return false;
    } else { };
    match try_heap_array<u8>({ used + extra } * usize(2)) {
        None => { false },
        Some(bigger) => {
            let copied = loan_write(bigger) { |w|
                let to = array_span(w);
                let from = array_span(text@data);
                if (used <= len(from) && used <= len(to)) {
                    copy_elements(subspan(to, usize(0), used), subspan(from, usize(0), used));
                    true
                } else { false }
            };
            if (copied) {
                release_heap(replace(text@data, bigger));
            } else {
                release_heap(bigger);
            };
            copied
        },
    }
}

fn put_byte(text: ref<write,Text>, b: u8) -> bool {
    let used = read(text@used);
    let full = used >= len(array_span(text@data));
    if (full && !widen_text(text, usize(32))) {
        return false;
    } else { };
    let cells = array_span(text@data);
    if (used < len(cells)) {
        store(element(cells, used), b);
        store(text@used, used + usize(1));
        true
    } else { false }
}

fn put_bytes(text: ref<write,Text>, bytes: span<read,u8>) -> bool {
    loop (i = usize(0)) {
        if (i < len(bytes)) {
            if (put_byte(text, read(element(bytes, i)))) { continue(i + usize(1)); } else { break false; }
        } else { break true; }
    }
}

fn put_spaces(text: ref<write,Text>, count: usize) -> bool {
    loop (i = usize(0)) {
        if (i < count) {
            if (put_byte(text, u8(32))) { continue(i + usize(1)); } else { break false; }
        } else { break true; }
    }
}

fn put_padded(text: ref<write,Text>, bytes: span<read,u8>, width: usize) -> bool {
    let padding = if (len(bytes) < width) { width - len(bytes) } else { usize(0) };
    put_spaces(text, padding) && put_bytes(text, bytes)
}

fn put_number(text: ref<write,Text>, n: u64, cents: bool, width: usize) -> bool {
    let digits = Array<u8,24>{
        u8(48), u8(48), u8(48), u8(48), u8(48), u8(48), u8(48), u8(48),
        u8(48), u8(48), u8(48), u8(48), u8(48), u8(48), u8(48), u8(48),
        u8(48), u8(48), u8(48), u8(48), u8(48), u8(48), u8(48), u8(48)
    };
    loan_write(digits) { |w|
        let cells = array_span(w);
        let start = loop (at = usize(23), rest = n) {
            assert(at < usize(24));
            if (cents && at == usize(21)) {
                store(element(cells, at), u8(46));
                continue(usize(20), rest);
            } else {
                store(element(cells, at), u8(48) + u8(rest % u64(10)));
                let least = if (cents) { usize(20) } else { usize(23) };
                if (at == usize(0) || rest < u64(10) && at <= least) {
                    break at;
                } else { continue(at - usize(1), rest / u64(10)); }
            }
        };
        assert(start < usize(24));
        put_padded(text, subspan(cells, start, usize(24) - start), width)
    }
}

fn put_code(text: ref<write,Text>, code: u64, width: usize) -> bool {
    loop (i = usize(0), written = usize(0)) {
        if (i < usize(8)) {
            let shift = { usize(7) - i } * usize(8);
            let b = u8({ code >> shift } % u64(256));
            if (b == u8(0)) {
                continue(i + usize(1), written);
            } else {
                assert(written <= i);
                if (put_byte(text, b)) { continue(i + usize(1), written + usize(1)); } else { break false; }
            }
        } else {
            if (written < width) { break put_spaces(text, width - written); } else { break true; }
        }
    }
}

fn put_item(text: ref<write,Text>, item: Item) -> bool {
    put_code(text, item@code, usize(8))
        && put_byte(text, u8(32))
        && put_number(text, u64(item@quantity), false, usize(6))
        && put_byte(text, u8(32))
        && put_number(text, u64(item@price), true, usize(9))
        && put_byte(text, u8(32))
        && put_number(text, item_value(item), true, usize(12))
        && put_byte(text, u8(10))
}

fn put_items(text: ref<write,Text>, items: span<read,Item>) -> bool {
    loop (i = usize(0)) {
        if (i < len(items)) {
            if (put_item(text, read(element(items, i)))) { continue(i + usize(1)); } else { break false; }
        } else { break true; }
    }
}

fn put_totals(text: ref<write,Text>, totals: Totals) -> bool {
    let total_word = Array<u8,6>{u8(84), u8(79), u8(84), u8(65), u8(76), u8(32)};
    let moved_word = Array<u8,6>{u8(77), u8(79), u8(86), u8(69), u8(68), u8(32)};
    let named = loan_read(total_word) { |w| put_bytes(text, array_span(w)) };
    if (!named || !put_number(text, totals@value, true, usize(0)) || !put_byte(text, u8(10))) {
        return false;
    } else { };
    let moved = loan_read(moved_word) { |w| put_bytes(text, array_span(w)) };
    moved
        && put_number(text, totals@received, false, usize(0))
        && put_byte(text, u8(32))
        && put_number(text, totals@shipped, false, usize(0))
        && put_byte(text, u8(10))
}

fn put_low_items(text: ref<write,Text>, items: span<read,Item>) -> bool {
    let low_word = Array<u8,4>{u8(76), u8(79), u8(87), u8(32)};
    loop (i = usize(0)) {
        if (i < len(items)) {
            let item = read(element(items, i));
            if (item@quantity < item@low) {
                let started = loan_read(low_word) { |w| put_bytes(text, array_span(w)) };
                let good = started
                    && put_code(text, item@code, usize(0))
                    && put_byte(text, u8(32))
                    && put_number(text, u64(item@quantity), false, usize(0))
                    && put_byte(text, u8(32))
                    && put_number(text, u64(item@low), false, usize(0))
                    && put_byte(text, u8(10));
                if (good) { continue(i + usize(1)); } else { break false; }
            } else { continue(i + usize(1)); }
        } else { break true; }
    }
}

fn put_rejects(text: ref<write,Text>, rejects: span<read,Reject>) -> bool {
    let line_word = Array<u8,5>{u8(76), u8(73), u8(78), u8(69), u8(32)};
    let reason_word = Array<u8,8>{u8(32), u8(82), u8(69), u8(65), u8(83), u8(79), u8(78), u8(32)};
    loop (i = usize(0)) {
        if (i < len(rejects)) {
            let reject = read(element(rejects, i));
            let started = loan_read(line_word) { |w| put_bytes(text, array_span(w)) };
            let numbered = started && put_number(text, u64(reject@line), false, usize(0));
            let named = loan_read(reason_word) { |w| put_bytes(text, array_span(w)) };
            let good = numbered && named
                && put_number(text, u64(reject@reason), false, usize(0))
                && put_byte(text, u8(10));
            if (good) { continue(i + usize(1)); } else { break false; }
        } else { break true; }
    }
}

fn write_report(ledger: ref<write,Ledger>, text: ref<write,Text>) -> bool {
    let item_count = read(ledger@item_count);
    let reject_count = read(ledger@reject_count);
    let all_items = array_span(ledger@items);
    let all_rejects = array_span(ledger@rejects);
    if (item_count > len(all_items) || reject_count > len(all_rejects)) {
        return false;
    } else { };
    let items = subspan(all_items, usize(0), item_count);
    sort_items(items);
    put_items(text, items)
        && put_totals(text, total_items(items))
        && put_low_items(text, items)
        && put_rejects(text, subspan(all_rejects, usize(0), reject_count))
}

fn end_ledger(ledger: Ledger) -> unit {
    let Ledger { items, item_count, rejects, reject_count, line_count } = ledger;
    release_heap(rejects);
    release_heap(items)
}

fn end_text(text: Text) -> unit {
    let Text { data, used } = text;
    release_heap(data)
}

fn new_ledger() -> Option<Ledger> {
    let items = match try_heap_array<Item>(usize(2)) {
        None => { return Option<Ledger>::None; },
        Some(b) => { b },
    };
    match try_heap_array<Reject>(usize(0)) {
        None => {
            release_heap(items);
            Option<Ledger>::None
        },
        Some(rejects) => {
            Option<Ledger>::Some(Ledger {
                items: items,
                item_count: usize(0),
                rejects: rejects,
                reject_count: usize(0),
                line_count: usize(0),
            })
        },
    }
}

fn copy_out(text: ref<read,Text>, out: span<write,u8>) -> i32 {
    let used = read(text@used);
    let cells = array_span(text@data);
    if (used <= len(cells) && used <= len(out) && used <= usize(2000000000)) {
        copy_elements(subspan(out, usize(0), used), subspan(cells, usize(0), used));
        i32(used)
    } else { i32(-2) }
}

export(c) fn close_day(nonnull text: span<read,u8>, nonnull out: span<write,u8>) -> i32 {
    let ledger = match new_ledger() {
        None => { return i32(-1); },
        Some(l) => { l },
    };
    let data = match try_heap_array<u8>(usize(16)) {
        None => {
            end_ledger(ledger);
            return i32(-1);
        },
        Some(d) => { d },
    };
    let report = Text { data: data, used: usize(0) };
    let good = loan_write(ledger) { |l|
        loan_write(report) { |r| process_text(l, text) && write_report(l, r) }
    };
    let written = if (good) {
        loan_read(report) { |r| copy_out(r, out) }
    } else { i32(-1) };
    end_text(report);
    end_ledger(ledger);
    written
}

export(c) fn count_rejects(nonnull text: span<read,u8>, reason: u8) -> usize {
    match new_ledger() {
        None => { usize(0) },
        Some(ledger) => {
            let found = loan_write(ledger) { |l|
                if (process_text(l, text)) {
                    let rejects = array_span(l@rejects);
                    let used = read(l@reject_count);
                    loop (i = usize(0), count = usize(0)) {
                        if (i < used && i < len(rejects)) {
                            let reject = read(element(rejects, i));
                            assert(count <= i);
                            if (reject@reason == reason) {
                                continue(i + usize(1), count + usize(1));
                            } else { continue(i + usize(1), count); }
                        } else { break count; }
                    }
                } else { usize(0) }
            };
            end_ledger(ledger);
            found
        },
    }
}
