"""点検役に渡す束を作る。AIは呼ばない。
  bundle.py c1|p2 BEFORE AFTER OUT [CHANGE.md]
BEFORE、AFTER は版の置き場所（versions/c1 など）。OUT に、点検役が見る物だけを置く。CHANGE.md は、変更で何を変えるか（上流の変更の文から V が作る。契約の差もここ）。
版の名前、ほかの版、答え、記録の表は入れない。数えた大きさを最後に出す。"""
import difflib, pathlib, shutil, sys
HERE = pathlib.Path(__file__).resolve().parent
FILES = {"c1": {"picohttpparser.c": "picohttpparser.c"}, "p2": {"p2.nl": "parser.nl", "entry_p2.c": "entry.c", "phr_out.h": "phr_out.h"}}


def main(which, before, after, out, change=None):
    before, after, out = map(pathlib.Path, (before, after, out))
    shutil.rmtree(out, ignore_errors=True)
    out.mkdir(parents=True)
    fix = lambda t: t.replace("entry_p2.c", "entry.c").replace("phr_out.h", "phr_out.h").replace("p2.nl", "parser.nl").replace(" (P2)", "")
    diff = []
    for d, src in (("before", before), ("after", after)):
        (out / d).mkdir()
        for f, to in FILES[which].items():
            (out / d / to).write_text(fix((src / f).read_text()))
    for to in FILES[which].values():
        a, b = ((out / d / to).read_text().splitlines(True) for d in ("before", "after"))
        diff += difflib.unified_diff(a, b, f"before/{to}", f"after/{to}")
    (out / "CHANGE.diff").write_text("".join(diff))
    shutil.copy(HERE / "versions/c0/picohttpparser.h", out)
    # 契約から、版の名前と、どこから来たかの話を外す。番号と出所の印は残す
    text = (HERE / "CONTRACT.md").read_text()
    text = text[:text.index("## 5. ")].replace("# picohttpparser `066d2b1e` の契約（1枚。4つの版に共通）", "# picohttpparser の契約")
    head, rest = text.split("出所の印：", 1)
    text = "# picohttpparser の契約\n\n出所の印：" + rest.replace("C0には無い約束。", "").replace("- Q3 公開の宣言は変えない（T1 の A1）", "- Q3 公開の宣言は変えない")
    (out / "CONTRACT.md").write_text(text)
    shutil.copy(HERE / f"items_{which}.md", out / "ITEMS.md")
    if change:
        shutil.copy(change, out / "CHANGE.md")
    size = {f.relative_to(out).as_posix(): f.stat().st_size for f in sorted(out.rglob("*")) if f.is_file()}
    print(which, size, "合計", sum(size.values()))


main(*sys.argv[1:])
