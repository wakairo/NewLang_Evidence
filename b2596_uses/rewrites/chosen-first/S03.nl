fn digit_value(b: u8) -> Option<i32> {
    if (b < u8(48)) { return Option<i32>::None; } else { };
    let d = b - u8(48);
    if (d > u8(9)) { return Option<i32>::None; } else { };
    Option<i32>::Some(i32(d))
}
fn parse_negative(text: span<read,u8>, start: usize) -> Result<i32,ParseError> {
    let least = i64(-2147483648);
    let value = loop (i = start, value = i64(0)) {
        if (i >= len(text)) { break value; } else { };
        let b = read(element(text, i));
        if (b < u8(48) || b > u8(57)) {
            return Result<i32,ParseError>::Err(ParseError::BadDigit(i));
        } else { };
        assert(value >= least && value <= i64(0));
        let next = value * i64(10) - i64(b - u8(48));
        if (next < least) { return Result<i32,ParseError>::Err(ParseError::TooLarge); } else { };
        continue(i + usize(1), next);
    };
    assert(value >= least && value <= i64(0));
    Result<i32,ParseError>::Ok(i32(value))
}
