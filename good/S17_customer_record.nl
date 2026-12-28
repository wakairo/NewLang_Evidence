struct Customer { id: u32, active: bool, balance: i64 }

fn put_u64(out: span<write,u8>, at: usize, count: usize, value: u64) -> bool {
    if (at > len(out) || count > len(out) - at) { return false; } else { };
    let field = subspan(out, at, count);
    loop (left = count, rest = value) {
        if (left > usize(0) && left <= len(field)) {
            let i = left - usize(1);
            store(element(field, i), u8(rest % u64(256)));
            continue(i, rest / u64(256));
        } else { break rest == u64(0); }
    }
}

fn get_u64(from: span<read,u8>, at: usize, count: usize) -> u64 {
    if (at > len(from) || count > len(from) - at || count > usize(8)) { return u64(0); } else { };
    let field = subspan(from, at, count);
    loop (i = usize(0), value = u64(0)) {
        if (i < len(field)) {
            assert(value <= u64(72057594037927935));
            continue(i + usize(1), value * u64(256) + u64(read(element(field, i))));
        } else { break value; }
    }
}

fn write_customer(record: span<write,u8>, c: Customer, name: span<read,u8>) -> bool {
    if (len(record) != usize(32) || len(name) > usize(16)) { return false; } else { };
    let id_ok = put_u64(record, usize(0), usize(4), u64(c@id));
    let flag = if (c@active) { u64(1) } else { u64(0) };
    let flag_ok = put_u64(record, usize(4), usize(1), flag);
    let size_ok = put_u64(record, usize(5), usize(1), u64(len(name)));
    let negative = c@balance < i64(0);
    let magnitude = if (c@balance < i64(0)) {
        if (c@balance == i64(-9223372036854775808)) { return false; } else { u64(i64(0) - c@balance) }
    } else { u64(c@balance) };
    let sign_ok = put_u64(record, usize(6), usize(2), if (negative) { u64(1) } else { u64(0) });
    let balance_ok = put_u64(record, usize(8), usize(8), magnitude);
    copy_elements(subspan(record, usize(16), len(name)), name);
    id_ok && flag_ok && size_ok && sign_ok && balance_ok
}

fn read_customer(record: span<read,u8>) -> Option<Customer> {
    if (len(record) != usize(32)) { return Option<Customer>::None; } else { };
    let id = get_u64(record, usize(0), usize(4));
    let magnitude = get_u64(record, usize(8), usize(8));
    if (id > u64(4294967295) || magnitude > u64(9223372036854775807)) { return Option<Customer>::None; } else { };
    let negative = get_u64(record, usize(6), usize(2)) == u64(1);
    let balance = if (negative) { i64(0) - i64(magnitude) } else { i64(magnitude) };
    Option<Customer>::Some(Customer { id: u32(id), active: read(element(record, usize(4))) == u8(1), balance: balance })
}

fn charge(record: span<write,u8>, amount: i64) -> bool {
    match read_customer(record) {
        None => { false },
        Some(c) => {
            if (amount < i64(0) || c@balance < i64(-1000000) || amount > i64(1000000)) { return false; } else { };
            let next = c@balance - amount;
            let size = if (next < i64(0)) { u64(i64(0) - next) } else { u64(next) };
            put_u64(record, usize(6), usize(2), if (next < i64(0)) { u64(1) } else { u64(0) })
                && put_u64(record, usize(8), usize(8), size)
        },
    }
}

fn balance_of(record: span<read,u8>) -> i64 {
    match read_customer(record) { None => { i64(-999) }, Some(c) => { c@balance }, }
}

fn main() -> unit {
    match try_heap_array<u8>(usize(64)) {
        None => { assert(false); },
        Some(file) => {
            let name = Array<u8,6>{u8(84), u8(97), u8(110), u8(97), u8(107), u8(97)};
            let written = loan_write(file) { |f|
                loan_read(name) { |n|
                    let second = subspan(array_span(f), usize(32), usize(32));
                    write_customer(second, Customer { id: u32(70001), active: true, balance: i64(250) }, array_span(n))
                }
            };
            assert(written);
            let before = loan_read(file) { |f| balance_of(subspan(array_span(f), usize(32), usize(32))) };
            assert(before == i64(250));
            let charged = loan_write(file) { |f| charge(subspan(array_span(f), usize(32), usize(32)), i64(300)) };
            assert(charged);
            let after = loan_read(file) { |f| balance_of(subspan(array_span(f), usize(32), usize(32))) };
            assert(after == i64(-50));
            let letter = loan_read(file) { |f| read(element(array_span(f), usize(48))) };
            assert(letter == u8(84));
            let id_byte = loan_read(file) { |f| read(element(array_span(f), usize(33))) };
            assert(id_byte == u8(1));
            release_heap(file);
        },
    }
}
