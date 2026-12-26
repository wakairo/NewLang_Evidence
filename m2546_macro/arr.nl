unchecked extern(c, hdr_m) fn h(p: ref<read,Array<u8,2>>) -> i32;
export(c) fn go(nonnull p: ref<read,Array<u8,2>>) -> i32 { h(p) }
