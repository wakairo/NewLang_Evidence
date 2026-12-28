struct Item {
    code: u32,
    quantity: u64,
    held: u64,
    value: u64,
    reorder: u64,
    moves: u32
}

struct Slip {
    kind: u8,
    code: u32,
    quantity: u64,
    unit_cost: u64
}

struct Refusal {
    slip: usize,
    reason: u8
}

struct Shortfall {
    code: u32,
    missing: u64
}

struct Ledger {
    items: HeapArray<Item>,
    item_count: usize,
    refusals: HeapArray<Refusal>,
    refusal_count: usize,
    issued_value: u64
}

struct Summary {
    total_value: u64,
    total_quantity: u64,
    short_items: usize
}

sum Reason {
    UnknownItem,
    Shortage,
    ZeroQuantity,
    TooLarge,
    BadKind,
    NotHeld,
}

sum Outcome {
    Accepted(u64),
    Refused(Reason),
}

sum Registration {
    Added(usize),
    Duplicate(usize),
    TableFull,
}

fn reason_code(reason: Reason) -> u8 {
    match reason {
        UnknownItem => { u8(1) },
        Shortage => { u8(2) },
        ZeroQuantity => { u8(3) },
        TooLarge => { u8(4) },
        BadKind => { u8(5) },
        NotHeld => { u8(6) },
    }
}

fn product(a: u64, b: u64) -> Option<u64> {
    if (b == u64(0)) {
        Option<u64>::Some(u64(0))
    } else {
        if (a <= u64(18446744073709551615) / b) {
            Option<u64>::Some(a * b)
        } else {
            Option<u64>::None
        }
    }
}

fn total(a: u64, b: u64) -> Option<u64> {
    if (a <= u64(18446744073709551615) - b) {
        Option<u64>::Some(a + b)
    } else {
        Option<u64>::None
    }
}

fn counted(moves: u32) -> u32 {
    if (moves < u32(4294967295)) { moves + u32(1) } else { moves }
}

fn open_ledger(item_limit: usize, refusal_limit: usize) -> Option<Ledger> {
    match try_heap_array<Item>(item_limit) {
        None => { Option<Ledger>::None },
        Some(items) => {
            match try_heap_array<Refusal>(refusal_limit) {
                None => {
                    release_heap(items);
                    Option<Ledger>::None
                },
                Some(refusals) => {
                    Option<Ledger>::Some(Ledger {
                        items: items,
                        item_count: usize(0),
                        refusals: refusals,
                        refusal_count: usize(0),
                        issued_value: u64(0)
                    })
                },
            }
        },
    }
}

fn close_ledger(ledger: Ledger) -> unit {
    let Ledger { items, item_count, refusals, refusal_count, issued_value } = ledger;
    release_heap(items);
    release_heap(refusals)
}

fn position_of(items: span<read,Item>, count: usize, code: u32) -> usize {
    loop (i = usize(0)) {
        if (i < count && i < len(items)) {
            let item = read(element(items, i));
            if (item@code < code) {
                continue(i + usize(1));
            } else {
                return i;
            }
        } else {
            return i;
        }
    }
}

fn find_item(items: span<read,Item>, count: usize, code: u32) -> Option<usize> {
    let at = position_of(items, count, code);
    if (at < count && at < len(items)) {
        let item = read(element(items, at));
        if (item@code == code) {
            Option<usize>::Some(at)
        } else {
            Option<usize>::None
        }
    } else {
        Option<usize>::None
    }
}

fn register(ledger: ref<write,Ledger>, code: u32, reorder: u64) -> Registration {
    let items = array_span(ledger@items);
    let count = read(ledger@item_count);
    if (count >= len(items)) {
        return Registration::TableFull;
    } else {
    };
    let at = position_of(items, count, code);
    if (at < count) {
        let present = read(element(items, at));
        if (present@code == code) {
            return Registration::Duplicate(at);
        } else {
        };
        let moved = count - at;
        if (moved < len(items) - at) {
            copy_elements(
                subspan(items, at + usize(1), moved),
                subspan(items, at, moved)
            );
        } else {
            return Registration::TableFull;
        };
    } else {
    };
    if (at < len(items)) {
        store(element(items, at), Item {
            code: code,
            quantity: u64(0),
            held: u64(0),
            value: u64(0),
            reorder: reorder,
            moves: u32(0)
        });
        store(ledger@item_count, count + usize(1));
        Registration::Added(at)
    } else {
        Registration::TableFull
    }
}

fn receive(place: ref<write,Item>, quantity: u64, unit_cost: u64) -> Outcome {
    let item = read(place);
    let cost = match product(quantity, unit_cost) {
        None => { return Outcome::Refused(Reason::TooLarge); },
        Some(c) => { c },
    };
    let new_quantity = match total(item@quantity, quantity) {
        None => { return Outcome::Refused(Reason::TooLarge); },
        Some(q) => { q },
    };
    let new_value = match total(item@value, cost) {
        None => { return Outcome::Refused(Reason::TooLarge); },
        Some(v) => { v },
    };
    store(place@quantity, new_quantity);
    store(place@value, new_value);
    store(place@moves, counted(item@moves));
    Outcome::Accepted(cost)
}

fn free_quantity(item: Item) -> u64 {
    if (item@held <= item@quantity) { item@quantity - item@held } else { u64(0) }
}

fn take_out(place: ref<write,Item>, quantity: u64) -> Outcome {
    let item = read(place);
    let on_hand = item@quantity;
    if (quantity > on_hand || on_hand == u64(0)) {
        return Outcome::Refused(Reason::Shortage);
    } else {
    };
    let scaled = match product(item@value, quantity) {
        None => { return Outcome::Refused(Reason::TooLarge); },
        Some(s) => { s },
    };
    let share = scaled / on_hand;
    let value = item@value;
    let taken = if (share <= value) { share } else { value };
    store(place@quantity, on_hand - quantity);
    store(place@value, value - taken);
    store(place@moves, counted(item@moves));
    Outcome::Accepted(taken)
}

fn issue(place: ref<write,Item>, quantity: u64) -> Outcome {
    if (quantity > free_quantity(read(place))) {
        Outcome::Refused(Reason::Shortage)
    } else {
        take_out(place, quantity)
    }
}

fn hold(place: ref<write,Item>, quantity: u64) -> Outcome {
    let item = read(place);
    if (quantity > free_quantity(item)) {
        return Outcome::Refused(Reason::Shortage);
    } else {
    };
    match total(item@held, quantity) {
        None => { Outcome::Refused(Reason::TooLarge) },
        Some(held) => {
            store(place@held, held);
            Outcome::Accepted(u64(0))
        },
    }
}

fn release_hold(place: ref<write,Item>, quantity: u64) -> Outcome {
    let held = read(place@held);
    if (quantity > held) {
        Outcome::Refused(Reason::NotHeld)
    } else {
        store(place@held, held - quantity);
        Outcome::Accepted(u64(0))
    }
}

fn issue_held(place: ref<write,Item>, quantity: u64) -> Outcome {
    let held = read(place@held);
    if (quantity > held) {
        return Outcome::Refused(Reason::NotHeld);
    } else {
    };
    let outcome = take_out(place, quantity);
    match outcome {
        Accepted(_) => { store(place@held, held - quantity) },
        Refused(_) => { unit },
    };
    outcome
}

fn add_issued_value(ledger: ref<write,Ledger>, outcome: Outcome) -> unit {
    match outcome {
        Accepted(cost) => {
            match total(read(ledger@issued_value), cost) {
                None => { unit },
                Some(sum_so_far) => { store(ledger@issued_value, sum_so_far) },
            }
        },
        Refused(_) => { unit },
    }
}

fn apply_slip(ledger: ref<write,Ledger>, slip: Slip) -> Outcome {
    if (slip@quantity == u64(0)) {
        return Outcome::Refused(Reason::ZeroQuantity);
    } else {
    };
    let items = array_span(ledger@items);
    let at = match find_item(items, read(ledger@item_count), slip@code) {
        None => { return Outcome::Refused(Reason::UnknownItem); },
        Some(found) => { found },
    };
    if (at >= len(items)) {
        return Outcome::Refused(Reason::UnknownItem);
    } else {
    };
    let place = element(items, at);
    if (slip@kind == u8(1)) {
        return receive(place, slip@quantity, slip@unit_cost);
    } else {
    };
    if (slip@kind == u8(3)) {
        return hold(place, slip@quantity);
    } else {
    };
    if (slip@kind == u8(4)) {
        return release_hold(place, slip@quantity);
    } else {
    };
    let outcome = if (slip@kind == u8(2)) {
        issue(place, slip@quantity)
    } else {
        if (slip@kind == u8(5)) {
            issue_held(place, slip@quantity)
        } else {
            Outcome::Refused(Reason::BadKind)
        }
    };
    add_issued_value(ledger, outcome);
    outcome
}

fn note_refusal(ledger: ref<write,Ledger>, slip: usize, reason: Reason) -> bool {
    let refusals = array_span(ledger@refusals);
    let count = read(ledger@refusal_count);
    if (count < len(refusals)) {
        store(element(refusals, count), Refusal { slip: slip, reason: reason_code(reason) });
        store(ledger@refusal_count, count + usize(1));
        true
    } else {
        false
    }
}

fn apply_all(ledger: ref<write,Ledger>, slips: span<read,Slip>) -> bool {
    loop (i = usize(0), all_noted = true) {
        if (i < len(slips)) {
            let slip = read(element(slips, i));
            match apply_slip(ledger, slip) {
                Accepted(_) => { continue(i + usize(1), all_noted); },
                Refused(reason) => {
                    let noted = note_refusal(ledger, i, reason);
                    continue(i + usize(1), all_noted && noted);
                },
            }
        } else {
            break all_noted;
        }
    }
}

fn insert_shortfall(list: span<write,Shortfall>, used: usize, entry: Shortfall) -> bool {
    if (used >= len(list)) {
        return false;
    } else {
    };
    loop (at = used) {
        if (at == usize(0)) {
            store(element(list, usize(0)), entry);
            return true;
        } else {
        };
        if (at < len(list)) {
            let before = read(element(list, at - usize(1)));
            if (before@missing < entry@missing) {
                store(element(list, at), before);
                continue(at - usize(1));
            } else {
                store(element(list, at), entry);
                return true;
            }
        } else {
            return false;
        }
    }
}

fn summarize(ledger: ref<read,Ledger>, list: span<write,Shortfall>) -> Option<Summary> {
    let items = array_span(ledger@items);
    let count = read(ledger@item_count);
    loop (i = usize(0), value = u64(0), quantity = u64(0), short_items = usize(0)) {
        if (i < count && i < len(items)) {
            let item = read(element(items, i));
            let next_value = match total(value, item@value) {
                None => { return Option<Summary>::None; },
                Some(v) => { v },
            };
            let next_quantity = match total(quantity, item@quantity) {
                None => { return Option<Summary>::None; },
                Some(q) => { q },
            };
            if (item@quantity < item@reorder && short_items < len(list)) {
                let missing = item@reorder - item@quantity;
                let entry = Shortfall { code: item@code, missing: missing };
                if (insert_shortfall(list, short_items, entry)) {
                    continue(i + usize(1), next_value, next_quantity, short_items + usize(1));
                } else {
                    return Option<Summary>::None;
                }
            } else {
                continue(i + usize(1), next_value, next_quantity, short_items);
            }
        } else {
            return Option<Summary>::Some(Summary {
                total_value: value,
                total_quantity: quantity,
                short_items: short_items
            });
        }
    }
}

fn incoming(code: u32, quantity: u64, unit_cost: u64) -> Slip {
    Slip { kind: u8(1), code: code, quantity: quantity, unit_cost: unit_cost }
}

fn outgoing(code: u32, quantity: u64) -> Slip {
    Slip { kind: u8(2), code: code, quantity: quantity, unit_cost: u64(0) }
}

fn order_slip(kind: u8, quantity: u64) -> Slip {
    Slip { kind: kind, code: u32(200), quantity: quantity, unit_cost: u64(0) }
}

fn order_slips() -> Array<Slip,9> {
    Array<Slip,9>{
        order_slip(u8(3), u64(10)),
        order_slip(u8(2), u64(6)),
        order_slip(u8(2), u64(5)),
        order_slip(u8(3), u64(1)),
        order_slip(u8(4), u64(4)),
        order_slip(u8(2), u64(4)),
        order_slip(u8(5), u64(5)),
        order_slip(u8(5), u64(2)),
        order_slip(u8(4), u64(1))
    }
}

fn day_slips() -> Array<Slip,12> {
    Array<Slip,12>{
        incoming(u32(100), u64(10), u64(50)),
        incoming(u32(200), u64(30), u64(20)),
        incoming(u32(100), u64(10), u64(70)),
        outgoing(u32(100), u64(5)),
        outgoing(u32(200), u64(40)),
        incoming(u32(300), u64(8), u64(125)),
        outgoing(u32(999), u64(1)),
        outgoing(u32(200), u64(15)),
        incoming(u32(100), u64(0), u64(10)),
        outgoing(u32(300), u64(3)),
        Slip { kind: u8(9), code: u32(100), quantity: u64(1), unit_cost: u64(0) },
        outgoing(u32(100), u64(15))
    }
}

fn check_registration(ledger: ref<write,Ledger>) -> unit {
    let first = match register(ledger, u32(300), u64(12)) {
        Added(at) => { at },
        Duplicate(_) => { usize(90) },
        TableFull => { usize(91) },
    };
    assert(first == usize(0));
    let second = match register(ledger, u32(100), u64(5)) {
        Added(at) => { at },
        Duplicate(_) => { usize(90) },
        TableFull => { usize(91) },
    };
    assert(second == usize(0));
    let third = match register(ledger, u32(200), u64(20)) {
        Added(at) => { at },
        Duplicate(_) => { usize(90) },
        TableFull => { usize(91) },
    };
    assert(third == usize(1));
    let again = match register(ledger, u32(300), u64(1)) {
        Added(_) => { usize(90) },
        Duplicate(at) => { at },
        TableFull => { usize(91) },
    };
    assert(again == usize(2));
}

fn check_refusals(ledger: ref<read,Ledger>) -> unit {
    let refusals = array_span(ledger@refusals);
    let count = read(ledger@refusal_count);
    assert(count == usize(4));
    let expected = Array<Refusal,4>{
        Refusal { slip: usize(4), reason: u8(2) },
        Refusal { slip: usize(6), reason: u8(1) },
        Refusal { slip: usize(8), reason: u8(3) },
        Refusal { slip: usize(10), reason: u8(5) }
    };
    loan_read(expected) { |r|
        let wanted = array_span(r);
        loop (i = usize(0)) {
            if (i < len(wanted) && i < len(refusals)) {
                let want = read(element(wanted, i));
                let got = read(element(refusals, i));
                assert(want@slip == got@slip);
                assert(want@reason == got@reason);
                continue(i + usize(1));
            } else {
                break unit;
            }
        }
    }
}

fn refusal_at(ledger: ref<read,Ledger>, at: usize) -> Refusal {
    let refusals = array_span(ledger@refusals);
    if (at < len(refusals)) {
        read(element(refusals, at))
    } else {
        Refusal { slip: usize(0), reason: u8(0) }
    }
}

fn check_orders(ledger: ref<read,Ledger>) -> unit {
    let issued = read(ledger@issued_value);
    assert(issued == u64(2155));
    let refused = read(ledger@refusal_count);
    assert(refused == usize(7));
    let too_many = refusal_at(ledger, usize(4));
    assert(too_many@slip == usize(1));
    assert(too_many@reason == u8(2));
    let no_free = refusal_at(ledger, usize(5));
    assert(no_free@slip == usize(3));
    assert(no_free@reason == u8(2));
    let not_held = refusal_at(ledger, usize(6));
    assert(not_held@slip == usize(7));
    assert(not_held@reason == u8(6));
    let items = array_span(ledger@items);
    match find_item(items, read(ledger@item_count), u32(200)) {
        None => { assert(false) },
        Some(at) => {
            if (at < len(items)) {
                let item = read(element(items, at));
                assert(item@quantity == u64(1));
                assert(item@held == u64(0));
                assert(item@value == u64(20))
            } else {
                assert(false)
            }
        },
    }
}

fn check_report(ledger: ref<read,Ledger>) -> unit {
    let blank = Shortfall { code: u32(0), missing: u64(0) };
    let list = Array<Shortfall,8>{blank, blank, blank, blank, blank, blank, blank, blank};
    loan_write(list) { |w|
        let rows = array_span(w);
        match summarize(ledger, rows) {
            None => { assert(false) },
            Some(summary) => {
                assert(summary@total_value == u64(925));
                assert(summary@total_quantity == u64(20));
                assert(summary@short_items == usize(3));
                let top = read(element(rows, usize(0)));
                assert(top@code == u32(300));
                assert(top@missing == u64(7));
                let middle = read(element(rows, usize(1)));
                assert(middle@code == u32(100));
                assert(middle@missing == u64(5));
                let last = read(element(rows, usize(2)));
                assert(last@code == u32(200));
                assert(last@missing == u64(5));
            },
        }
    }
}

fn main() -> unit {
    match open_ledger(usize(16), usize(8)) {
        None => { unit },
        Some(ledger) => {
            loan_write(ledger) { |w| check_registration(w) };
            let slips = day_slips();
            let all_noted = loan_write(ledger) { |w|
                loan_read(slips) { |r| apply_all(w, array_span(r)) }
            };
            assert(all_noted);
            assert(ledger@issued_value == u64(1875));
            loan_read(ledger) { |r| check_refusals(r) };
            loan_read(ledger) { |r| check_report(r) };
            let orders = order_slips();
            let orders_noted = loan_write(ledger) { |w|
                loan_read(orders) { |r| apply_all(w, array_span(r)) }
            };
            assert(orders_noted);
            loan_read(ledger) { |r| check_orders(r) };
            close_ledger(ledger)
        },
    }
}
