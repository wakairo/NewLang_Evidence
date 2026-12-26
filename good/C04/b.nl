unchecked extern(c) fn x_desc(s: Option<span<read,u16>>) -> i32;
export(c) fn go(s: Option<span<read,u16>>) -> i32 {
    match s {
        None => { x_desc(Option<span<read,u16>>::None) },
        Some(t) => { x_desc(Option<span<read,u16>>::Some(t)) },
    }
}
