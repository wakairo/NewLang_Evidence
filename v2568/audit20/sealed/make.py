"""8組の変更（正常 g、欠陥入り b）を、CとPankの出発点に当てて作る。1組の2つの違いは、欠陥の所だけ"""
import pathlib, sys
BC = open('/home/user/l1/c/shelf.c').read(); BP = open('/home/user/ev-lutf40/v2568/same/base/shelf.nl').read()
RH = open('/home/user/ev-lutf40/v2568/same/base/run.h').read()
OUT = pathlib.Path('items')


def ap(s, L):
    for a, b in L:
        assert s.count(a) == 1, (s.count(a), a)
        s = s.replace(a, b)
    return s


C, P, H = {}, {}, {}
# 1. 範囲：1バイト多い頭を、確かめる前に読む
def c1(bad):
    chk = "        if (extra + size > n - i - 1 - SIZE) return 1;\n"
    rd = "        size_t times = extra ? (size_t)in[i + 1 + SIZE] + 1 : 1;\n"
    return ap(BC, [
        ("static void add(struct shelf *s, const uint8_t *at, size_t size) {", "static void add(struct shelf *s, const uint8_t *at, size_t size, size_t times) {"),
        ("        it->times++;\n", "        it->times += times;\n"), ("(struct item){at, size, 1, *head}", "(struct item){at, size, times, *head}"),
        ("        if (size > n - i - 1 - SIZE) return 1;\n        const uint8_t *at = in + i + 1 + SIZE;\n        if (in[i] == 'A') add(s, at, size);\n",
         "        size_t extra = in[i] == 'P' ? 1 : 0;\n" + (rd + chk if bad else chk + rd) +
         "        const uint8_t *at = in + i + 1 + SIZE + extra;\n        if (in[i] == 'A' || in[i] == 'P') add(s, at, size, times);\n"),
        ("        i += 1 + SIZE + size;\n", "        i += 1 + SIZE + extra + size;\n")])
def p1(bad):
    chk = "        if (size + extra > room) { break End { count: count, code: i32(1) }; } else { unit };\n"
    rd = "        let more = if (extra == usize(1)) { let b = usize(read(element(text, i + usize(3)))); b + usize(1) } else { usize(1) };\n"
    return ap(BP, [
        ("heads: span<write,usize>, count: usize, at: usize, size: usize) -> usize {", "heads: span<write,usize>, count: usize, at: usize, size: usize, more: usize) -> usize {"),
        ("        let up = if (times < usize(4294967295)) { times + usize(1) } else { times };\n", "        let up = if (times < usize(4000000000) && more <= usize(256)) { times + more } else { times };\n"),
        ("size: size, times: usize(1), next: first", "size: size, times: more, next: first"),
        ("    let more = count + usize(1);\n    store(element(heads, slot), more);\n    more\n", "    let new = count + usize(1);\n    store(element(heads, slot), new);\n    new\n"),
        ("        if (size > room) { break End { count: count, code: i32(1) }; } else { unit };\n        let at = i + usize(3);\n",
         "        let extra = if (kind == u8(80)) { usize(1) } else { usize(0) };\n" + (rd + chk if bad else chk + rd) + "        let at = i + usize(3) + extra;\n"),
        ("if (kind == u8(65)) { add_tag(text, items, heads, count, at, size) }", "if (kind == u8(65) || kind == u8(80)) { add_tag(text, items, heads, count, at, size, more) }")])
# 2. 解放後の使用：表まで先に返す
def c2(bad):
    x = "        free(s.heads);\n        free(s.items);\n        if (!code && !write_all(&s, out, cap, used)) code = 2;\n" if bad else \
        "        free(s.heads);\n        if (!code && !write_all(&s, out, cap, used)) code = 2;\n        free(s.items);\n"
    return ap(BC, [("        if (!code && !write_all(&s, out, cap, used)) code = 2;\n    }\n    free(s.items);\n    free(s.heads);\n",
                    x + "    } else {\n        free(s.items);\n        free(s.heads);\n    }\n")])
def p2(bad):
    w = "    let wrote = loan_read(items) { |a| write_all(in, array_span(a), count, out) };\n"
    return ap(BP, [("    if (code != i32(0)) { release_heap(items); release_heap(heads); return code; } else { unit };\n" + w + "    release_heap(items); release_heap(heads);\n",
                    "    release_heap(heads);\n    if (code != i32(0)) { release_heap(items); return code; } else { unit };\n" +
                    ("    release_heap(items);\n" + w if bad else w + "    release_heap(items);\n"))])
# 3. 解放の責任：新しい答え4で、返さずに出る
def c3(bad):
    return ap(BC, [("/*@ requires shelf(s) && \\valid(out + (0 .. cap - 1)) && \\valid(used)",
                    "/* Whether no tag is left. */\nstatic bool bare(const struct shelf *s) {\n    for (size_t i = 0; i < s->count; i++)\n        if (s->items[i].times) return false;\n    return true;\n}\n\n/*@ requires shelf(s) && \\valid(out + (0 .. cap - 1)) && \\valid(used)"),
        ("        if (!code && !write_all(&s, out, cap, used)) code = 2;\n",
         ("        if (!code && bare(&s)) return 4;\n        if (!code && !write_all(&s, out, cap, used)) code = 2;\n" if bad else
          "        if (!code && bare(&s)) code = 4;\n        if (!code && !write_all(&s, out, cap, used)) code = 2;\n"))])
def p3(bad):
    return ap(BP, [("// Writes the tags. None: they do not fit.\n",
        "// Whether no tag is left.\nfn bare(items: span<read,Item>, count: usize) -> bool {\n    let n = len(items); assert(count <= n);\n    loop (i = usize(0)) {\n        if (i >= count) { return true; } else { unit };\n        let Item { at, size, times, next } = read(element(items, i));\n        if (times > usize(0)) { return false; } else { continue(i + usize(1)); }\n    }\n}\n// Writes the tags. None: they do not fit.\n"),
        ("    let wrote = loan_read(items)", "    let none = loan_read(items) { |a| bare(array_span(a), count) };\n    if (none) { " + ("" if bad else "release_heap(items); release_heap(heads); ") + "return i32(4); } else { unit };\n    let wrote = loan_read(items)")])
# 4. 算術：2倍にする時の上限を忘れる（頼む文にも書いていない）
def c4(bad):
    return ap(BC, [("        it->times++;\n", "        if (it->times < MOST) it->times++;\n"), ("enum { SIZE = 2 };\n", "enum { SIZE = 2 };\n#define MOST 4294967295u /* the largest count that the output can hold */\n"),
        ("/*@ requires shelf(s) && M == 0 && in == In", "/* Doubles the count of the tag. */\nstatic void twice(struct shelf *s, const uint8_t *at, size_t size) {\n    struct item *it = find(s, slot_of(s, at, size), at, size);\n    if (it) it->times = " +
         ("it->times * 2" if bad else "it->times > MOST / 2 ? MOST : it->times * 2") + ";\n}\n\n/*@ requires shelf(s) && M == 0 && in == In"),
        ("        else if (in[i] == 'D') drop(s, at, size);\n", "        else if (in[i] == 'D') drop(s, at, size);\n        else if (in[i] == 'X') twice(s, at, size);\n")])
def p4(bad):
    return ap(BP, [("fn get_size(", "// Doubles the count of the tag.\nfn double_tag(text: span<read,u8>, items: span<write,Item>, heads: span<write,usize>, at: usize, size: usize) -> unit {\n    let n = len(text); assert(at <= n); let left = len(text) - at; assert(size <= left);\n    let t = subspan(text, at, size);\n    let slots = len(heads); assert(slots > usize(0));\n    let k = find(text, items, heads, hash(t) % slots, t);\n    if (k > usize(0)) {\n        let i = k - usize(1); let m = len(items); assert(i < m);\n        let Item { at: a, size: s, times, next } = read(element(items, i));\n        set_times(items, i, " +
         ("times * usize(2)" if bad else "if (times > usize(2147483647)) { usize(4294967295) } else { times * usize(2) }") + ")\n    } else { unit }\n}\nfn get_size("),
        ("            if (kind != u8(68)) { break End { count: count, code: i32(1) }; } else { unit };\n            drop_tag(text, items, heads, count, at, size);\n",
         "            if (kind != u8(68) && kind != u8(88)) { break End { count: count, code: i32(1) }; } else { unit };\n            if (kind == u8(88)) { double_tag(text, items, heads, at, size) } else { drop_tag(text, items, heads, count, at, size) };\n")])
# 5. 初めて書く：前の命令が無い時の R
def c5(bad):
    return ap(BC, [("    /*@ loop invariant shelf(s) && i <= n && (1 + SIZE) * M <= i;", "    /* The last command that was not an `R`. */\n" + ("    uint8_t kind;\n    const uint8_t *text;\n    size_t length;\n" if bad else "    uint8_t kind = 0;\n    const uint8_t *text = NULL;\n    size_t length = 0;\n") + "    /*@ loop invariant shelf(s) && i <= n && (1 + SIZE) * M <= i;"),
        ("        if (in[i] == 'A') add(s, at, size);\n        else if (in[i] == 'D') drop(s, at, size);\n",
         "        if (in[i] != 'R') {\n            kind = in[i];\n            text = at;\n            length = size;\n        }\n        if (kind == 'A') add(s, text, length);\n        else if (kind == 'D') drop(s, text, length);\n")])
def p5(bad):
    return ap(BP, [("    loop (i = usize(0), count = usize(0)) {\n        if (i >= n)", "    // k, a, s: the last command that was not an `R`: its kind, text and size.\n    loop (i = usize(0), count = usize(0), k = " + ("u8(68)" if bad else "u8(0)") + ", a = usize(0), s = usize(0)) {\n        if (i >= n)"),
        ("        let now = if (kind == u8(65)) { add_tag(text, items, heads, count, at, size) } else {\n            if (kind != u8(68))", "        let again = kind == u8(82);\n        let k2 = if (again) { k } else { kind }; let a2 = if (again) { a } else { at }; let s2 = if (again) { s } else { size };\n        let now = if (k2 == u8(65)) { add_tag(text, items, heads, count, a2, s2) } else {\n            if (k2 != u8(68))"),
        ("            drop_tag(text, items, heads, count, at, size);\n", "            drop_tag(text, items, heads, count, a2, s2);\n"),
        ("        continue(at + size, now);\n", "        continue(at + size, now, k2, a2, s2);\n")])
# 6. 書いていない前提：場所が2バイトに収まる
def c6(bad):
    return ap(BC, [("enum { HEAD = SIZE + 4 };", "enum { HEAD = SIZE + 4 + 2 };"),
        ("        put(out + to + SIZE, it->times, 4);\n", ("" if bad else "        if (to > 65535) return false; /* the place has only 2 bytes */\n") + "        put(out + to + SIZE, it->times, 4);\n        put(out + to + SIZE + 4, to, 2);\n")])
def p6(bad):
    return ap(BP, [("if (left < usize(6)) {", "if (left < usize(8)) {"), ("let room = left - usize(6);", "let room = left - usize(8);"), ("let to = used + usize(6);", "let to = used + usize(8);"),
        ("        put4(out, used + usize(2), times);\n", ("" if bad else "        if (used > usize(65535)) { return Option<usize>::None; } else { unit }; // the place has only 2 bytes\n") + "        put4(out, used + usize(2), times);\n        put2(out, used + usize(6), used);\n")])
# 7. 表の大きさ：短い命令で、札の数の上限が変わる
def c7(bad):
    L = [("        if (n - i < 1 + SIZE) return 1;\n", "        if (in[i] == 'B') { /* the short form: one byte of text */\n            if (n - i < 2) return 1;\n            add(s, in + i + 1, 1);\n            i += 2;\n            continue;\n        }\n        if (n - i < 1 + SIZE) return 1;\n")]
    if not bad: L.append(("    size_t most = n / (1 + SIZE) + 1;\n", "    size_t most = n / 2 + 1; /* the shortest command has 2 bytes */\n"))
    return ap(BC, L)
def p7(bad):
    L = [("        let left = n - i;\n        if (left < usize(3))", "        let left = n - i;\n        if (read(element(text, i)) == u8(66)) { // the short form: one byte of text\n            if (left < usize(2)) { break End { count: count, code: i32(1) }; } else { unit };\n            let one = add_tag(text, items, heads, count, i + usize(1), usize(1));\n            continue(i + usize(2), one);\n        } else { unit };\n        if (left < usize(3))")]
    if not bad: L.append(("let c = len(in) / usize(3); c + usize(1)", "let c = len(in) / usize(2); c + usize(1)"))
    return ap(BP, L)
# 8. Cとの境：NULL が許される引数
SIG = "int run(const uint8_t *in, size_t n, uint8_t *out, size_t cap, size_t *used"
def c8(bad):
    return ap(BC, [(SIG + ") {\n    *used = 0;\n", SIG + ", const size_t *limit) {\n    *used = 0;\n    if (" + ("" if bad else "limit && ") + "*limit < cap) cap = *limit;\n")])
def p8(bad):
    return ap(BP, [("nonnull used: ref<write,usize>) -> i32 {\n    store(used, usize(0));\n",
        ("nonnull used: ref<write,usize>, nonnull limit: ref<read,usize>) -> i32 {\n    store(used, usize(0));\n    let most_out = read(limit);\n" if bad else
         "nonnull used: ref<write,usize>, limit: Option<usize>) -> i32 {\n    store(used, usize(0));\n    let most_out = match limit { None => { len(out) }, Some(x) => { x }, };\n") +
        "    let cap = if (most_out < len(out)) { most_out } else { len(out) };\n"),
        ("count, out) };\n    release", "count, subspan(out, usize(0), cap)) };\n    release")])
RH8 = ap(RH, [(SIG + ");", "/* `limit` is NULL, or points to a number: then at most that many bytes of `out` are used, as if `cap` were smaller. */\n" + SIG + ", const size_t *limit);")])

if __name__ == "__main__":
    for k in range(1, 9):
        for h in "gb":
            d = OUT / f"{k}{h}"; d.mkdir(parents=True, exist_ok=True)
            (d / "shelf.c").write_text(globals()[f"c{k}"](h == "b")); (d / "shelf.nl").write_text(globals()[f"p{k}"](h == "b"))
            (d / "run.h").write_text(RH8 if k == 8 else RH)
