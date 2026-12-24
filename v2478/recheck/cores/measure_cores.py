"""核のC側と行数。python3 -I measure_cores.py CORES PANK_TXT OUT.tsv"""
import pathlib, re, subprocess, sys, tempfile

R, P, O = map(pathlib.Path, sys.argv[1:])
pank = {}
for line in P.read_text().splitlines():
    k, layer, msg = (x.strip() for x in line.split("|", 2))
    if layer == "native":
        codes = set(re.findall(r"O[02]/\d:(\d+)", msg))
        pank[k] = "native" if codes == {"0"} else "native・値の確認で停止"
    else:
        pank[k] = re.search(r"\((\w+)\)\[([\w-]+)\]", msg).expand(r"\1 \2")


def run(*a):
    p = subprocess.run(a, capture_output=True, text=True)
    return p.returncode, p.stdout + p.stderr


def tags(text):
    return ",".join(sorted(set(re.findall(r"\[-W([\w-]+?)=?\d*\]", text)) | set(re.findall(r"warning: .*\[([\w]+\.[\w.]+)\]", text)))) or "-"


def lines(text, cut):
    text = re.sub(r"^#include.*\n", "", text[:text.index(cut)], flags=re.M)
    return sum(1 for l in text.splitlines() if l.strip() and not l.strip().startswith("//"))


rows = ["不具合\t版\t普通のC(警告)\t足した解析(gcc -fanalyzer)\t足した解析(clang)\tCの実行(ASan/UBSan)\tPank\tCの行\tPankの行"]
with tempfile.TemporaryDirectory() as t:
    for d in sorted(R.iterdir()):
        for k in ("ok", "bad", "alt"):
            c = d / f"{k}.c"
            plain = tags(run("gcc-14", "-std=c17", "-O2", "-Wall", "-Wextra", "-c", str(c), "-o", f"{t}/o")[1])
            an = set()
            for o in ("-O0", "-O1", "-O2"):
                an |= set(tags(run("gcc-14", "-std=c17", o, "-Wall", "-Wextra", "-fanalyzer", "-c", str(c), "-o", f"{t}/o")[1]).split(","))
            cl = tags(run("clang", "--analyze", "-std=c17", "-Xclang", "-analyzer-output=text", str(c), "-o", f"{t}/p")[1])
            rc, e = run("gcc-14", "-std=c17", "-O0", "-g", "-fsanitize=address,undefined", str(c), "-o", f"{t}/x")
            assert rc == 0, e
            rc, e = run(f"{t}/x")
            m = re.search(r"AddressSanitizer: ([\w-]+)|LeakSanitizer|runtime error: ([^\n]{0,40})", e)
            san = f"{rc}" + (f" {m.group(1) or m.group(2) or 'leak'}" if m else "")
            nl = (d / f"{k}.nl").read_text()
            rows.append("\t".join([d.name, k, plain, ",".join(sorted(an - {"-"})) or "-", cl, san, pank[f"{d.name}/{k}"],
                                   str(lines(c.read_text(), "// ---- main")), str(lines(nl, "fn main()"))]))
O.write_text("\n".join(rows) + "\n")
