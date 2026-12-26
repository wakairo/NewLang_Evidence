unchecked extern(c, wide_m) fn c_first(p: ref<read,u32>) -> u32;
export(c) fn go(nonnull p: ref<read,u32>) -> u32 { c_first(p) }
