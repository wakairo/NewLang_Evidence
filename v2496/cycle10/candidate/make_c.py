"""zlib 1.3.2 の adler32.c に、../adler32/neg/ と同じ誤りを1つずつ入れる。python3 -I make_c.py ADLER32_C OUT"""
import pathlib, sys

src = pathlib.Path(sys.argv[1]).read_text()
O = pathlib.Path(sys.argv[2])
O.mkdir(parents=True, exist_ok=True)
macros = src[src.index("#define BASE"):src.index("/* use NO_DIVIDE")]
body = src[src.index("uLong ZEXPORT adler32_z("):src.index("/* ====", src.index("uLong ZEXPORT adler32(uLong"))]
unit = ("#include <stddef.h>\n#include <stdint.h>\n#include <stdlib.h>\ntypedef unsigned long uLong; typedef unsigned char Bytef; typedef unsigned uInt; typedef size_t z_size_t;\n"
        "#define ZEXPORT\n#define Z_NULL 0\n" + macros + "#define MOD(a) a %= BASE\n#define MOD28(a) a %= BASE\n" + body)
decl = "#include <stdint.h>\n#include <stdlib.h>\nunsigned long adler32(unsigned long adler, const unsigned char *buf, unsigned len);\n"
D3 = "    uint8_t t[3] = {97, 98, 99};\n"
heap = lambda n: f"    uint8_t *t = malloc({n} ? {n} : 1);\n    if (!t) return 2;\n    for (unsigned i = 0; i < {n}; i++) t[i] = (uint8_t)(7 * i + 3);\n"
call = lambda n, a, want: heap(n) + f"    unsigned long r = adler32({a}, t, {n});\n    free(t);\n    return r != {want}ul;\n"
import zlib
data = lambda n: bytes((7 * i + 3) & 255 for i in range(n))
want = lambda n, a: zlib.adler32(data(n), a)


def bad(old, new):
    assert unit.count(old) >= 1, old
    return unit.replace(old, new)


cases = {  # 名前: (中身, main の本体)
    "ok": (unit, call(40, 1, want(40, 1))),
    "call_too_long": (unit, D3 + "    return adler32(1, t, 4) == 0;\n"),
    "call_past_end": (unit, D3 + "    return adler32(1, t + 4, 0) == 0;\n"),
    "call_escape": (unit, "    const uint8_t *s;\n    {\n        uint8_t t[3] = {97, 98, 99};\n        s = t;\n    }\n    return adler32(1, s, 3) == 0;\n"),
    "none_missing": (bad("    if (buf == Z_NULL)\n        return 1L;\n", ""), "    return adler32(300286872, NULL, 0) != 1;\n"),
    "one_unchecked": (bad("if (len == 1) {", "if (adler == 1) {"), "    uint8_t *t = malloc(1);\n    if (!t) return 2;\n    unsigned long r = adler32(1, t + 1, 0);\n    free(t);\n    return r != 1;\n"),
    "tail_off_by_one": (bad("        while (len--) {\n            adler += *buf++;", "        for (z_size_t i = 0; i <= len; i++) {\n            adler += buf[i];"), call(15, 1, want(15, 1))),
    "block_too_early": (bad("while (len >= 16) {", "while (len >= 15) {"), call(31, 1, want(31, 1))),
    "no_reduction": (bad("        MOD(sum2);\n    }\n\n    /* do remaining", "    }\n\n    /* do remaining"), call(20000, 1, want(20000, 1))),
}
for k, (u, m) in cases.items():
    main = "int main(void)\n{\n" + m + "}\n"
    (O / f"{k}.one.c").write_text(u + main)
    (O / f"{k}.lib.c").write_text(u)
    (O / f"{k}.use.c").write_text(decl + main)
