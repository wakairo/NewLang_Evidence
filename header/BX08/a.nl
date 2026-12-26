unchecked extern(c) fn x_f(s: span<read,u8>) -> i32;
export(c) fn go(nonnull s: span<read,u8>) -> i32 { x_f(s) }
