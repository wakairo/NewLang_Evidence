unchecked extern(c) fn x_desc(s: Option<span<read,u16>>) -> i32;
export(c) fn go(s: Option<span<read,u16>>) -> i32 { x_desc(s) }
