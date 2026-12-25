"""「調べなくてよい」と伝えると、読む費用がどれだけ減るか（../PLAN_COST.md の実験1）。python3 make.py → prompts/*.txt と PROMPTS.sha256
予備と同じ題材と文に、道具の結果の1節だけを足す。メモリの誤りが無い10項目だけを使う。T3は、説明文に食い違いがあるので外す。"""
import hashlib, pathlib, subprocess, sys, tempfile
here = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(here.parent / "pilot"), str(here.parent)]
from items import THEMES as ITEMS
from prompts import prompt
from sources import THEMES
from verify import SAN, build, edit, plain_test

ERRORS = {"T1": "T1-5", "T2": "T2-5", "T4": "T4-5", "T5": "T5-5", "T6": "T6-5"}  # 結果だけが違う誤り
PROVED = """# 道具の結果

変更後のコードの全体を検査器が調べ、次の3つが**どの入力でも起きない**ことを証明済みです：範囲外の読み書き、解放後の使用、二重解放。
この3つは、調べ直さなくて構いません。約束どおりの結果になるか、漏れが無いかは、検査器は調べていません。
"""


def tools(files):
    """Cの道具の、実際の出力"""
    d = pathlib.Path(tempfile.mkdtemp())
    for n, t in files.items():
        (d / n).write_text(t)
    cs = [n for n in files if n.endswith(".c")]
    rows = []
    for name, cmds in (("gcc-14 -O2 -Wall -Wextra", [["gcc-14", "-std=c17", "-O2", "-Wall", "-Wextra", "-c", *cs]]),
                       ("gcc-14 -fanalyzer（-O0、-O1、-O2）", [["gcc-14", "-std=c17", o, "-fanalyzer", "-c", *cs] for o in ("-O0", "-O1", "-O2")]),
                       ("clang --analyze", [["clang", "--analyze", "-std=c17", *cs]])):
        runs = [subprocess.run(c, cwd=d, capture_output=True, text=True) for c in cmds]
        assert not any(r.returncode for r in runs)
        said = list(dict.fromkeys(l for r in runs for l in r.stderr.splitlines() if "warning:" in l))
        rows.append(f"- `{name}`：" + ("警告なし" if not said else "警告あり\n" + "\n".join(f"  - `{l}`" for l in said)))
    subprocess.run(["rm", "-r", str(d)])
    r = build(files, None, SAN, True)
    assert r.returncode == 0 and not r.stderr
    rows.append("- 今の試験を、ASan、UBSan、LeakSanitizer を付けて実行：報告なし")
    return "# 道具の結果\n\n変更後のコードに、次の道具を掛けました。\n\n" + "\n".join(rows) + "\n\n静的な道具は、誤りを全部見つけるとは限りません。実行時の検査は、今の試験が通った所しか見ていません。\n"


if __name__ == "__main__":
    out = here / "prompts"
    out.mkdir(exist_ok=True)
    for t, bad in ERRORS.items():
        x = THEMES[t]
        for i, f in ((f"{t}-1", x["after"]), (bad, edit(x["after"], x["bad"][bad]))):
            base = prompt(ITEMS[t]["change"], x["before"], f, plain_test(f))
            assert base.count("# 答えること\n") == 1
            for name, extra in (("none", ""), ("tools", tools(f) + "\n"), ("proved", PROVED + "\n")):
                (out / f"{i}.{name}.txt").write_text(base.replace("# 答えること\n", extra + "# 答えること\n"))
    frozen = {n.split("/")[-1]: h for h, n in (l.split("  ") for l in (here.parent / "pilot/PROMPTS.sha256").read_text().splitlines())}
    for bad in ERRORS.values():  # 何も足さない版は、予備の文と1文字も違わない
        assert hashlib.sha256((out / f"{bad}.none.txt").read_bytes()).hexdigest() == frozen[f"{bad}.txt"], bad
    (here / "PROMPTS.sha256").write_text("".join(f"{hashlib.sha256(p.read_bytes()).hexdigest()}  prompts/{p.name}\n" for p in sorted(out.glob("*.txt"))))
