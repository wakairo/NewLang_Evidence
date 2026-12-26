unchecked extern(c, first_m) fn c_first(p: ref<read,byte>) -> u8;
export(c) fn go(nonnull p: ref<read,byte>) -> u8 { c_first(p) }
