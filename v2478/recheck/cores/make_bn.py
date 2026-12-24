"""被害の核（BとNと量）。python3 -I make_bn.py OUT  → OUT/<CVE>/{ok,bad,alt}.{c,nl}
各組は (直した後, 直す前, 別の書き方)。C と Pank で、長さは実行時に決まる仮引数、バッファは固定の大きさに縮めてある。"""
import pathlib, sys

O = pathlib.Path(sys.argv[1])
arr = lambda n: f"Array<u8,{n}>{{" + ", ".join(["u8(0)"] * n) + "}"
H = "#include <stdbool.h>\n#include <stddef.h>\n#include <stdint.h>\n#include <stdlib.h>\n#include <string.h>\n"


def out(cve, lang, main, **kinds):
    for k, core in kinds.items():
        p = O / cve / f"{k}.{lang}"
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text((H if lang == "c" else "") + core.strip("\n") + "\n// ---- main\n" + main.strip("\n") + "\n" if lang == "c"
                     else core.strip("\n") + "\n\n" + main.strip("\n") + "\n")


# 2005-0490：届いた長さを見ずに、固定の置き場所へ復号する
C = """
bool take(uint8_t dst[8], const uint8_t src[16], size_t n)
{
    if (n > %s)
        return false;
    for (size_t i = 0; i < n; i++)
        dst[i] = src[i] ^ 1;
    return true;
}
"""
CALT = """
bool take(uint8_t dst[8], const uint8_t src[16], size_t n)
{
    for (size_t i = 0; i < n; i++) {
        if (i >= 8)
            return false;
        dst[i] = src[i];
    }
    return true;
}
"""
out("CVE-2005-0490", "c", """
int main(int argc, char **argv)
{
    uint8_t d[8] = {0}, s[16] = {0};
    (void)argv;
    return take(d, s, (size_t)argc * 8) ? 0 : 1;
}
""", ok=C.replace("%s", "8").replace(" ^ 1", ""), bad=C.replace("%s", "16").replace(" ^ 1", ""), alt=CALT)
P = """
fn take_in(dst: ref<write,Array<u8,8>>, src: ref<read,Array<u8,16>>, n: usize) -> bool {
    if (n > usize(LIM)) { return false; } else { unit };
    let d = array_span(dst);
    let s = array_span(src);
    loop (i = usize(0)) {
        if (i < n) {
            store(element(d, i), read(element(s, i)));
            continue(i + usize(1));
        } else { return true; }
    }
}
"""
PALT = """
fn take_in(dst: ref<write,Array<u8,8>>, src: ref<read,Array<u8,16>>, n: usize) -> bool {
    let d = array_span(dst);
    let s = array_span(src);
    loop (i = usize(0)) {
        if (i < n) {
            if (i >= usize(8)) { return false; } else { unit };
            store(element(d, i), read(element(s, i)));
            continue(i + usize(1));
        } else { return true; }
    }
}
"""
PM = f"""
fn main() -> unit {{
    let d = {arr(8)};
    let s = {arr(16)};
    let r = loan_write(d) {{ |w| loan_read(s) {{ |q| take_in(w, q, usize(N)) }} }};
    assert(r);
    unit
}}
"""
out("CVE-2005-0490", "nl", PM.replace("N)", "8)"), ok=P.replace("LIM", "8"), bad=P.replace("LIM", "16"), alt=PALT)

# 2006-1061：2バイトの見出しの後へ、長さを見ずにpathを写す
C = """
bool packet(uint8_t pkt[16], const uint8_t path[16], size_t n)
{
    if (n > LIM)
        return false;
    pkt[0] = 0;
    pkt[1] = 1;
    for (size_t i = 0; i < n; i++)
        pkt[2 + i] = path[i];
    pkt[2 + n] = 0;
    return true;
}
"""
CALT = C.replace("    if (n > LIM)\n", "    size_t room = 16 - 3;\n    if (n > room)\n")
out("CVE-2006-1061", "c", """
int main(int argc, char **argv)
{
    uint8_t p[16] = {0}, s[16] = {0};
    (void)argv;
    return packet(p, s, (size_t)argc * 13) ? 0 : 1;
}
""", ok=C.replace("LIM", "13"), bad=C.replace("LIM", "16"), alt=CALT)
P = """
fn packet(pkt: ref<write,Array<u8,16>>, path: ref<read,Array<u8,16>>, n: usize) -> bool {
    if (n > usize(LIM)) { return false; } else { unit };
    let d = array_span(pkt);
    let s = array_span(path);
    store(element(d, usize(0)), u8(0));
    store(element(d, usize(1)), u8(1));
    loop (i = usize(0)) {
        if (i < n) {
            store(element(d, usize(2) + i), read(element(s, i)));
            continue(i + usize(1));
        } else {
            store(element(d, usize(2) + n), u8(0));
            return true;
        }
    }
}
"""
PALT = P  # Cと同じ「2 + i」の添字。ok では添字を別に数えて、毎回確かめる
P = P.replace("loop (i = usize(0)) {", "loop (i = usize(0), at = usize(2)) {").replace("            store(element(d, usize(2) + i), read(element(s, i)));\n            continue(i + usize(1));",
              "            CHECKstore(element(d, at), read(element(s, i)));\n            continue(i + usize(1), at + usize(1));")
CHECK = "if (at >= usize(16)) { return false; } else { unit };\n            "
PM = f"""
fn main() -> unit {{
    let d = {arr(16)};
    let s = {arr(16)};
    let r = loan_write(d) {{ |w| loan_read(s) {{ |q| packet(w, q, usize(13)) }} }};
    assert(r);
    unit
}}
"""
out("CVE-2006-1061", "nl", PM, ok=P.replace("LIM", "13").replace("CHECK", CHECK), bad=P.replace("LIM", "16").replace("CHECK", ""), alt=PALT.replace("LIM", "13"))

# 2016-8620：5桁分の場所へ、値の上限を見ずに桁を書く
C = """
size_t digits(uint8_t out[5], uint32_t value)
{
    size_t i = 0;
    uint32_t v = value;
    while (v > 0) {
        BOUNDout[i] = (uint8_t)(48 + v % 10);
        v = v / 10;
        i++;
    }
    return i;
}
"""
CM = """
int main(int argc, char **argv)
{
    uint8_t d[5] = {0};
    (void)argv;
    return digits(d, (uint32_t)argc * 99999) == 5 ? 0 : 1;
}
"""
out("CVE-2016-8620", "c", CM, ok=C.replace("BOUND", "if (i >= 5)\n            return 0;\n        "), bad=C.replace("BOUND", ""),
    alt=C.replace("BOUND", "").replace("    size_t i = 0;\n", "    size_t i = 0;\n    if (value > 99999)\n        return 0;\n"))
P = """
fn digits(out: ref<write,Array<u8,5>>, value: u32) -> usize {
    let d = array_span(out);
    loop (i = usize(0), v = value) {
        if (v > u32(0)) {
            BOUNDlet r = v % u32(10);
            let c = u8(r);
            store(element(d, i), u8(48) + c);
            continue(i + usize(1), v / u32(10));
        } else { return i; }
    }
}
"""
PM = f"""
fn main() -> unit {{
    let d = {arr(5)};
    let n = loan_write(d) {{ |w| digits(w, u32(99999)) }};
    assert(n == usize(5));
    unit
}}
"""
out("CVE-2016-8620", "nl", PM, ok=P.replace("BOUND", "if (i >= usize(5)) { return usize(0); } else { unit };\n            "), bad=P.replace("BOUND", ""),
    alt=P.replace("BOUND", "").replace("    let d = array", "    if (value > u32(99999)) { return usize(0); } else { unit };\n    let d = array"))

# 2017-7407：`%` の次を、終わりを見ずに読んで進む
C = """
size_t marks(const char *s)
{
    size_t found = 0;
    while (*s) {
        if (*s == '%') {
            COND
        } else {
            s++;
        }
    }
    return found;
}
"""
CM = """
int main(void)
{
    char *t = malloc(4);
    if (!t)
        return 0;
    memcpy(t, "a%b", 4);
    size_t n = marks(t);
    free(t);
    return n == 1 ? 0 : 1;
}
"""
body = "if (s[1] == 'b')\n                found++;\n            s += 2;"
out("CVE-2017-7407", "c", CM, ok=C.replace("COND", "if (!s[1])\n                break;\n            " + body), bad=C.replace("COND", body),
    alt=C.replace("COND", "s++;\n            if (*s) {\n                if (*s == 'b')\n                    found++;\n                s++;\n            }"))
P = """
fn marks(text: ref<read,Array<u8,8>>, n: usize) -> usize {
    if (n > usize(8)) { return usize(0); } else { unit };
    let s = array_span(text);
    loop (i = usize(0), found = usize(0)) {
        if (i < n) {
            if (read(element(s, i)) == u8(37)) {
                COND
            } else { continue(i + usize(1), found); }
        } else { return found; }
    }
}
"""
body = ("let hit = read(element(s, i + usize(1))) == u8(98);\n                "
        "if (hit) { if (found < usize(8)) { continue(i + usize(2), found + usize(1)); } else { return found; } } else { continue(i + usize(2), found); }")
step = body.replace("i + usize(1)", "next").replace("i + usize(2)", "next + usize(1)")
PM = """
fn main() -> unit {
    let t = Array<u8,8>{u8(97), u8(37), u8(98), u8(0), u8(0), u8(0), u8(0), u8(0)};
    let n = loan_read(t) { |r| marks(r, usize(3)) };
    assert(n == usize(1));
    unit
}
"""
guard = "let next = i + usize(1);\n                if (next >= n) { return found; } else { unit };\n                "
out("CVE-2017-7407", "nl", PM, ok=P.replace("COND", guard + step), bad=P.replace("COND", "let next = i + usize(1);\n                " + step),
    alt=P.replace("COND", "let next = i + usize(1);\n                if (next < n) { " + step + " } else { return found; }"))

# 2017-9502：ずらした分を引いた長さで場所を確かめ、引かない長さで写す
C = """
bool strip(uint8_t dst[8], const uint8_t src[16], size_t n, size_t off)
{
    if (n > 16 || off > n)
        return false;
    size_t left = n - off;
    if (left > 8)
        return false;
    for (size_t i = 0; i < COUNT; i++)
        dst[i] = src[FROM];
    return true;
}
"""
CM = """
int main(int argc, char **argv)
{
    uint8_t d[8] = {0}, s[16] = {0};
    (void)argv;
    return strip(d, s, (size_t)argc * 10, 3) ? 0 : 1;
}
"""
out("CVE-2017-9502", "c", CM, ok=C.replace("COUNT", "left").replace("FROM", "off + i"), bad=C.replace("COUNT", "n").replace("FROM", "i"),
    alt=C.replace("    size_t left = n - off;\n    if (left > 8)", "    if (n > off + 8)").replace("COUNT", "n - off").replace("FROM", "off + i"))
P = """
fn strip(dst: ref<write,Array<u8,8>>, src: ref<read,Array<u8,16>>, n: usize, off: usize) -> bool {
    if (n > usize(16)) { return false; } else { unit };
    if (off > n) { return false; } else { unit };
    let left = n - off;
    if (left > usize(8)) { return false; } else { unit };
    let d = array_span(dst);
    let s = array_span(src);
    loop (i = usize(0)) {
        if (i < COUNT) {
            store(element(d, i), read(element(s, FROM)));
            continue(i + usize(1));
        } else { return true; }
    }
}
"""
PM = f"""
fn main() -> unit {{
    let d = {arr(8)};
    let s = {arr(16)};
    let r = loan_write(d) {{ |w| loan_read(s) {{ |q| strip(w, q, usize(10), usize(3)) }} }};
    assert(r);
    unit
}}
"""
out("CVE-2017-9502", "nl", PM, ok=P.replace("COUNT", "left").replace("loop (i = usize(0))", "loop (i = usize(0), from = off)").replace("            store(", "            if (from >= n) { return false; } else { unit };\n            store(")
    .replace("FROM", "from").replace("continue(i + usize(1))", "continue(i + usize(1), from + usize(1))"), bad=P.replace("COUNT", "n").replace("FROM", "i"),
    alt=P.replace("COUNT", "left").replace("FROM", "off + i"))

# 2025-9086：空かもしれない文字列の、2文字目から探す
C = """
bool has_slash(const char *path)
{
    GUARDreturn strchr(path + 1, '/') != NULL;
}
"""
CM = """
int main(void)
{
    char *t = calloc(1, 1);
    if (!t)
        return 0;
    bool r = has_slash(t);
    free(t);
    return r ? 1 : 0;
}
"""
out("CVE-2025-9086", "c", CM, ok=C.replace("GUARD", "if (!*path)\n        return false;\n    "), bad=C.replace("GUARD", ""),
    alt=C.replace("GUARDreturn strchr(path + 1, '/') != NULL;", "return *path && strchr(path + 1, '/') != NULL;"))
P = """
fn has_slash(path: ref<read,Array<u8,8>>, n: usize) -> bool {
    if (n > usize(8)) { return false; } else { unit };
    GUARDlet s = array_span(path);
    if (read(element(s, usize(1))) == u8(47)) { return true; } else { unit };
    loop (i = usize(2)) {
        if (i < n) {
            if (read(element(s, i)) == u8(47)) { return true; } else { continue(i + usize(1)); }
        } else { return false; }
    }
}
"""
PM = """
fn main() -> unit {
    let t = Array<u8,8>{u8(47), u8(97), u8(47), u8(0), u8(0), u8(0), u8(0), u8(0)};
    let r = loan_read(t) { |p| has_slash(p, usize(3)) };
    assert(r);
    let q = loan_read(t) { |p| has_slash(p, usize(0)) };
    if (q) { assert(false) } else { unit };
    unit
}
"""
# 実行時の長さの subspan は通らない（caps/subspan_runtime）。長さ n は別の値で持つ
out("CVE-2025-9086", "nl", PM, ok=P.replace("GUARD", "if (n <= usize(1)) { return false; } else { unit };\n    "), bad=P.replace("GUARD", ""),
    alt="""
fn has_slash(path: ref<read,Array<u8,8>>, n: usize) -> bool {
    if (n > usize(8)) { return false; } else { unit };
    let s = array_span(path);
    loop (i = usize(1)) {
        if (i < n) {
            if (read(element(s, i)) == u8(47)) { return true; } else { continue(i + usize(1)); }
        } else { return false; }
    }
}
""")

# 2017-1000099：書いた場所ではなく、まだ書いていない場所を渡す
C = """
uint8_t send_first(const uint8_t *p)
{
    return p[0];
}

uint8_t meta(uint8_t kind)
{
    uint8_t *buf = malloc(8);
    uint8_t header[8];
    if (!buf)
        return 0;
    header[0] = kind;
    uint8_t sent = send_first(WHICH);
    free(buf);
    return sent;
}
"""
CM = "int main(void)\n{\n    return meta(7) == 7 ? 0 : 1;\n}\n"
out("CVE-2017-1000099", "c", CM, ok=C.replace("WHICH", "header"), bad=C.replace("WHICH", "buf"), alt=C.replace("WHICH", "&header[0]"))
P = f"""
fn send_first(p: ref<read,Array<u8,8>>) -> u8 {{ read(element(array_span(p), usize(0))) }}

fn meta(kind: u8) -> u8 {{
    let buf = {arr(8)};
    let header = {arr(8)};
    loan_write(header) {{ |h| store(element(array_span(h), usize(0)), kind) }};
    loan_read(WHICH) {{ |p| send_first(p) }}
}}
"""
PM = "fn main() -> unit { let x = meta(u8(7)); assert(x == u8(7)); unit }\n"
out("CVE-2017-1000099", "nl", PM, ok=P.replace("WHICH", "header"), bad=P.replace("WHICH", "buf"),
    alt=P.replace("loan_read(WHICH) { |p| send_first(p) }", "let sent = loan_read(header) { |p| send_first(p) };\n    sent"))

# 2016-8617：確保する大きさの掛け算があふれる（確保そのものは、Pankでは書けない）
C = """
size_t room(size_t n)
{
    GUARDreturn n * 4 / 3 + 4;
}
"""
CM = "int main(int argc, char **argv)\n{\n    (void)argv;\n    return room((size_t)argc * 6) == 12 ? 0 : 1;\n}\n"
out("CVE-2016-8617", "c", CM, ok=C.replace("GUARD", "if (n > 1000000000)\n        return 0;\n    "), bad=C.replace("GUARD", ""),
    alt=C.replace("GUARD", "if (n > SIZE_MAX / 4)\n        return 0;\n    ").replace("n * 4 / 3 + 4", "n * 4 / 3 + 4"))
P = """
fn room(n: usize) -> usize {
    GUARDlet a = n * usize(4);
    let b = a / usize(3);
    b + usize(4)
}
"""
PM = "fn main() -> unit { let x = room(usize(6)); assert(x == usize(12)); unit }\n"
out("CVE-2016-8617", "nl", PM, ok=P.replace("GUARD", "if (n > usize(1000000000)) { return usize(0); } else { unit };\n    "), bad=P.replace("GUARD", ""),
    alt=P.replace("GUARD", "let top = usize(18446744073709551615) / usize(4);\n    if (n > top) { return usize(0); } else { unit };\n    "))

# 2018-1000120：短いかもしれない長さから引き、その番地へ0を書く
C = """
bool cut(uint8_t path[16], size_t dir, size_t file)
{
    if (dir > 16GUARD)
        return false;
    size_t at = dir - file;
    INNERpath[at] = 0;
    return true;
}
"""
CM = """
int main(int argc, char **argv)
{
    uint8_t p[16] = {0};
    (void)argv;
    return cut(p, (size_t)argc * 9, 4) ? 0 : 1;
}
"""
out("CVE-2018-1000120", "c", CM, ok=C.replace("GUARD", " || file > dir").replace("INNER", "if (at >= 16)\n        return false;\n    "), bad=C.replace("GUARD", "").replace("INNER", ""),
    alt=C.replace("GUARD", " || file == 0 || file > dir").replace("INNER", ""))
P = """
fn cut(path: ref<write,Array<u8,16>>, dir: usize, file: usize) -> bool {
    if (dir > usize(16)) { return false; } else { unit };
    GUARDlet at = dir - file;
    INNERstore(element(array_span(path), at), u8(0));
    true
}
"""
PM = f"""
fn main() -> unit {{
    let p = {arr(16)};
    let r = loan_write(p) {{ |w| cut(w, usize(9), usize(4)) }};
    assert(r);
    unit
}}
"""
g = "if (file > dir) { return false; } else { unit };\n    "
out("CVE-2018-1000120", "nl", PM, ok=P.replace("GUARD", g).replace("INNER", "if (at >= usize(16)) { return false; } else { unit };\n    "), bad=P.replace("GUARD", "").replace("INNER", ""),
    alt=P.replace("GUARD", "if (file == usize(0)) { return false; } else { unit };\n    " + g).replace("INNER", ""))

# 2023-38039：受け取る合計に上限が無い（桁あふれだけは見ている）
C = """
bool add(size_t *total, size_t n)
{
    if (n > LIM - *total)
        return false;
    *total += n;
    return true;
}
"""
C = "\nstruct store {\n    size_t total;\n};\n" + C.replace("size_t *total", "struct store *s").replace("*total", "s->total")
CM = "int main(void)\n{\n    struct store s = {0};\n    return add(&s, 100) && s.total == 100 ? 0 : 1;\n}\n"
C = C.replace("    if (n > LIM - s->total)", "    if (s->total > LIM || n > LIM - s->total)")
out("CVE-2023-38039", "c", CM, ok=C.replace("LIM", "300000"), bad=C.replace("LIM", "SIZE_MAX"), alt=C.replace("s->total > LIM || n > LIM - s->total", "n > 300000 || s->total > 300000 - n"))
P = """
struct Store { total: usize }

fn add(s: ref<write,Store>, n: usize) -> bool {
    let old = read(s@total);
    if (old > usize(LIM)) { return false; } else { unit };
    if (n > usize(LIM)) { return false; } else { unit };
    let sum = old + n;
    if (sum > usize(LIM)) { return false; } else { unit };
    store(s@total, sum);
    true
}
"""
PM = "fn main() -> unit { let s = Store { total: usize(0) }; let r = loan_write(s) { |w| add(w, usize(100)) }; assert(r); let t = s@total; assert(t == usize(100)); unit }\n"
ALT = """
struct Store { total: usize }

fn add(s: ref<write,Store>, n: usize) -> bool {
    let old = read(s@total);
    if (old > usize(300000)) { return false; } else { unit };
    let left = usize(300000) - old;
    if (n > left) { return false; } else { unit };
    store(s@total, old + n);
    true
}
"""
out("CVE-2023-38039", "nl", PM, ok=P.replace("LIM", "300000"), bad=P.replace("LIM", "9223372036854775807"), alt=ALT)
