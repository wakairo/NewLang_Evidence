"""変更2のPank関数版（../pank/ch2/fn_va.nl）へ、../CONTRACT.md の誤り2a〜2jと正しい別の書き方を1つずつ入れる。
python3 -I make_faults2.py V2478 OUT"""
import pathlib, sys

R, O = map(pathlib.Path, sys.argv[1:])
O.mkdir(parents=True, exist_ok=True)
BASE = (R / "pank/ch2/fn_va.nl").read_text()
I = " " * 28


def put(name, *pairs, text=BASE):
    for old, new in pairs:
        assert text.count(old) == 1, (name, text.count(old), old)
        text = text.replace(old, new)
    (O / f"fn.{name}.nl").write_text(text)


def free(x, tag=""):
    return (f"{I}let vacant_{x}{tag} = loan_exclusive_read(life) {{ |ending| destroy({x}, ending) }};\n"
            f"{I}let full_{x}{tag} = erase_slot<Node>(vacant_{x}{tag});\n{I}deallocate(allocation_{x}, full_{x}{tag});\n")


def part(start, end):
    i = BASE.index(start)
    return BASE[i:BASE.index(end, i)]


CALL = f"{I}let Evicted {{ life, seen }} = evict(b, allocation_b, life);\n"
SEEN = f"{I}assert(seen == u8(2));\n"
READ = "loan_read(life) { |s| let r = ref_from_ptr(read, e, s); read(r@payload) }"
RELINK = part("    loan_read(life) { |s|\n        let r = ref_from_ptr(read, e, s);\n        let next", "    let vacant = ")
RELEASE = part("    let vacant = loan_exclusive_read(life) { |ending| destroy(e, ending) };", "    life\n}")
NEXT = part("        match next {", "        match prev {")
EVICT = f"    let seen = {READ};\n    let after = remque(e, owner, life);\n"

put("2a", (SEEN, SEEN + free("b")))
put("2b", (EVICT, "    let after = remque(e, owner, life);\n    let seen = " + READ.replace("life", "after") + ";\n"))
put("2c", (RELEASE, ""))
put("2d", (RELINK + RELEASE, RELEASE + RELINK))
put("2e", (NEXT, ""))
put("2f", (SEEN, SEEN + f"{I}let again = loan_read(life) {{ |s| let r = ref_from_ptr(read, b, s); read(r@payload) }};\n{I}assert(again == u8(2));\n"))
third = BASE.index("Some(grant_c)")
fail = BASE.rindex("None =>", 0, third)
FA = free("a")
assert BASE[fail:third].count(FA) == 1
(O / "fn.2g.nl").write_text(BASE[:fail] + BASE[fail:third].replace(FA, "") + BASE[third:])
put("2h", (RELINK, ""))
put("2i", (EVICT, "    let after = remque(e, owner, life);\n"), ("Evicted { life: after, seen: seen }", "Evicted { life: after, seen: u8(0) }"))
put("2j", ("evict(b, allocation_b, life)", "evict(c, allocation_c, life)"))
# 正しい別の書き方
HEAD = "fn remque(e: ptr<Node>, owner: Allocation, life: LifetimeDomain) -> LifetimeDomain {\n"
BODY = HEAD + RELINK + RELEASE + "    life\n}\n"
inner = RELINK.split("\n", 1)[1].rsplit("    };\n", 1)[0].replace("\n    ", "\n")[4:]
put("2-ok1", (BODY, "fn detach(e: ptr<Node>, s: ref<read,LifetimeDomain>) -> unit {\n" + inner + "}\n\n"
              "fn release(e: ptr<Node>, owner: Allocation, life: LifetimeDomain) -> LifetimeDomain {\n" + RELEASE + "    life\n}\n\n"
              + HEAD + "    loan_read(life) { |s| detach(e, s) };\n    release(e, owner, life)\n}\n"),
    ("    let after = remque(e, owner, life);\n", "    loan_read(life) { |s| detach(e, s) };\n    let after = release(e, owner, life);\n"))
put("2-ok2", (BODY, HEAD.replace("-> LifetimeDomain {", "-> Evicted {") + f"    let seen = {READ};\n" + RELINK + RELEASE + "    Evicted { life: life, seen: seen }\n}\n"),
    (EVICT + "    Evicted { life: after, seen: seen }\n", "    remque(e, owner, life)\n"))
