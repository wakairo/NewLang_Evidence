export(c) fn wc_run(nonnull text: span<read,u8>, nonnull isprint: ref<read,Array<bool,256>>, nonnull isspace: ref<read,Array<bool,256>>,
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
            let pr = read(element(p, j)); let sp = read(element(s, j));
            let q = if (pr) { pos + usize(1) } else { pos };
            if (sp) { continue(i + usize(1), l, w, q, top, false); } else {
                if (inw) { continue(i + usize(1), l, w, q, top, true); } else { continue(i + usize(1), l, w + usize(1), q, top, true); }
            }
        } else { store(lines, l); store(words, w); store(linepos, pos); store(longest, top); store(in_word, inw); return n; }
    }
}
