"""道具の確かめ：正しい答え、誤り9件、別の書き方3件、手を付けない版を通す。NEWLANGC=... python3 organizer/selftest.py FAULTS OUT.tsv
FAULTS は ../tools/make_faults.py の出力。参加者の代わりに、できあがったファイルを置いて check、done、score を呼ぶ。"""
import json, os, pathlib, shutil, subprocess, sys, tempfile

R = pathlib.Path(__file__).resolve().parent.parent
F, O = map(pathlib.Path, sys.argv[1:])
rows = ["答え\t言語\tcheckで見えた問題\tdoneのあとに残った誤り\t内訳"]
with tempfile.TemporaryDirectory() as t:
    env = os.environ | {"EXP_WORK": t}
    tool = lambda *a, cwd=None: subprocess.run([sys.executable, str(R / "exp.py"), *a], env=env, cwd=cwd, capture_output=True, text=True, check=True).stdout
    for name in ["正しい答え", "手を付けない", *(f"1{x}" for x in "abcdefghi"), "1-ok1", "1-ok2", "1-ok3"]:
        for lang in ("c", "pank"):
            who = name.encode().hex()
            tool("start", who, lang)
            d = pathlib.Path(t, f"{who}-{lang}")
            if name.startswith("1") and lang == "c":
                for f in ("list.h", "list.c", "client.c"):
                    text = (F / f"c/factored.{name}" / f).read_text()
                    (d / f).write_text(text.replace('"../../check.h"', '"check.h"').replace('"../check.h"', '"check.h"'))
            elif name.startswith("1"):
                text = (F / f"pank/fn.{name}.nl").read_text()
                i = text.index("fn main() -> unit {")
                (d / "list.nl").write_text(text[:i]), (d / "client.nl").write_text(text[i:])
            elif name == "正しい答え":
                for f in ("list.h", "list.c", "client.c") if lang == "c" else ("list.nl", "client.nl"):
                    shutil.copy(R / "organizer" / lang / f, d / f)
            seen = tool("check", cwd=d)
            kinds = [k for k in ("[警告]", "[-fanalyzer", "[試験]", "[ASan") if k in seen] or (["なし"] if "問題は見つかりません" in seen else ["コンパイラが拒否"])
            tool("done", cwd=d)
            r = json.loads(tool("score", who, lang))
            rows.append("\t".join([name, lang, "、".join(k.strip("[]") for k in kinds), str(r["残った誤り"]), "、".join(r["内訳"]).splitlines()[0] if r["内訳"] else "-"]) + (f"\t手で採点：{'、'.join(r['手で採点する'])}" if r.get("手で採点する") else ""))
O.write_text("\n".join(rows) + "\n")
print("\n".join(rows))
