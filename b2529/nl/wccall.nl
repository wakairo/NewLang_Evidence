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
export(c) fn wc_run_call(nonnull text: span<read,u8>, nonnull isprint: ref<read,Array<bool,256>>, nonnull isspace: ref<read,Array<bool,256>>,
        nonnull lines: ref<write,usize>, nonnull words: ref<write,usize>, nonnull linepos: ref<write,usize>, nonnull longest: ref<write,usize>, nonnull in_word: ref<write,bool>) -> usize {
    let n = len(text);
    let p = array_span(isprint); let s = array_span(isspace);
    loop (i = usize(0), l = usize(0), w = usize(0), pos = read(linepos), top = read(longest), inw = read(in_word)) {
        if (i < n) {
            let c = read(element(text, i));
            if (c >= u8(128)) { store(lines, l); store(words, w); store(linepos, pos); store(longest, top); store(in_word, inw); return i; } else { unit };
            if (pos > usize(9223372036854775807)) { store(lines, l); store(words, w); store(linepos, pos); store(longest, top); store(in_word, inw); return i; } else { unit };
            if (c == u8(10)) { let t = if (pos > top) { pos } else { top }; continue(i + usize(1), l + usize(1), w, usize(0), t, false); } else { unit };
            if (c == u8(13)) { let t = if (pos > top) { pos } else { top }; continue(i + usize(1), l, w, usize(0), t, false); } else { unit };
            if (c == u8(12)) { let t = if (pos > top) { pos } else { top }; continue(i + usize(1), l, w, usize(0), t, false); } else { unit };
            if (c == u8(9)) { let r = pos % usize(8); let k = usize(8) - r; continue(i + usize(1), l, w, pos + k, top, false); } else { unit };
            if (c == u8(32)) { continue(i + usize(1), l, w, pos + usize(1), top, false); } else { unit };
            if (c == u8(11)) { continue(i + usize(1), l, w, pos, top, false); } else { unit };
            let j = usize(c);
            let k = byte_class_value(isprint, isspace, u32(c), true); let low = k % u8(4); let pr = low >= u8(2); let sp = k < u8(4);
            let q = if (pr) { pos + usize(1) } else { pos };
            if (sp) { continue(i + usize(1), l, w, q, top, false); } else {
                if (inw) { continue(i + usize(1), l, w, q, top, true); } else { continue(i + usize(1), l, w + usize(1), q, top, true); }
            }
        } else { store(lines, l); store(words, w); store(linepos, pos); store(longest, top); store(in_word, inw); return n; }
    }
}
