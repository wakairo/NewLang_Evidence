// bit 1: single byte class known, bit 2: prints, bit 4: in word
export(c) fn byte_class_value(nonnull isprint: ref<read,Array<bool,256>>, nonnull isspace: ref<read,Array<bool,256>>, wide_char: u32, single_byte: bool) -> u8 {
    if (single_byte) {
      if (wide_char <= u32(255)) {
        let i = usize(wide_char);
        let a = if (read(element(array_span(isprint), i))) { u8(2) } else { u8(0) };
        let b = if (read(element(array_span(isspace), i))) { u8(0) } else { u8(4) };
        let k = u8(1) + a;
        return k + b;
      } else { return u8(0); }
    } else { return u8(0); }
}
