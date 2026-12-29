struct Range { start: usize, end: usize }
struct Item { code: u32, reorder: u32 }
struct Move { line: u32, kind: u8, item: u32, from: u8, to: u8, amount: u32 }
struct Refusal { line: u32, reason: u8, detail: u32 }

struct NewItem { code: u32, reorder: u32 }
struct Change { place: usize, code: u32, amount: u32 }
struct Transfer { from: usize, to: usize, code: u32, amount: u32 }

sum Command { Nothing, AddItem(NewItem), Receive(Change), Ship(Change), Carry(Transfer), Recount(Change), }
sum LineError { UnknownCommand, MissingField, BadNumber, BadPlace, TooMuchText, UnknownItem(u32), KnownItem(u32), NotEnough(u32), TooMany(u32), NoRoom, }

struct Ledger {
    items: HeapArray<Item>,
    item_count: usize,
    index: HeapArray<usize>,
    stock: HeapArray<u32>,
    moves: HeapArray<Move>,
    move_count: usize,
    refusals: HeapArray<Refusal>,
    refusal_count: usize,
}

struct Page { text: HeapArray<u8>, used: usize, lost: bool }
struct Totals { units: u64, items_short: u32 }

fn is_digit(c: u8) -> bool {
    c >= u8(48) && c <= u8(57)
}

fn is_blank(c: u8) -> bool {
    c == u8(32) || c == u8(9) || c == u8(13)
}

fn place_count() -> usize {
    usize(3)
}

fn line_end(text: span<read,u8>, start: usize) -> usize {
    loop (i = start) {
        if (i < len(text)) {
            if (read(element(text, i)) == u8(10)) { break i; } else { continue(i + usize(1)); }
        } else {
            break len(text);
        }
    }
}

fn next_word(line: span<read,u8>, from: usize) -> Range {
    let start = loop (i = from) {
        if (i < len(line)) {
            if (is_blank(read(element(line, i)))) { continue(i + usize(1)); } else { break i; }
        } else {
            break len(line);
        }
    };
    let end = loop (i = start) {
        if (i < len(line)) {
            if (is_blank(read(element(line, i)))) { break i; } else { continue(i + usize(1)); }
        } else {
            break len(line);
        }
    };
    Range { start: start, end: end }
}

fn word_is(line: span<read,u8>, word: Range, want: span<read,u8>) -> bool {
    if (word@start > word@end || word@end > len(line)) {
        return false;
    } else { };
    if (word@end - word@start != len(want)) {
        return false;
    } else { };
    let found = subspan(line, word@start, len(want));
    loop (i = usize(0)) {
        if (i < len(want)) {
            if (read(element(found, i)) == read(element(want, i))) {
                continue(i + usize(1));
            } else {
                break false;
            }
        } else {
            break true;
        }
    }
}

fn is_empty(word: Range) -> bool {
    word@start >= word@end
}

fn parse_number(line: span<read,u8>, word: Range) -> Result<u32,LineError> {
    if (is_empty(word)) {
        return Result<u32,LineError>::Err(LineError::MissingField);
    } else { };
    loop (i = word@start, value = u32(0)) {
        if (i < word@end && i < len(line)) {
            let c = read(element(line, i));
            if (!is_digit(c)) {
                return Result<u32,LineError>::Err(LineError::BadNumber);
            } else { };
            if (value > u32(99999999)) {
                return Result<u32,LineError>::Err(LineError::BadNumber);
            } else { };
            continue(i + usize(1), value * u32(10) + digit_value(c));
        } else {
            return Result<u32,LineError>::Ok(value);
        }
    }
}

fn digit_value(c: u8) -> u32 {
    if (c >= u8(48) && c <= u8(57)) { u32(c - u8(48)) } else { u32(0) }
}

fn parse_place(line: span<read,u8>, word: Range) -> Result<usize,LineError> {
    if (is_empty(word)) {
        return Result<usize,LineError>::Err(LineError::MissingField);
    } else { };
    if (word@start < word@end && word@end <= len(line) && word@end - word@start == usize(2)) {
        let letter = read(element(line, word@start));
        let digit = read(element(line, word@start + usize(1)));
        if (letter == u8(87) && digit >= u8(49) && digit <= u8(51)) {
            Result<usize,LineError>::Ok(usize(digit - u8(49)))
        } else {
            Result<usize,LineError>::Err(LineError::BadPlace)
        }
    } else {
        Result<usize,LineError>::Err(LineError::BadPlace)
    }
}

fn nothing_after(line: span<read,u8>, last: Range) -> bool {
    is_empty(next_word(line, last@end))
}

fn parse_change(line: span<read,u8>, from: usize) -> Result<Change,LineError> {
    let place_word = next_word(line, from);
    let code_word = next_word(line, place_word@end);
    let amount_word = next_word(line, code_word@end);
    let place = match parse_place(line, place_word) {
        Ok(v) => { v },
        Err(e) => { return Result<Change,LineError>::Err(e); },
    };
    let code = match parse_number(line, code_word) {
        Ok(v) => { v },
        Err(e) => { return Result<Change,LineError>::Err(e); },
    };
    let amount = match parse_number(line, amount_word) {
        Ok(v) => { v },
        Err(e) => { return Result<Change,LineError>::Err(e); },
    };
    if (nothing_after(line, amount_word)) {
        Result<Change,LineError>::Ok(Change { place: place, code: code, amount: amount })
    } else {
        Result<Change,LineError>::Err(LineError::TooMuchText)
    }
}

fn parse_transfer(line: span<read,u8>, from: usize) -> Result<Transfer,LineError> {
    let source_word = next_word(line, from);
    let source = match parse_place(line, source_word) {
        Ok(v) => { v },
        Err(e) => { return Result<Transfer,LineError>::Err(e); },
    };
    match parse_change(line, source_word@end) {
        Ok(rest) => {
            if (rest@place == source) {
                Result<Transfer,LineError>::Err(LineError::BadPlace)
            } else {
                Result<Transfer,LineError>::Ok(Transfer {
                    from: source,
                    to: rest@place,
                    code: rest@code,
                    amount: rest@amount,
                })
            }
        },
        Err(e) => { Result<Transfer,LineError>::Err(e) },
    }
}

fn parse_new_item(line: span<read,u8>, from: usize) -> Result<NewItem,LineError> {
    let code_word = next_word(line, from);
    let reorder_word = next_word(line, code_word@end);
    let code = match parse_number(line, code_word) {
        Ok(v) => { v },
        Err(e) => { return Result<NewItem,LineError>::Err(e); },
    };
    let reorder = match parse_number(line, reorder_word) {
        Ok(v) => { v },
        Err(e) => { return Result<NewItem,LineError>::Err(e); },
    };
    if (nothing_after(line, reorder_word)) {
        Result<NewItem,LineError>::Ok(NewItem { code: code, reorder: reorder })
    } else {
        Result<NewItem,LineError>::Err(LineError::TooMuchText)
    }
}

fn parse_command(line: span<read,u8>) -> Result<Command,LineError> {
    let head = next_word(line, usize(0));
    if (is_empty(head)) {
        return Result<Command,LineError>::Ok(Command::Nothing);
    } else { };
    if (head@start < len(line)) {
        if (read(element(line, head@start)) == u8(35)) {
            return Result<Command,LineError>::Ok(Command::Nothing);
        } else { };
    } else { };
    let item = Array<u8,4>{u8(105), u8(116), u8(101), u8(109)};
    let receive = Array<u8,2>{u8(105), u8(110)};
    let ship = Array<u8,3>{u8(111), u8(117), u8(116)};
    let carry = Array<u8,4>{u8(109), u8(111), u8(118), u8(101)};
    let recount = Array<u8,5>{u8(99), u8(111), u8(117), u8(110), u8(116)};
    if (loan_read(item) { |r| word_is(line, head, array_span(r)) }) {
        return match parse_new_item(line, head@end) {
            Ok(v) => { Result<Command,LineError>::Ok(Command::AddItem(v)) },
            Err(e) => { Result<Command,LineError>::Err(e) },
        };
    } else { };
    if (loan_read(receive) { |r| word_is(line, head, array_span(r)) }) {
        return match parse_change(line, head@end) {
            Ok(v) => { Result<Command,LineError>::Ok(Command::Receive(v)) },
            Err(e) => { Result<Command,LineError>::Err(e) },
        };
    } else { };
    if (loan_read(ship) { |r| word_is(line, head, array_span(r)) }) {
        return match parse_change(line, head@end) {
            Ok(v) => { Result<Command,LineError>::Ok(Command::Ship(v)) },
            Err(e) => { Result<Command,LineError>::Err(e) },
        };
    } else { };
    if (loan_read(carry) { |r| word_is(line, head, array_span(r)) }) {
        return match parse_transfer(line, head@end) {
            Ok(v) => { Result<Command,LineError>::Ok(Command::Carry(v)) },
            Err(e) => { Result<Command,LineError>::Err(e) },
        };
    } else { };
    if (loan_read(recount) { |r| word_is(line, head, array_span(r)) }) {
        return match parse_change(line, head@end) {
            Ok(v) => { Result<Command,LineError>::Ok(Command::Recount(v)) },
            Err(e) => { Result<Command,LineError>::Err(e) },
        };
    } else { };
    Result<Command,LineError>::Err(LineError::UnknownCommand)
}

fn open_ledger(items: usize, moves: usize) -> Option<Ledger> {
    if (items > usize(100000) || moves > usize(1000000)) {
        return Option<Ledger>::None;
    } else { };
    let item_table = match try_heap_array<Item>(items) {
        None => { return Option<Ledger>::None; },
        Some(b) => { b },
    };
    let index = match try_heap_array<usize>(items * usize(2) + usize(1)) {
        None => {
            release_heap(item_table);
            return Option<Ledger>::None;
        },
        Some(b) => { b },
    };
    let stock = match try_heap_array<u32>(items * usize(3)) {
        None => {
            release_heap(item_table);
            release_heap(index);
            return Option<Ledger>::None;
        },
        Some(b) => { b },
    };
    let move_table = match try_heap_array<Move>(moves) {
        None => {
            release_heap(item_table);
            release_heap(index);
            release_heap(stock);
            return Option<Ledger>::None;
        },
        Some(b) => { b },
    };
    match try_heap_array<Refusal>(moves) {
        None => {
            release_heap(item_table);
            release_heap(index);
            release_heap(stock);
            release_heap(move_table);
            Option<Ledger>::None
        },
        Some(refusals) => {
            Option<Ledger>::Some(Ledger {
                items: item_table,
                item_count: usize(0),
                index: index,
                stock: stock,
                moves: move_table,
                move_count: usize(0),
                refusals: refusals,
                refusal_count: usize(0),
            })
        },
    }
}

fn close_ledger(ledger: Ledger) -> unit {
    let Ledger { items, item_count, index, stock, moves, move_count, refusals, refusal_count } = ledger;
    release_heap(items);
    release_heap(index);
    release_heap(stock);
    release_heap(moves);
    release_heap(refusals)
}

fn index_start(code: u32, size: usize) -> usize {
    if (size == usize(0)) {
        usize(0)
    } else {
        usize(m32(usize(code)) * m32(2654435761)) % size
    }
}

fn find_item(ledger: ref<read,Ledger>, code: u32) -> Option<usize> {
    let index = array_span(ledger@index);
    let items = array_span(ledger@items);
    let size = len(index);
    loop (at = index_start(code, size), tried = usize(0)) {
        if (tried < size && at < size) {
            let entry = read(element(index, at));
            if (entry == usize(0) || entry > len(items)) {
                break Option<usize>::None;
            } else { };
            let item = read(element(items, entry - usize(1)));
            if (item@code == code) {
                break Option<usize>::Some(entry - usize(1));
            } else { };
            continue({ at + usize(1) } % size, tried + usize(1));
        } else {
            break Option<usize>::None;
        }
    }
}

fn index_item(index: span<write,usize>, code: u32, position: usize) -> bool {
    let size = len(index);
    if (position >= usize(100000)) {
        return false;
    } else { };
    loop (at = index_start(code, size), tried = usize(0)) {
        if (tried < size && at < size) {
            if (read(element(index, at)) == usize(0)) {
                store(element(index, at), position + usize(1));
                break true;
            } else {
                continue({ at + usize(1) } % size, tried + usize(1));
            }
        } else {
            break false;
        }
    }
}

fn add_item(ledger: ref<write,Ledger>, item: NewItem) -> Option<LineError> {
    match find_item(ledger, item@code) {
        Some(at) => { return Option<LineError>::Some(LineError::KnownItem(item@code)); },
        None => { unit },
    };
    let items = array_span(ledger@items);
    let count = read(ledger@item_count);
    if (count < len(items)) {
        if (index_item(array_span(ledger@index), item@code, count)) {
            store(element(items, count), Item { code: item@code, reorder: item@reorder });
            store(ledger@item_count, count + usize(1));
            Option<LineError>::None
        } else {
            Option<LineError>::Some(LineError::NoRoom)
        }
    } else {
        Option<LineError>::Some(LineError::NoRoom)
    }
}

fn stock_place(size: usize, item: usize, place: usize) -> Option<usize> {
    if (item < size / usize(3) && place < usize(3)) {
        Option<usize>::Some(item * usize(3) + place)
    } else {
        Option<usize>::None
    }
}

fn stock_at(ledger: ref<read,Ledger>, item: usize, place: usize) -> u32 {
    let stock = array_span(ledger@stock);
    match stock_place(len(stock), item, place) {
        None => { u32(0) },
        Some(at) => { if (at < len(stock)) { read(element(stock, at)) } else { u32(0) } },
    }
}

fn set_stock(ledger: ref<write,Ledger>, item: usize, place: usize, amount: u32) -> unit {
    let stock = array_span(ledger@stock);
    match stock_place(len(stock), item, place) {
        None => { unit },
        Some(at) => { if (at < len(stock)) { store(element(stock, at), amount) } else { } },
    }
}

fn note_move(ledger: ref<write,Ledger>, entry: Move) -> unit {
    let moves = array_span(ledger@moves);
    let count = read(ledger@move_count);
    if (count < len(moves)) {
        store(element(moves, count), entry);
        store(ledger@move_count, count + usize(1));
    } else { }
}

fn receive(ledger: ref<write,Ledger>, item: usize, change: Change) -> Option<LineError> {
    let old = stock_at(ledger, item, change@place);
    if (change@amount > u32(1000000000) || old > u32(1000000000) - change@amount) {
        return Option<LineError>::Some(LineError::TooMany(change@code));
    } else { };
    set_stock(ledger, item, change@place, old + change@amount);
    Option<LineError>::None
}

fn ship(ledger: ref<write,Ledger>, item: usize, change: Change) -> Option<LineError> {
    let old = stock_at(ledger, item, change@place);
    if (change@amount > old) {
        Option<LineError>::Some(LineError::NotEnough(old))
    } else {
        set_stock(ledger, item, change@place, old - change@amount);
        Option<LineError>::None
    }
}

fn place_number(place: usize) -> u8 {
    if (place < usize(200)) { u8(place) + u8(1) } else { u8(0) }
}

fn change_stock(ledger: ref<write,Ledger>, line: u32, kind: u8, change: Change) -> Option<LineError> {
    let item = match find_item(ledger, change@code) {
        None => { return Option<LineError>::Some(LineError::UnknownItem(change@code)); },
        Some(at) => { at },
    };
    let outcome = if (kind == u8(73)) {
        receive(ledger, item, change)
    } else {
        if (kind == u8(79)) {
            ship(ledger, item, change)
        } else {
            set_stock(ledger, item, change@place, change@amount);
            Option<LineError>::None
        }
    };
    match outcome {
        None => {
            let place = place_number(change@place);
            note_move(ledger, Move {
                line: line,
                kind: kind,
                item: change@code,
                from: place,
                to: place,
                amount: change@amount,
            });
        },
        Some(e) => { unit },
    };
    outcome
}

fn carry_stock(ledger: ref<write,Ledger>, line: u32, t: Transfer) -> Option<LineError> {
    let item = match find_item(ledger, t@code) {
        None => { return Option<LineError>::Some(LineError::UnknownItem(t@code)); },
        Some(at) => { at },
    };
    match ship(ledger, item, Change { place: t@from, code: t@code, amount: t@amount }) {
        Some(e) => { return Option<LineError>::Some(e); },
        None => { unit },
    };
    match receive(ledger, item, Change { place: t@to, code: t@code, amount: t@amount }) {
        None => {
            note_move(ledger, Move {
                line: line,
                kind: u8(77),
                item: t@code,
                from: place_number(t@from),
                to: place_number(t@to),
                amount: t@amount,
            });
            Option<LineError>::None
        },
        Some(e) => {
            receive(ledger, item, Change { place: t@from, code: t@code, amount: t@amount });
            Option<LineError>::Some(e)
        },
    }
}

fn apply(ledger: ref<write,Ledger>, line: u32, command: Command) -> Option<LineError> {
    match command {
        Nothing => { Option<LineError>::None },
        AddItem(item) => { add_item(ledger, item) },
        Receive(change) => { change_stock(ledger, line, u8(73), change) },
        Ship(change) => { change_stock(ledger, line, u8(79), change) },
        Carry(t) => { carry_stock(ledger, line, t) },
        Recount(change) => { change_stock(ledger, line, u8(67), change) },
    }
}

fn describe(line: u32, e: LineError) -> Refusal {
    match e {
        UnknownCommand => { Refusal { line: line, reason: u8(1), detail: u32(0) } },
        MissingField => { Refusal { line: line, reason: u8(2), detail: u32(0) } },
        BadNumber => { Refusal { line: line, reason: u8(3), detail: u32(0) } },
        BadPlace => { Refusal { line: line, reason: u8(4), detail: u32(0) } },
        TooMuchText => { Refusal { line: line, reason: u8(5), detail: u32(0) } },
        UnknownItem(code) => { Refusal { line: line, reason: u8(6), detail: code } },
        KnownItem(code) => { Refusal { line: line, reason: u8(7), detail: code } },
        NotEnough(left) => { Refusal { line: line, reason: u8(8), detail: left } },
        TooMany(code) => { Refusal { line: line, reason: u8(9), detail: code } },
        NoRoom => { Refusal { line: line, reason: u8(10), detail: u32(0) } },
    }
}

fn refuse(ledger: ref<write,Ledger>, refusal: Refusal) -> unit {
    let refusals = array_span(ledger@refusals);
    let count = read(ledger@refusal_count);
    if (count < len(refusals)) {
        store(element(refusals, count), refusal);
        store(ledger@refusal_count, count + usize(1));
    } else { }
}

fn run_line(ledger: ref<write,Ledger>, number: u32, line: span<read,u8>) -> unit {
    match parse_command(line) {
        Err(e) => { refuse(ledger, describe(number, e)) },
        Ok(command) => {
            match apply(ledger, number, command) {
                None => { unit },
                Some(e) => { refuse(ledger, describe(number, e)) },
            }
        },
    }
}

fn run_text(ledger: ref<write,Ledger>, text: span<read,u8>) -> u32 {
    loop (start = usize(0), number = u32(1)) {
        if (start >= len(text) || number == u32(4294967295)) {
            break number - u32(1);
        } else { };
        let end = line_end(text, start);
        if (end < start || end > len(text)) {
            break number - u32(1);
        } else { };
        run_line(ledger, number, subspan(text, start, end - start));
        if (end == len(text)) {
            break number;
        } else {
            continue(end + usize(1), number + u32(1));
        }
    }
}

fn grow_page(page: ref<write,Page>, more: usize) -> bool {
    let used = read(page@used);
    if (used > usize(10000000) || more > usize(10000000)) {
        return false;
    } else { };
    match try_heap_array<u8>({ used + more } * usize(2)) {
        None => { false },
        Some(bigger) => {
            let copied = loan_write(bigger) { |w|
                let to = array_span(w);
                let from = array_span(page@text);
                if (used <= len(from) && used <= len(to)) {
                    copy_elements(subspan(to, usize(0), used), subspan(from, usize(0), used));
                    true
                } else {
                    false
                }
            };
            if (copied) {
                release_heap(replace(page@text, bigger));
            } else {
                release_heap(bigger);
            };
            copied
        },
    }
}

fn put_text(page: ref<write,Page>, piece: span<read,u8>) -> unit {
    let before = read(page@used);
    let size = len(array_span(page@text));
    if (before > size || len(piece) > size - before) {
        if (!grow_page(page, len(piece))) {
            store(page@lost, true);
            return unit;
        } else { };
    } else { };
    let text = array_span(page@text);
    let used = read(page@used);
    if (used <= len(text) && len(piece) <= len(text) - used) {
        copy_elements(subspan(text, used, len(piece)), piece);
        store(page@used, used + len(piece));
    } else {
        store(page@lost, true);
    }
}

fn put_byte(page: ref<write,Page>, c: u8) -> unit {
    let one = Array<u8,1>{c};
    loan_read(one) { |r| put_text(page, array_span(r)) }
}

fn put_number(page: ref<write,Page>, value: u64) -> unit {
    if (value >= u64(10)) {
        put_number(page, value / u64(10));
    } else { };
    put_byte(page, u8(48) + u8(value % u64(10)))
}

fn put_place(page: ref<write,Page>, place: usize) -> unit {
    put_byte(page, u8(87));
    put_byte(page, u8(48) + place_number(place) % u8(10))
}

fn total_of(ledger: ref<read,Ledger>, item: usize) -> u64 {
    loop (place = usize(0), sum = u64(0)) {
        if (place < place_count() && place < usize(3)) {
            let here = u64(stock_at(ledger, item, place));
            if (sum <= u64(1000000000000)) {
                continue(place + usize(1), sum + here);
            } else {
                break sum;
            }
        } else {
            break sum;
        }
    }
}

fn next_code(items: span<read,Item>, after: Option<u32>) -> Option<usize> {
    loop (i = usize(0), best = Option<usize>::None) {
        if (i < len(items)) {
            let candidate = read(element(items, i));
            let code = candidate@code;
            let passed = match after {
                None => { true },
                Some(last) => { code > last },
            };
            let better = match best {
                None => { true },
                Some(b) => {
                    if (b < len(items)) {
                        let held = read(element(items, b));
                        code < held@code
                    } else {
                        true
                    }
                },
            };
            continue(i + usize(1), if (passed && better) { Option<usize>::Some(i) } else { best });
        } else {
            break best;
        }
    }
}

fn put_item_line(page: ref<write,Page>, ledger: ref<read,Ledger>, at: usize, item: Item) -> unit {
    let label = Array<u8,5>{u8(105), u8(116), u8(101), u8(109), u8(32)};
    let total_label = Array<u8,7>{u8(32), u8(116), u8(111), u8(116), u8(97), u8(108), u8(32)};
    loan_read(label) { |r| put_text(page, array_span(r)) };
    put_number(page, u64(item@code));
    loop (place = usize(0)) {
        if (place < usize(3)) {
            put_byte(page, u8(32));
            put_place(page, place);
            put_byte(page, u8(61));
            put_number(page, u64(stock_at(ledger, at, place)));
            continue(place + usize(1));
        } else {
            break unit;
        }
    };
    loan_read(total_label) { |r| put_text(page, array_span(r)) };
    put_number(page, total_of(ledger, at));
    put_byte(page, u8(10))
}

fn put_short_line(page: ref<write,Page>, item: Item, missing: u64) -> unit {
    let label = Array<u8,6>{u8(111), u8(114), u8(100), u8(101), u8(114), u8(32)};
    let need = Array<u8,6>{u8(32), u8(110), u8(101), u8(101), u8(100), u8(32)};
    loan_read(label) { |r| put_text(page, array_span(r)) };
    put_number(page, u64(item@code));
    loan_read(need) { |r| put_text(page, array_span(r)) };
    put_number(page, missing);
    put_byte(page, u8(10))
}

fn put_items(page: ref<write,Page>, ledger: ref<read,Ledger>, short_only: bool) -> u32 {
    let all = array_span(ledger@items);
    let count = read(ledger@item_count);
    if (count > len(all)) {
        return u32(0);
    } else { };
    let items = subspan(all, usize(0), count);
    loop (after = Option<u32>::None, written = u32(0)) {
        let at = match next_code(items, after) {
            None => { break written; },
            Some(at) => { at },
        };
        if (at >= len(items) || written == u32(4294967295)) {
            break written;
        } else { };
        let item = read(element(items, at));
        let code = Option<u32>::Some(item@code);
        if (short_only) {
            let held = total_of(ledger, at);
            if (held < u64(item@reorder)) {
                put_short_line(page, item, u64(item@reorder) - held);
                continue(code, written + u32(1));
            } else {
                continue(code, written);
            }
        } else {
            put_item_line(page, ledger, at, item);
            continue(code, written + u32(1));
        }
    }
}

fn place_total(ledger: ref<read,Ledger>, place: usize) -> u64 {
    let count = read(ledger@item_count);
    loop (i = usize(0), sum = u64(0)) {
        if (i < count) {
            let here = u64(stock_at(ledger, i, place));
            if (sum > u64(1000000000000000000)) {
                break sum;
            } else { };
            continue(i + usize(1), sum + here);
        } else {
            break sum;
        }
    }
}

fn put_places(page: ref<write,Page>, ledger: ref<read,Ledger>) -> u64 {
    let label = Array<u8,6>{u8(112), u8(108), u8(97), u8(99), u8(101), u8(32)};
    loop (place = usize(0), sum = u64(0)) {
        if (place < usize(3)) {
            let here = place_total(ledger, place);
            loan_read(label) { |r| put_text(page, array_span(r)) };
            put_place(page, place);
            put_byte(page, u8(32));
            put_number(page, here);
            put_byte(page, u8(10));
            if (here <= u64(18446744073709551615) - sum) {
                continue(place + usize(1), sum + here);
            } else {
                break sum;
            }
        } else {
            break sum;
        }
    }
}

fn put_refusals(page: ref<write,Page>, ledger: ref<read,Ledger>) -> unit {
    let label = Array<u8,5>{u8(108), u8(105), u8(110), u8(101), u8(32)};
    let reason_label = Array<u8,8>{u8(32), u8(114), u8(101), u8(97), u8(115), u8(111), u8(110), u8(32)};
    let refusals = array_span(ledger@refusals);
    let count = read(ledger@refusal_count);
    loop (i = usize(0)) {
        if (i < count && i < len(refusals)) {
            let refusal = read(element(refusals, i));
            loan_read(label) { |r| put_text(page, array_span(r)) };
            put_number(page, u64(refusal@line));
            loan_read(reason_label) { |r| put_text(page, array_span(r)) };
            put_number(page, u64(refusal@reason));
            put_byte(page, u8(32));
            put_number(page, u64(refusal@detail));
            put_byte(page, u8(10));
            continue(i + usize(1));
        } else {
            break unit;
        }
    }
}

fn largest_move(ledger: ref<read,Ledger>) -> Option<Move> {
    let moves = array_span(ledger@moves);
    let count = read(ledger@move_count);
    loop (i = usize(0), best = Option<Move>::None) {
        if (i < count && i < len(moves)) {
            let move_here = read(element(moves, i));
            let better = match best {
                None => { true },
                Some(b) => { move_here@amount > b@amount },
            };
            continue(i + usize(1), if (better) { Option<Move>::Some(move_here) } else { best });
        } else {
            break best;
        }
    }
}

fn put_largest(page: ref<write,Page>, ledger: ref<read,Ledger>) -> unit {
    let label = Array<u8,8>{u8(108), u8(97), u8(114), u8(103), u8(101), u8(115), u8(116), u8(32)};
    match largest_move(ledger) {
        None => { unit },
        Some(m) => {
            loan_read(label) { |r| put_text(page, array_span(r)) };
            put_byte(page, m@kind);
            put_byte(page, u8(32));
            put_number(page, u64(m@item));
            put_byte(page, u8(32));
            put_number(page, u64(m@amount));
            put_byte(page, u8(32));
            put_number(page, u64(m@line));
            put_byte(page, u8(10));
        },
    }
}

fn write_report(page: ref<write,Page>, ledger: ref<read,Ledger>) -> Totals {
    put_items(page, ledger, false);
    let units = put_places(page, ledger);
    let short = put_items(page, ledger, true);
    put_largest(page, ledger);
    put_refusals(page, ledger);
    Totals { units: units, items_short: short }
}

fn close_page(page: Page) -> unit {
    let Page { text, used, lost } = page;
    release_heap(text)
}

fn copy_page(page: ref<read,Page>, out: span<write,u8>, used: ref<write,usize>) -> i32 {
    let text = array_span(page@text);
    let count = read(page@used);
    if (read(page@lost) || count > len(text)) {
        return i32(-2);
    } else { };
    if (count > len(out)) {
        return i32(-3);
    } else { };
    copy_elements(subspan(out, usize(0), count), subspan(text, usize(0), count));
    store(used, count);
    i32(0)
}

export(c) fn run_ledger(nonnull commands: span<read,u8>, max_items: usize, nonnull report: span<write,u8>, nonnull used: ref<write,usize>, nonnull units: ref<write,u64>) -> i32 {
    store(used, usize(0));
    store(units, u64(0));
    let page = match try_heap_array<u8>(usize(64)) {
        None => { return i32(-1); },
        Some(text) => { Page { text: text, used: usize(0), lost: false } },
    };
    match open_ledger(max_items, usize(200)) {
        None => {
            close_page(page);
            i32(-1)
        },
        Some(ledger) => {
            loan_write(ledger) { |w| run_text(w, commands) };
            let totals = loan_read(ledger) { |l|
                loan_write(page) { |p| write_report(p, l) }
            };
            close_ledger(ledger);
            store(units, totals@units);
            let outcome = loan_read(page) { |p| copy_page(p, report, used) };
            close_page(page);
            close_page(page);
            if (outcome == i32(0)) {
                if (totals@items_short <= u32(1000000)) { i32(totals@items_short) } else { i32(1000000) }
            } else {
                outcome
            }
        },
    }
}
