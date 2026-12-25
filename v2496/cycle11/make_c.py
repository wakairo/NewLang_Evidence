"""zlib 1.3.2 の2つの関数に、make.py と同じ誤りを1つずつ入れる。python3 -I make_c.py ZLIB_DIR OUT
本体は zlib の文字のまま。struct は、使う field だけの小さい形にした"""
import pathlib, sys

Z, O = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
O.mkdir(parents=True, exist_ok=True)


def cut(text, start, end="\n}\n"):
    a = text.index(start)
    return text[a:text.index(end, a) + len(end)]


HEAD = "#include <stdint.h>\n#include <stdlib.h>\n#include <string.h>\n"
T32 = HEAD + '''typedef unsigned char Bytef; typedef unsigned uInt;
struct inflate_state { int mode; unsigned whave, wnext; unsigned char *window; };
typedef struct { struct inflate_state *state; } z_stream; typedef z_stream *z_streamp;
int inflateGetDictionary(z_streamp strm, Bytef *dictionary, uInt *dictLength);
'''
U32 = T32 + '''#define ZEXPORT
#define FAR
#define Z_NULL 0
#define Z_OK 0
#define Z_STREAM_ERROR (-2)
#define zmemcpy memcpy
static int inflateStateCheck(z_streamp strm) {
    return strm == Z_NULL || strm->state == Z_NULL || strm->state->mode < 16180 || strm->state->mode > 16211;
}
''' + cut((Z / "inflate.c").read_text(), "int ZEXPORT inflateGetDictionary(")
T39 = HEAD + '''typedef unsigned char Byte, Bytef, uch; typedef unsigned short ush; typedef unsigned long ulg;
typedef struct { Bytef *pending_buf; ulg pending; ush bi_buf; int bi_valid; } deflate_state;
void bi_flush(deflate_state *s);
'''
trees = (Z / "trees.c").read_text()
PUT = "#define put_byte(s, c) {s->pending_buf[s->pending++] = (Bytef)(c);}\n"
assert PUT.strip() in (Z / "deflate.h").read_text()
SHORT = "#define put_short(s, w) { \\\n    put_byte(s, (uch)((w) & 0xff)); \\\n    put_byte(s, (uch)((ush)(w) >> 8)); \\\n}\n"
assert SHORT in trees
U39 = T39 + PUT + SHORT + cut(trees, "local void bi_flush(").replace("local ", "", 1)

ALLOC = "    unsigned char *{0} = malloc({1});\n    if (!{0}) return 2;\n"


def m32(have=8, nxt=3, size=8, room=8, dic="d", end="    free(d);\n    free(w);\n"):
    want = [(7 * i + 3) % 251 for i in range(size)]
    want = want[nxt:have] + want[:nxt]
    ok = have == len(want) and have <= room
    t = ALLOC.format("w", size) + ALLOC.format("d", room) + f"    for (int i = 0; i < {size}; i++) w[i] = (unsigned char)((7 * i + 3) % 251);\n"
    t += f"    struct inflate_state st = {{16191, {have}, {nxt}, w}};\n    z_stream z = {{&st}};\n    uInt n = 99;\n    int r = inflateGetDictionary(&z, {dic}, &n) != 0 || n != {have};\n"
    if ok and dic == "d":
        t += f"    static const unsigned char want[{have}] = {{{', '.join(map(str, want))}}};\n    r |= memcmp(d, want, {have}) != 0;\n"
    return t + end + "    return r;\n"


def m39(valid=16, buf=0xBEEF, at=0, size=4, want=(0xEF, 0xBE), left=(0, 0), n=2):
    t = ALLOC.format("o", size) + f"    memset(o, 0, {size});\n    deflate_state s = {{o, {at}, {buf}, {valid}}};\n    bi_flush(&s);\n"
    t += f"    int r = s.pending != {at + n} || s.bi_valid != {left[0]} || s.bi_buf != {left[1]};\n"
    t += "".join(f"    r |= o[{at + i}] != {w};\n" for i, w in enumerate(want) if at + i < size)
    return t + "    free(o);\n    return r;\n"


def bad(unit, *pairs):
    for a, b in pairs:
        assert unit.count(a) == 1, a
        unit = unit.replace(a, b)
    return unit


FIRST = "zmemcpy(dictionary, state->window + state->wnext,\n                state->whave - state->wnext);"
SECOND = "zmemcpy(dictionary + state->whave - state->wnext,\n                state->window, state->wnext);"
cases = {
    "z32": (T32, {
        "ok": (U32, m32()),
        "short_dictionary": (U32, m32(room=7)),  # 元のCは確かめない。呼ぶ側の誤り
        "wrap_underflow": (U32, m32(have=5, nxt=6)),  # 元のCは確かめない。壊れた状態
        "have_past_window": (U32, m32(have=9, room=12)),  # 同上
        "whole_from_next": (bad(U32, (FIRST, FIRST.replace("state->whave - state->wnext", "state->whave"))), m32()),
        "second_at_have": (bad(U32, (SECOND, SECOND.replace("state->whave - state->wnext", "state->whave"))), m32()),
        "none_missing": (bad(U32, (" && dictionary != Z_NULL", "")), m32(dic="NULL")),
        "copy_off_by_one": (bad(U32, (FIRST, "for (unsigned i = 0; i <= state->whave - state->wnext; i++)\n            dictionary[i] = state->window[state->wnext + i];")), m32(nxt=0)),
        "swapped_parts": (bad(U32, (FIRST, FIRST.replace("(dictionary,", "(dictionary + state->wnext,")), (SECOND, SECOND.replace("dictionary + state->whave - state->wnext", "dictionary"))), m32()),
        "own_leak": (U32, m32(end="    free(d);\n")),
        "own_double_release": (U32, m32(end="    free(d);\n    free(w);\n    free(w);\n")),
        "own_use_after_release": (U32, m32(end="    free(w);\n    r |= inflateGetDictionary(&z, d, &n) != 0;\n    free(d);\n")),
    }),
    "z39": (T39, {
        "ok": (U39, m39()),
        "room_unchecked": (U39, m39(at=4)),  # 元のCは確かめない
        "room_off_by_one": (bad(U39, ("{s->pending_buf[s->pending++] = (Bytef)(c);}", "{if (s->pending > 4) abort(); s->pending_buf[s->pending++] = (Bytef)(c);}")), m39(at=4)),
        "short_checked_once": (bad(U39, ("        put_short(s, s->bi_buf);", "        if (s->pending >= 4) abort();\n        put_short(s, s->bi_buf);")), m39(at=3)),
        "pending_not_advanced": (bad(U39, ("s->pending++", "s->pending")), m39()),
        "flush_too_early": (bad(U39, ("s->bi_valid >= 8", "s->bi_valid >= 1")), m39(valid=7, buf=0x55, want=(0, 0), left=(7, 0x55), n=0)),
        "high_byte_first": (bad(U39, ("(uch)((w) & 0xff)", "(uch)((ush)(w) >> 8 )"), ("(uch)((ush)(w) >> 8));", "(uch)((w) & 0xff));")), m39()),
    }),
}
for z, (decl, table) in cases.items():
    for k, (unit, body) in table.items():
        main = "int main(void)\n{\n" + body + "}\n"
        (O / f"{z}.{k}.one.c").write_text(unit + main)
        (O / f"{z}.{k}.lib.c").write_text(unit)
        (O / f"{z}.{k}.use.c").write_text(decl + main)
