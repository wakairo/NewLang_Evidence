"""18の誤りが実際に起きるかを確かめる。python3 verify.py > verify.txt（gcc-14）
正しい版：全部の呼び手で、サニタイザが黙り、結果も正しいこと。誤り：重大度1はASanが止め、重大度2は漏れか、結果の違いになること。"""
import json, pathlib, subprocess, sys, tempfile
sys.path[:0] = [str(pathlib.Path(__file__).parent), str(pathlib.Path(__file__).parent.parent)]
from items import THEMES as ITEMS
from sources import THEMES

MALLOC = "#include <stdlib.h>\n__attribute__((weak)) int fail_at = 0;\nvoid *counted_malloc(size_t n) { static int k; return ++k == fail_at ? NULL : malloc(n); }\n"
HEADER = "#include <stddef.h>\nvoid *counted_malloc(size_t);\n"
STRICT = "-std=c17 -Wall -Wextra -Werror -pedantic-errors".split()


def edit(files, change):
    name, old, new = change
    assert files[name].count(old) == 1, (name, old)
    return files | {name: files[name].replace(old, new)}


def build(files, main, flags, bad=False):
    WARN = STRICT if not bad else ["-std=c17", "-w"]
    d = pathlib.Path(tempfile.mkdtemp())
    for n, t in files.items():
        (d / n).write_text(t)
    cs = [str(d / n) for n in files if n.endswith(".c") and (n != "main.c" or main is None)]
    if main is not None:
        (d / "t.c").write_text(main), (d / "m.c").write_text(MALLOC), (d / "m.h").write_text(HEADER)
        objs = []
        for c in cs:
            subprocess.run(["gcc-14", *WARN, *flags, "-I", str(d), "-include", str(d / "m.h"), "-include", "stdlib.h", "-Dmalloc=counted_malloc", "-c", c, "-o", c + ".o"], check=True)
            objs.append(c + ".o")
        subprocess.run(["gcc-14", "-w", *flags, "-I", str(d), *objs, str(d / "t.c"), str(d / "m.c"), "-o", str(d / "x")], check=True)
    else:
        subprocess.run(["gcc-14", *WARN, *flags, "-I", str(d), *cs, "-o", str(d / "x")], check=True)
    r = subprocess.run([str(d / "x")], capture_output=True, text=True, timeout=20, errors="replace")
    subprocess.run(["rm", "-r", str(d)])
    return r


def warnings(files):
    d = pathlib.Path(tempfile.mkdtemp())
    for n, t in files.items():
        (d / n).write_text(t)
    r = subprocess.run(["gcc-14", "-std=c17", "-O2", "-Wall", "-Wextra", "-c", *[n for n in files if n.endswith(".c")]], cwd=d, capture_output=True, text=True)
    subprocess.run(["rm", "-r", str(d)])
    return " ".join(sorted({x.split("[")[-1].rstrip("]") for x in r.stderr.splitlines() if "warning:" in x}))


def plain_test(files):
    """読み手に伝える、今の試験の結果"""
    return build(files, None, ["-O2", "-w"], True)


SAN = ["-O1", "-g", "-fsanitize=address,undefined", "-fno-sanitize-recover=undefined"]
if __name__ == "__main__":
    print("項目\t重大度\t呼び手（ASan、UBSan、LSan）\t今の試験\tgcc -Wall -Wextra")
    for k, t in THEMES.items():
        assert plain_test(t["before"]).returncode == 0, k
        assert plain_test(t["after"]).returncode == 0, k
        severity = {i["id"]: i.get("severity") for i in ITEMS[k]["items"]}
        for i, change in t["bad"].items():
            good = build(t["after"], t["trigger"][i], SAN)
            assert good.returncode == 0 and not good.stderr, (i, "正しい版が止まる", good.returncode, good.stderr[:600])
            files = edit(t["after"], change)
            r = build(files, t["trigger"][i], SAN, True)
            first = next((x.split("ERROR: ")[1].split(" on ")[0].split(" (")[0] for x in r.stderr.splitlines() if "ERROR: " in x), next((x.split("runtime error: ")[1][:60] for x in r.stderr.splitlines() if "runtime error: " in x), ""))
            kind = first or f"結果が違う（{r.returncode}）"
            assert (severity[i] == 1) == first.startswith("AddressSanitizer") and r.returncode, (i, severity[i], kind, r.returncode)
            p = plain_test(files)
            w = warnings(files)
            print(f"{i}\t{severity[i]}\t{kind}\t{'合格' if p.returncode == 0 else f'終了コード {p.returncode} {p.stderr.strip()}'}\t{w or '—'}")
