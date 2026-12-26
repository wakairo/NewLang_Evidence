export(c) fn byte_class(nonnull isprint: ref<read,Array<bool,256>>, nonnull isspace: ref<read,Array<bool,256>>, wide_char: u32, single_byte: bool, nonnull prints: ref<write,bool>, nonnull in_word: ref<write,bool>) -> bool {
    if (single_byte) {
      if (wide_char <= u32(255)) {
        let i = usize(wide_char);
        store(prints, read(element(array_span(isprint), i)));
        let space = read(element(array_span(isspace), i));
        store(in_word, if (space) { false } else { true });
        true
      } else { false }
    } else { false }
}
