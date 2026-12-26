"""Write the wrong versions of a_ok.nl and b_ok.nl next to them."""
import pathlib, re
D = pathlib.Path(__file__).parent
def sub(s, *rs):
    for a, b in rs:
        assert s.count(a) == 1, (s.count(a), a); s = s.replace(a, b)
    return s
A, B = ((D / f"{x}_ok.nl").read_text() for x in "ab")
FAIL = "None => { release_heap(node); return u8(1); }"
RANGE = "    if (range <= usize(bcnt)) { return u8(2); } else { unit };\n"
OFFT = "    if (offt > i64(9223372032559808512)) { return u8(2); } else { unit };\n"
END = "    store(u@offt, offt + i64(bcnt));"
for n, s, call in (("a", A, "c_link_text(list, node, u, usize(bcnt), text)"), ("b", B, None)):
    if n == "b":
        call = s[s.index("c_link(list, node, Color {"):]; call = call[:call.index("\n")]
    out = {
        "leak": sub(s, (FAIL, "None => { return u8(1); }")),
        "double": sub(s, (FAIL, FAIL.replace("release_heap(node);", "release_heap(node); release_heap(node);"))),
        "after": sub(s, (call, call + "; release_heap(node)")),
        "range": sub(s, (RANGE, "")),
        "offt": sub(s, (OFFT, "")),
    }
    # The original bug: the clone keeps the text of the unit it came from.
    if n == "a":
        i = s.index("            if (has_text) {"); j = s.index("            } else { c_link(", i)
        out["share"] = sub(s[:i] + "            c_link(list, node, u, usize(bcnt))\n" + s[s.index("\n", j) + 1:],
                           ("    let has_text = c_has_text(u);\n", ""))
        for f in ("c_has_text", "c_text_dup"): out["share"] = re.sub(rf"^fn {f}\b.*\n", "", out["share"], flags=re.M)
        out["share"] = re.sub(r"^fn c_link_text\b.*?^\}\n", "", out["share"], flags=re.M | re.S)
    else:
        i = s.index("            match c_text_dup("); j = s.index("            }\n", i) + len("            }\n")
        out["share"] = s[:i] + ("            c_link(list, node, Color { text: u@text, offt: offt, range: usize(bcnt), "
            "val: read(u@val), fmt: read(u@fmt), invert: read(u@invert) })\n") + s[j:]
        out["share_whole"] = s[:i] + "            c_link(list, node, read(u))\n" + s[j:]
    for k, v in out.items(): (D / f"{n}_bad_{k}.nl").write_text(v)

# The two owners have one type, so they can be swapped. With a named type they cannot.
put = lambda n, v: (D / n).write_text(v)
put("a_bad_swap.nl", sub(A, ("c_link_text(list, node, u, usize(bcnt), text)", "c_link_text(list, text, u, usize(bcnt), node)")))
put("b_bad_swap.nl", sub(B, ("c_link(list, node, Color { text: text,", "c_link(list, text, Color { text: node,")))
w = sub(A, ("struct List {", "struct Node { mem: HeapArray<u8> }\nstruct List {"),
    ("range: usize) -> unit { release_heap(node) }", "range: usize) -> unit { end_node(node) }"),
    ("    release_heap(node)\n", "    end_node(node)\n"),
    ("// 0: done", "fn end_node(n: Node) -> unit { let Node { mem } = n; release_heap(mem) }\n\n// 0: done"),
    ("Some(node) => {", "Some(mem) => {\n            let node = Node { mem: mem };"),
    ("None => { release_heap(node);", "None => { end_node(node);")).replace("node: HeapArray<u8>", "node: Node")
put("a_ok_named.nl", w)
put("a_bad_swap_named.nl", sub(w, ("c_link_text(list, node, u, usize(bcnt), text)", "c_link_text(list, text, u, usize(bcnt), node)")))
