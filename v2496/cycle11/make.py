"""契約のソースを作る。python3 -I make.py
target/  HeapArray を struct の field に置いた、判定に使う形（候補が出るまで通らない）
today/   同じ本体で、field のバッファだけを別の引数（span）に出した形。今のmainで本体の書き方を確かめるため。原形とは数えない"""
import pathlib

HERE = pathlib.Path(__file__).resolve().parent
COPY = '''fn copy_into(from: span<read,u8>, to: span<write,u8>) -> unit {
    loop (i = usize(0)) {
        if (i < len(from)) {
            if (i < len(to)) {
                store(element(to, i), read(element(from, i)));
                continue(i + usize(1));
            } else { return unit; }
        } else { return unit; }
    }
}

'''
# ---- z32 inflateGetDictionary
Z32_TYPE = "struct Inflate { mode: u32, whave: u32, wnext: u32, window: HeapArray<u8> }\n\n"
Z32_STATE = '''fn state_ok(st: ref<read,Inflate>) -> bool {
    let mode = read(st@mode);
    if (mode < u32(16180)) { false } else { mode <= u32(16211) }
}

'''
Z32_MAIN = '''fn get_dictionary(st: ref<read,Inflate>, dictionary: Option<span<write,u8>>, length: Option<span<write,u32>>) -> i32 {
    if (state_ok(st)) { unit } else { return i32(-2); };
    let window = array_span(st@window);
    let have = usize(read(st@whave));
    let next = usize(read(st@wnext));
    if (have > len(window)) { return i32(-2); } else { unit };
    if (next > have) { return i32(-2); } else { unit };
    match dictionary {
        None => { unit },
        Some(d) => {
            if (have > len(d)) { return i32(-5); } else { unit };
            let tail = have - next;
            copy_into(subspan(window, next, tail), subspan(d, usize(0), tail));
            copy_into(subspan(window, usize(0), next), subspan(d, tail, next));
        },
    };
    match length {
        None => { unit },
        Some(n) => { if (len(n) > usize(0)) { store(element(n, usize(0)), read(st@whave)) } else { unit } },
    };
    i32(0)
}

'''
# ---- z39 bi_flush
Z39_TYPE = "struct Deflate { bi_valid: i32, bi_buf: u16, pending: usize, pending_buf: HeapArray<u8> }\n\n"
Z39_PUT = '''fn put_byte(s: ref<write,Deflate>, c: u8) -> unit {
    let out = array_span(s@pending_buf);
    let at = read(s@pending);
    let size = len(out);
    assert(at < size);
    store(element(out, at), c);
    store(s@pending, at + usize(1))
}

fn put_short(s: ref<write,Deflate>, w: u16) -> unit {
    put_byte(s, u8(w % u16(256)));
    put_byte(s, u8(w / u16(256)))
}

'''
Z39_MAIN = '''fn bi_flush(s: ref<write,Deflate>) -> unit {
    let valid = read(s@bi_valid);
    let buf = read(s@bi_buf);
    if (valid == i32(16)) {
        put_short(s, buf);
        store(s@bi_buf, u16(0));
        store(s@bi_valid, i32(0))
    } else {
        if (valid >= i32(8)) {
            put_byte(s, u8(buf % u16(256)));
            store(s@bi_buf, buf / u16(256));
            store(s@bi_valid, valid - i32(8))
        } else { unit }
    }
}

'''


def once(t, *pairs):
    for a, b in pairs:
        assert a in t, a
        t = t.replace(a, b)
    return t


# ---- 試験。(mode, whave, wnext, 窓の長さ, dictionary の長さ か None, length を渡すか)
def expect32(mode, have, nxt, size, room):
    if not 16180 <= mode <= 16211 or have > size or nxt > have:
        return -2, None
    if room is None:
        return 0, None
    if have > room:
        return -5, None
    w = [(7 * i + 3) % 251 for i in range(size)]
    return 0, w[nxt:have] + w[:nxt]


CASES32 = [(16191, 8, 3, 8, 8, 1), (16191, 8, 0, 8, 8, 1), (16191, 5, 5, 8, 8, 1), (16191, 8, 3, 8, 12, 0), (16191, 0, 0, 0, 0, 1), (16191, 0, 0, 0, 4, 1),
           (16191, 8, 7, 8, None, 1), (16191, 8, 7, 8, None, 0), (16191, 8, 3, 8, 7, 1), (16100, 8, 3, 8, 8, 1), (16300, 8, 3, 8, 8, 1), (16191, 9, 3, 8, 12, 1), (16191, 5, 6, 8, 8, 1)]
FILL = '''fn fill(to: span<write,u8>) -> unit {
    loop (i = usize(0), x = u32(3)) {
        if (i < len(to)) {
            let y = x % u32(251);
            store(element(to, i), u8(y));
            continue(i + usize(1), y + u32(7));
        } else { return unit; }
    }
}

'''
OPT8, OPT32 = "Option<span<write,u8>>", "Option<span<write,u32>>"
zeros = lambda name, m: f"    let {name} = Array<u8,{max(m, 2)}>{{" + ", ".join(["u8(0)"] * max(m, 2)) + "};"


def test32(k, c, today):
    mode, have, nxt, size, room, tell = c
    code, out = expect32(mode, have, nxt, size, room)
    n = 8 if room is None else room
    d = f"{OPT8}::None" if room is None else f"{OPT8}::Some(subspan(array_span(q), usize(0), usize({n})))"
    length = f"{OPT32}::Some(array_span(z))" if tell else f"{OPT32}::None"
    fields = f"mode: u32({mode}), whave: u32({have}), wnext: u32({nxt})"
    t = [f"fn t{k}() -> unit {{", zeros("d", n), "    let l = Array<u32,1>{u32(99)};"]
    if today:
        t += [zeros("w", size), "    loan_write(w) { |p| fill(array_span(p)) };", f"    let st = Inflate {{ {fields} }};"]
        call = f"loan_read(w) {{ |a| loan_write(d) {{ |q| loan_write(l) {{ |z| get_dictionary(p, subspan(array_span(a), usize(0), usize({size})), {d}, {length}) }} }} }}"
    else:
        t += [f"    match try_heap_array<u8>(usize({size})) {{", "        None => { unit },", "        Some(w) => {"]
        t += ["    loan_write(w) { |p| fill(array_span(p)) };", f"    let st = Inflate {{ {fields}, window: w }};"]
        call = f"loan_write(d) {{ |q| loan_write(l) {{ |z| get_dictionary(p, {d}, {length}) }} }}"
    t += [f"    let r = loan_read(st) {{ |p| {call} }};", f"    assert(r == i32({code}));"]
    t += ["    let told = loan_read(l) { |z| read(element(array_span(z), usize(0))) };", f"    assert(told == u32({have if tell and code == 0 else 99}));"]
    got = (out or []) + [0] * n
    for i in range(n):
        t += [f"    let g{i} = loan_read(d) {{ |q| read(element(array_span(q), usize({i}))) }};", f"    assert(g{i} == u8({got[i]}));"]
    if today:
        return "\n".join(t + ["    unit", "}\n\n"])
    return "\n".join(t + ["    let Inflate { mode, whave, wnext, window } = st;", "    release_heap(window);", "        },", "    }", "}\n\n"])


# (bi_valid, bi_buf, pending, 長さ)
CASES39 = [(0, 0, 0, 4), (7, 0x55, 1, 4), (8, 0xAB, 0, 4), (13, 0x1ABC, 2, 4), (15, 0x7FFF, 3, 4), (16, 0xBEEF, 0, 4), (16, 0xBEEF, 2, 4)]


def test39(k, c, today):
    valid, buf, at, size = c
    out, v, b, p = [0] * size, valid, buf, at
    if valid == 16:
        out[at], out[at + 1], v, b, p = buf & 255, buf >> 8, 0, 0, at + 2
    elif valid >= 8:
        out[at], v, b, p = buf & 255, valid - 8, buf >> 8, at + 1
    t = [f"fn t{k}() -> unit {{"]
    fields = f"bi_valid: i32({valid}), bi_buf: u16({buf}), pending: usize({at})"
    if today:
        t += [zeros("o", size), f"    let s = Deflate {{ {fields} }};", "    loan_write(s) { |p| loan_write(o) { |q| bi_flush(p, array_span(q)) } };"]
    else:
        t += [f"    match try_heap_array<u8>(usize({size})) {{", "        None => { unit },", "        Some(o) => {", f"    let s = Deflate {{ {fields}, pending_buf: o }};", "    loan_write(s) { |p| bi_flush(p) };"]
    t += ["    let v = loan_read(s) { |p| read(p@bi_valid) };", f"    assert(v == i32({v}));", "    let b = loan_read(s) { |p| read(p@bi_buf) };", f"    assert(b == u16({b}));"]
    t += ["    let n = loan_read(s) { |p| read(p@pending) };", f"    assert(n == usize({p}));"]
    if not today:
        t += ["    let Deflate { bi_valid, bi_buf, pending, pending_buf } = s;"]
    for i in range(size):
        t += [f"    let g{i} = loan_read({'o' if today else 'pending_buf'}) {{ |q| read(element(array_span(q), usize({i}))) }};", f"    assert(g{i} == u8({out[i]}));"]
    if today:
        return "\n".join(t + ["    unit", "}\n\n"])
    return "\n".join(t + ["    release_heap(pending_buf);", "        },", "    }", "}\n\n"])


def now32(t):
    return once(t, (", window: HeapArray<u8> }", " }"), ("fn get_dictionary(st: ref<read,Inflate>, ", "fn get_dictionary(st: ref<read,Inflate>, window: span<read,u8>, "), ("    let window = array_span(st@window);\n", ""))


def now39(t):
    return once(t, (", pending_buf: HeapArray<u8> }", " }"), ("(s: ref<write,Deflate>", "(s: ref<write,Deflate>, out: span<write,u8>"), ("    let out = array_span(s@pending_buf);\n", ""), ("put_byte(s, u8", "put_byte(s, out, u8"), ("put_short(s, buf)", "put_short(s, out, buf)"))


unit32, unit39 = Z32_TYPE + COPY + Z32_STATE + Z32_MAIN, Z39_TYPE + Z39_PUT + Z39_MAIN
main = lambda n: "fn main() -> unit {\n" + "".join(f"    t{k}();\n" for k in range(n)) + "    unit\n}\n"
# 入れる誤り。名前: 置き換え
NEG32 = {
    "short_dictionary": [("            if (have > len(d)) { return i32(-5); } else { unit };\n", "")],
    "wrap_underflow": [("    if (next > have) { return i32(-2); } else { unit };\n", "")],
    "have_past_window": [("    if (have > len(window)) { return i32(-2); } else { unit };\n", "")],
    "whole_from_next": [("copy_into(subspan(window, next, tail), subspan(d, usize(0), tail))", "copy_into(subspan(window, next, have), subspan(d, usize(0), have))")],
    "second_at_have": [("subspan(d, tail, next)", "subspan(d, have, next)")],
    "none_missing": [("        None => { unit },\n        Some(d) =>", "        Some(d) =>")],
    "copy_off_by_one": [("        if (i < len(from)) {", "        if (i <= len(from)) {")],
    "swapped_parts": [("subspan(d, usize(0), tail)", "subspan(d, next, tail)"), ("subspan(d, tail, next)", "subspan(d, usize(0), next)")],
}
ONCE = '''fn put_short(s: ref<write,Deflate>, w: u16) -> unit {
    let out = array_span(s@pending_buf);
    let at = read(s@pending);
    let size = len(out);
    assert(at < size);
    store(element(out, at), u8(w % u16(256)));
    store(element(out, at + usize(1)), u8(w / u16(256)));
    store(s@pending, at + usize(2))
}
'''
SHORT = Z39_PUT[Z39_PUT.index("fn put_short"):].rstrip("\n") + "\n"
NEG39 = {
    "room_unchecked": [("    assert(at < size);\n", "")],
    "room_off_by_one": [("assert(at < size)", "assert(at <= size)")],
    "short_checked_once": [(SHORT, ONCE)],
    "pending_not_advanced": [("    store(element(out, at), c);\n    store(s@pending, at + usize(1))\n", "    store(element(out, at), c)\n")],
    "flush_too_early": [("valid >= i32(8)", "valid >= i32(1)")],
    "high_byte_first": [("    put_byte(s, u8(w % u16(256)));\n    put_byte(s, u8(w / u16(256)))\n", "    put_byte(s, u8(w / u16(256)));\n    put_byte(s, u8(w % u16(256)))\n")],
}
# 持ち主の誤り（target だけ。どちらの関数でも同じ形なので、z32 の1件目の試験に入れる）
OWN = {
    "own_leak": [("    release_heap(window);\n", "")],
    "own_double_release": [("    release_heap(window);\n", "    release_heap(window);\n    release_heap(window);\n")],
    "own_use_after_release": [("    release_heap(window);\n", "    release_heap(window);\n    let late = loan_read(window) { |p| len(array_span(p)) };\n")],
}


def write(name, text):
    p = HERE / name
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text)


for z, unit, neg, cases, test, now, extra in (("z32", unit32, NEG32, CASES32, test32, now32, FILL), ("z39", unit39, NEG39, CASES39, test39, now39, "")):
    tests = lambda today: extra + "".join(test(k, c, today) for k, c in enumerate(cases)) + main(len(cases))
    for k, pairs in ({"ok": []} | neg).items():
        bad = once(unit, *pairs)
        assert (bad == unit) == (k == "ok"), k
        write(f"{z}/target/{k}.nl", bad + tests(False))
        write(f"{z}/today/{k}.nl", now(bad) + tests(True))
for k, pairs in OWN.items():
    write(f"z32/target/{k}.nl", unit32 + FILL + once(test32(0, CASES32[0], False), *pairs) + main(1))
n = lambda t: sum(1 for l in t.splitlines() if l.strip())
print("行数（空行を除く）")
print(f"z32 本体 {n(Z32_MAIN)}　＋呼び先 state_ok {n(Z32_STATE)}　＋写し copy_into {n(COPY)}　＋型 {n(Z32_TYPE)}")
print(f"z39 本体 {n(Z39_MAIN)}　＋補助 put_byte、put_short {n(Z39_PUT)}　＋型 {n(Z39_TYPE)}")
