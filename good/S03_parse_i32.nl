sum ParseError { Empty, BadDigit(usize), OutOfRange, }

fn parse_i32(text: span<read,u8>) -> Result<i32,ParseError> {
    let n = len(text);
    if (n == usize(0)) { return Result<i32,ParseError>::Err(ParseError::Empty); } else { };
    let negative = read(element(text, usize(0))) == u8(45);
    let first = if (negative) { usize(1) } else { usize(0) };
    if (first == n) { return Result<i32,ParseError>::Err(ParseError::Empty); } else { };
    let magnitude = loop (i = first, value = i64(0)) {
        if (i < n) {
            let c = read(element(text, i));
            if (c < u8(48) || c > u8(57)) {
                return Result<i32,ParseError>::Err(ParseError::BadDigit(i));
            } else {
                if (value < i64(0) || value > i64(2147483648)) {
                    return Result<i32,ParseError>::Err(ParseError::OutOfRange);
                } else {
                    continue(i + usize(1), value * i64(10) + i64(c - u8(48)));
                }
            }
        } else { break value; }
    };
    let signed = if (negative && magnitude >= i64(0)) { i64(0) - magnitude } else { magnitude };
    if (signed < i64(-2147483648) || signed > i64(2147483647)) {
        Result<i32,ParseError>::Err(ParseError::OutOfRange)
    } else {
        Result<i32,ParseError>::Ok(i32(signed))
    }
}

fn value_or(result: Result<i32,ParseError>, other: i32) -> i32 {
    match result { Ok(v) => { v }, Err(e) => { other }, }
}

fn error_code(result: Result<i32,ParseError>) -> usize {
    match result {
        Ok(v) => { usize(0) },
        Err(e) => {
            match e {
                Empty => { usize(1) },
                OutOfRange => { usize(2) },
                BadDigit(at) => { if (at < usize(1000)) { at + usize(10) } else { usize(3) } },
            }
        },
    }
}

fn main() -> unit {
    let a = Array<u8,11>{
        u8(45), u8(50), u8(49), u8(52), u8(55), u8(52), u8(56), u8(51), u8(54), u8(52), u8(56)
    };
    let low = loan_read(a) { |r| value_or(parse_i32(array_span(r)), i32(0)) };
    assert(low == i32(-2147483648));
    let b = Array<u8,10>{u8(50), u8(49), u8(52), u8(55), u8(52), u8(56), u8(51), u8(54), u8(52), u8(55)};
    let high = loan_read(b) { |r| value_or(parse_i32(array_span(r)), i32(0)) };
    assert(high == i32(2147483647));
    let c = Array<u8,10>{u8(50), u8(49), u8(52), u8(55), u8(52), u8(56), u8(51), u8(54), u8(52), u8(56)};
    let over = loan_read(c) { |r| error_code(parse_i32(array_span(r))) };
    assert(over == usize(2));
    let d = Array<u8,4>{u8(49), u8(50), u8(120), u8(52)};
    let bad = loan_read(d) { |r| error_code(parse_i32(array_span(r))) };
    assert(bad == usize(12));
    let e = Array<u8,1>{u8(45)};
    let empty = loan_read(e) { |r| error_code(parse_i32(array_span(r))) };
    assert(empty == usize(1));
    let f = Array<u8,23>{
        u8(57), u8(57), u8(57), u8(57), u8(57), u8(57), u8(57), u8(57), u8(57), u8(57), u8(57), u8(57), u8(57), u8(57), u8(57), u8(57),
        u8(57), u8(57), u8(57), u8(57), u8(57), u8(57), u8(57)
    };
    let huge = loan_read(f) { |r| error_code(parse_i32(array_span(r))) };
    assert(huge == usize(2));
}
