unchecked extern(c, first_as_arg_m) fn c_first(p: ref<read,u8>) -> u8;
export(c) fn go(nonnull p: ref<read,u8>) -> u8 { c_first(p) }
