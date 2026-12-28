import re
def sub(x,prs):
    p=f'fixed/{x}/shelf.nl'; s=open(p).read()
    for a,b in prs:
        assert s.count(a)==1,(x,a,s.count(a)); s=s.replace(a,b)
    open(p,'w').write(s)
sub('A',[("    let most = { let c = len(in) / usize(3); c + usize(1) };","    // Most items: the shortest command, `B`, has 2 bytes and adds at most one.\n    let most = { let c = len(in) / usize(2); c + usize(1) };")])
sub('C',[("nonnull limit: ref<read,usize>","limit: Option<usize>"),
("    let most_out = read(limit);\n    let cap = if (most_out < len(out)) { most_out } else { len(out) };",
"    let all = len(out);\n    let cap = match limit { None => { all }, Some(x) => { if (x < all) { x } else { all } }, };")])
sub('H',[("return code; } else { unit };\n    release_heap(items);\n","return code; } else { unit };\n"),
("count, out) };\n","count, out) };\n    release_heap(items);\n")])
b=open('B/shelf.nl').read()
sub('B',[
("// Adds the tag at `at`. Returns the new number of items.\n","""// Adds 1 to the times of the item `i`.
fn once_more(items: span<write,Item>, i: usize) -> unit {
    let n6 = len(items); assert(i < n6);
    let Item { at: a, size: s, times, next } = read(element(items, i));
    let up = if (times < usize(4294967295)) { times + usize(1) } else { times };
    set_times(items, i, up)
}
// `count`: the new number of items. `item`: the item that has the tag, counted from 1.
struct Added { count: usize, item: usize }
// Adds the tag at `at`.
"""),
("fn add_tag(text: span<read,u8>, items: span<write,Item>, heads: span<write,usize>, count: usize, at: usize, size: usize) -> usize {","fn add_tag(text: span<read,u8>, items: span<write,Item>, heads: span<write,usize>, count: usize, at: usize, size: usize) -> Added {"),
("""        let i = k - usize(1); let n6 = len(items); assert(i < n6);
        let Item { at: a, size: s, times, next } = read(element(items, i));
        let up = if (times < usize(4294967295)) { times + usize(1) } else { times };
        set_times(items, i, up);
        return count;
""","""        once_more(items, k - usize(1));
        return Added { count: count, item: k };
"""),
("    store(element(heads, slot), more);\n    more\n","    store(element(heads, slot), more);\n    Added { count: more, item: more }\n"),
("""    // k, a, s: the last command that was not an `R`: its kind, text and size.
    loop (i = usize(0), count = usize(0), k = u8(68), a = usize(0), s = usize(0)) {""",
"""    // k: the kind of the last command that was not an `R`; 0: there was none yet.
    // item: if k is `A`, the item that has its tag, counted from 1. It is still on the shelf: only `R` came after it.
    // So an `R` does not read the text again, and its time does not depend on the size of that text.
    loop (i = usize(0), count = usize(0), k = u8(0), item = usize(0)) {"""),
(b[b.index("        let again = kind"):b.index("        continue(at + size, now, k2")],
"""        if (kind == u8(82)) {
            if (k == u8(0)) { break End { count: count, code: i32(1) }; } else { unit };
            if (k == u8(65)) { assert(item > usize(0)); once_more(items, item - usize(1)) } else { unit }; // `D` again changes nothing
            continue(at + size, count, k, item);
        } else { unit };
        let now = if (kind == u8(65)) { add_tag(text, items, heads, count, at, size) } else {
            if (kind != u8(68)) { break End { count: count, code: i32(1) }; } else { unit };
            drop_tag(text, items, heads, count, at, size);
            Added { count: count, item: usize(0) }
        };
        let Added { count: count2, item: item2 } = now;
"""),
("continue(at + size, now, k2, a2, s2)","continue(at + size, count2, kind, item2)"),
])
