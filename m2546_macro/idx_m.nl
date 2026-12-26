unchecked extern(c, idx_m) fn c_first(p: span<read,u8>) -> u8;
export(c) fn go(nonnull p: span<read,u8>) -> u8 { c_first(p) }
