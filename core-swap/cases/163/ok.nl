struct ByteClass { prints: bool, in_word: bool }
fn byte_class(isprint: ref<read,Array<bool,256>>, isspace: ref<read,Array<bool,256>>, wide_char: u32, single_byte: bool, out: ref<write,ByteClass>) -> bool {
    if (single_byte) {
      if (wide_char <= u32(255)) {
        let i = usize(wide_char);
        store(out@prints, read(element(array_span(isprint), i)));
        let space = read(element(array_span(isspace), i));
        store(out@in_word, if (space) { false } else { true });
        true
      } else { false }
    } else { false }
}
fn main() -> unit {
    let t = Array<bool,256>{false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false};
    let o = ByteClass { prints: false, in_word: false };
    let r = loan_read(t) { |a| loan_write(o) { |x| byte_class(a, a, u32(1), true, x) } };
    unit
}
