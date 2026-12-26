#!/usr/bin/env python3
"""callers.py coreutils-9.11 fold.fix.c outdir: write the callers of each version.

wc.c and fold.c are upstream's with the two fixes of #2518. Every version differs
from `orig` only at the call, so the libraries can be exchanged."""
import sys
from pathlib import Path
src, foldfix, out = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
out.mkdir(exist_ok=True)

def once(s, a, b):
    assert s.count(a) == 1, (s.count(a), a)
    return s.replace(a, b)
LIB = '#ifdef SAME_UNIT\n#include SAME_UNIT\n#else\n%s\n#endif\n'

wc = once((src/'src/wc.c').read_text(), """                  if (single_byte)
                    {
                      linepos""", """                  if (single_byte && wide_char <= UCHAR_MAX)
                    {
                      linepos""")
(out/'wc.orig.c').write_text(wc)
OLD = """                  if (single_byte && wide_char <= UCHAR_MAX)
                    {
                      linepos += wc_isprint[wide_char];
                      in_word2 = !wc_isspace[wide_char];
"""
call = once(wc, OLD, """                  bool prints = false, in_word_core = false;
                  if (byte_class (wc_isprint, wc_isspace, wide_char, single_byte,
                                  &prints, &in_word_core))
                    {
                      linepos += prints;
                      in_word2 = in_word_core;
""")
H = '#include "wc.h"\n'
(out/'wc.call.c').write_text(once(call, H, H + LIB % 'bool byte_class (bool const *, bool const *, uint32_t, bool, bool *, bool *);'))
value = once(wc, OLD, """                  uint8_t k = byte_class_value (wc_isprint, wc_isspace, wide_char,
                                                single_byte);
                  if (k)
                    {
                      linepos += k >> 1 & 1;
                      in_word2 = k >> 2 & 1;
""")
(out/'wc.value.c').write_text(once(value, H, H + LIB % 'uint8_t byte_class_value (bool const *, bool const *, uint32_t, bool);'))
run = once(wc, """              if (!in_shift && 0 <= *p && *p < 0x80)
                {
""", """              if (!in_shift && 0 <= *p && *p < 0x80)
                {
                  size_t l, w, pos = linepos, top = linelength;
                  size_t n = wc_run ((uint8_t const *) p, plim - p, wc_isprint,
                                     wc_isspace, &l, &w, &pos, &top, &in_word);
                  if (n)
                    {
                      lines += l;
                      words += w;
                      linepos = pos;
                      linelength = top;
                      p += n;
                      chars += n;
                      continue;
                    }
""")
(out/'wc.run.c').write_text(once(run, H, H + LIB % 'size_t wc_run (uint8_t const *, size_t, bool const *, bool const *, size_t *, size_t *, size_t *, size_t *, bool *);'))

fold = foldfix.read_text()
(out/'fold.orig.c').write_text(fold)
a = fold.index('  if (counting_mode != COUNT_BYTES)\n    {\n      if (g.ch ==')
b = fold.index('  return column;\n}', a)
call = fold[:a] + """  if (counting_mode == COUNT_BYTES)
    return column + g.len;
  bool control = g.ch == '\\b' || g.ch == '\\r' || g.ch == '\\t';
  size_t w = 1;
  if (counting_mode != COUNT_CHARACTERS && !control)
    {
      int width = c32width (g.ch);
      w = width < 0 ? 1 : width;
    }
  size_t last = last_character_width;
  column = adjust_column_core (&last, column, control ? g.ch : 0, w);
  last_character_width = last;
""" + fold[b:]
H = '#include "xdectoint.h"\n'
(out/'fold.call.c').write_text(once(call, H, H + LIB % 'size_t adjust_column_core (size_t *, size_t, uint8_t, size_t);'))
run = once(fold, """  mcel_t g;
  while ((g = mbbuf_get_char (&mbbuf)).ch != MBBUF_EOF)
    {
""", """  mcel_t g;
  while (true)
    {
      /* Take the plain characters that still fit on the line at once.  */
      idx_t room = MIN (mbbuf_avail (&mbbuf), sizeof line_out - 1 - offset_out);
      size_t n = fold_run ((uint8_t const *) mbbuf.buffer + mbbuf.offset, room,
                           &column, width);
      if (n)
        {
          memcpy (line_out + offset_out, mbbuf.buffer + mbbuf.offset, n);
          offset_out += n;
          mbbuf_advance (&mbbuf, n);
          last_character_width = 1;
        }
      if ((g = mbbuf_get_char (&mbbuf)).ch == MBBUF_EOF)
        break;
""")
(out/'fold.run.c').write_text(once(run, H, H + LIB % 'size_t fold_run (uint8_t const *, size_t, size_t *, size_t);'))
