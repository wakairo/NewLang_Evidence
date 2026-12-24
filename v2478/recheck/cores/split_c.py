"""核のbadを、関数ごとに別の翻訳単位へ分けたときのCの警告（追加の測定。RULES.md の後で足した）。python3 -I split_c.py CORES OUT.tsv"""
import pathlib, re, subprocess, sys, tempfile

R, O = map(pathlib.Path, sys.argv[1:])


def tags(a):
    e = subprocess.run(a, capture_output=True, text=True)
    text = e.stdout + e.stderr
    assert "error:" not in text, text
    return set(re.findall(r"\[-W([\w-]+?)=?\d*\]", text)) | set(re.findall(r"warning: .*\[([\w]+\.[\w.]+)\]", text))


rows = ["不具合\t版\t関数の数\t普通のC\tgcc -fanalyzer\tclang --analyze"]
with tempfile.TemporaryDirectory() as t:
    for d in sorted(R.iterdir()):
        for k in ("ok", "bad"):
            text = (d / f"{k}.c").read_text().replace("// ---- main\n", "")
            fns = re.findall(r"^(?!struct)[a-z_][^\n;{}]*\)\n\{\n.*?^\}\n", text, flags=re.S | re.M)
            head = text
            for f in fns:
                head = head.replace(f, "")
            head += "".join(f.split("\n{")[0] + ";\n" for f in fns if not f.startswith("int main"))
            plain, an, cl = set(), set(), set()
            for i, f in enumerate(fns):
                p = pathlib.Path(t) / f"{i}.c"
                p.write_text(head + f)
                plain |= tags(["gcc-14", "-std=c17", "-O2", "-Wall", "-Wextra", "-c", str(p), "-o", f"{t}/o"])
                for o in ("-O0", "-O1", "-O2"):
                    an |= tags(["gcc-14", "-std=c17", o, "-Wall", "-Wextra", "-fanalyzer", "-c", str(p), "-o", f"{t}/o"])
                cl |= tags(["clang", "--analyze", "-std=c17", str(p), "-o", f"{t}/p"])
            rows.append("\t".join([d.name, k, str(len(fns)), *(",".join(sorted(x)) or "-" for x in (plain, an, cl))]))
O.write_text("\n".join(rows) + "\n")
print("\n".join(rows))
