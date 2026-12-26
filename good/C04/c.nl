unchecked extern(c) fn x_desc(s: Option<span<read,u16>>) -> i32;
fn mid(s: Option<span<read,u16>>) -> i32 {
    let r = x_desc(s);
    return r;
}
export(c) fn go(s: Option<span<read,u16>>) -> i32 { mid(s) }
