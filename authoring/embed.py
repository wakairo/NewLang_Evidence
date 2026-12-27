"""Makes the six large bad programs: one hand-written edit each, applied to a large good program."""
import pathlib
L1=pathlib.Path('cases/large/L1.nl').read_text(); L2=pathlib.Path('cases/large/L2.nl').read_text()
def one(name,src,*pairs):
    for a,b in pairs:
        assert src.count(a)==1,(name,src.count(a),a); src=src.replace(a,b)
    pathlib.Path('cases/bad/%s.nl'%name).write_text(src)
one('g01',L1,("                let old = end_table(t);\n                fresh\n","                fresh\n"))
one('g02',L1,("            copy_elements(subspan(pool, at, len(from)), from);\n            store(t@pool_used, at + len(from));\n",
 "            store(t@pool_used, at + len(from));\n            copy_elements(subspan(pool, read(t@pool_used), len(from)), from);\n"))
one('g03',L1,("    if (len(s) == usize(0)) { return Number::NotNumber; } else { unit };\n    let negative = if (usize(0) < len(s)) { read(element(s, usize(0))) == u8(45) } else { false };\n",
 "    let negative = read(element(s, usize(0))) == u8(45);\n"))
one('g04',L2,("                        release_heap(larger);\n","                        release_heap(bytes);\n"))
one('g05',L2,("            store(element(all, at), Account { number: number, opened: day, moves: u32(0), balance: i64(0) });\n            store(l@used, used + usize(1));\n",
 "            store(l@used, used + usize(1));\n            store(element(all, read(l@used)), Account { number: number, opened: day, moves: u32(0), balance: i64(0) });\n"))
one('g06',L2,("            let used = loan_read(m) { |r| loan_write(rows) { |w| decode(r, array_span(w)) } };\n            let gone = end_image(m);\n",
 "            let gone = end_image(m);\n            let used = loan_read(m) { |r| loan_write(rows) { |w| decode(r, array_span(w)) } };\n"))
import re
out=pathlib.Path('cases/bad_empty_main'); out.mkdir(exist_ok=True)
for f in sorted(pathlib.Path('cases/bad').glob('*.nl')):
    s=f.read_text(); i=s.index('fn main() -> unit {'); assert s.count('fn main()')==1
    (out/f.name).write_text(s[:i]+'fn main() -> unit { unit }\n')
print(len(list(out.glob('*.nl'))))
