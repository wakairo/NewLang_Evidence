unchecked extern(c) fn x_desc(s: Option<span<read,u16>>) -> i32;
unchecked extern(c) fn x_desc_some(s: span<read,u16>) -> i32;
export(c) fn go(s: Option<span<read,u16>>) -> i32 {
    match s {
        Some(t) => { return x_desc_some(t); },
        None => { },
    };
    x_desc(Option<span<read,u16>>::None)
}
