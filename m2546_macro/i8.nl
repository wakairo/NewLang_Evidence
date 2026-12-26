unchecked extern(c, first_m) fn c_first(p: ref<read,i8>) -> u8;
export(c) fn go(nonnull p: ref<read,i8>) -> u8 { c_first(p) }
