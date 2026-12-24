"""採点用の別の利用者（extra）を、CとPankで同じ手順から作る。python3 -I organizer/make_extra.py（experiment/ で実行）"""
import pathlib

# 1本に1回だけ移す。（移すノード、pred、値）、そのあとの並び、b を取り出したあとの並び
CASES = [
    (("b", None, 7), [["a", "c"], ["b"]], [["a", "c"]]),
    (("b", "c", 2), [["a", "c", "b"]], [["a", "c"]]),
    (("b", "a", 9), [["a", "b", "c"]], [["a", "c"]]),
    (("a", "c", 4), [["b", "c", "a"]], [["c", "a"]]),
    (("c", "a", 6), [["a", "c", "b"]], [["a", "c"]]),
]


def links(lists, value):
    for part in lists:
        for i, x in enumerate(part):
            yield x, value[part[i + 1]] if i + 1 < len(part) else 0, value[part[i - 1]] if i else 0


here = pathlib.Path(__file__).parent
I = " " * 28
for number, (move, lists, rest) in enumerate(CASES, 1):
    value = {"a": 1, "b": 2, "c": 3} | {move[0]: move[2]}
    c, p, k = [], [], 0
    for step, now in ((move, lists), (None, rest)):
        if step:
            e, pred, v = step
            c.append(f"    requeue({e}, {pred or 'NULL'}, {v});")
            q = f"Some({pred})" if pred else "None"
            p.append(f"loan_read(life) {{ |s| requeue({e}, Option<ptr<Node>>::{q}, u8({v}), s) }};")
        else:
            c += [f"    CHECK(evict(b) == {value['b']});", "    free(b);"]
            p += ["let seen = loan_read(life) { |s| evict(b, s) };", f"assert(seen == u8({value['b']}));", "FREE_B"]
        for x, after, before in links(now, value):
            for name, want in (("next", after), ("prev", before)):
                k += 1
                c.append(f"    CHECK(({x}->{name} ? {x}->{name}->payload : 0) == {want});")
                p += [f"let k{k} = loan_read(life) {{ |s| {name}_payload({x}, s) }};", f"assert(k{k} == u8({want}));"]
    t = (here.parent / "kit/c/client.c").read_text()
    i, j = t.index("    CHECK(a->next->payload == 2);"), t.index("    free(c);\n    free(a);\n}")
    (here / f"c/extra{number}.c").write_text(t[:i] + "\n".join(c) + "\n" + t[j:])
    t = (here.parent / "kit/pank/client.nl").read_text()
    i, j = t.index(I + "let ab = "), t.index(I + "let vacant_c = ")
    free_b = t[t.index(I + "let vacant_b = ", i):t.index(I + "let ac = ")]
    body = "".join(free_b if x == "FREE_B" else I + x + "\n" for x in p)
    (here / f"pank/extra{number}.nl").write_text(t[:i] + body + t[j:])
