"""点検役に渡す束を作る。AIは呼ばない。
  bundle.py c1|p2 K BEFORE AFTER H_BEFORE H_AFTER OUT
K は変更の番号（1から8）。BEFORE、AFTER は版の置き場所（versions/c1 など）、H_BEFORE、H_AFTER は同じ所までの C0 の置き場所（公開のヘッダをここから取る）。
OUT に、点検役が見る物だけを置く。契約は **K までの変更を入れた物**、CHANGE.md は変更の文と契約の差（どちらも changes/changes.py）。
版の名前、ほかの版、答え、記録の表は入れない。数えた大きさを最後に出す。"""
import difflib, pathlib, shutil, sys
HERE = pathlib.Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE / "changes"))
import changes
FILES = {"c1": {"picohttpparser.c": "picohttpparser.c"}, "p2": {"p2.nl": "parser.nl", "entry_p2.c": "entry.c", "phr_out.h": "phr_out.h"}}


def main(which, k, *dirs):
    k = int(k)
    before, after, h_before, h_after, out = map(pathlib.Path, dirs)
    shutil.rmtree(out, ignore_errors=True)
    out.mkdir(parents=True)
    fix = lambda t: t.replace("entry_p2.c", "entry.c").replace("phr_out.h", "phr_out.h").replace("p2.nl", "parser.nl").replace(" (P2)", "")
    diff = []
    for d, src, h in (("before", before, h_before), ("after", after, h_after)):
        (out / d).mkdir()
        for f, to in FILES[which].items():
            (out / d / to).write_text(fix((src / f).read_text()))
        shutil.copy(h / "picohttpparser.h", out / d)
    for to in [*FILES[which].values(), "picohttpparser.h"]:
        a, b = ((out / d / to).read_text().splitlines(True) for d in ("before", "after"))
        diff += difflib.unified_diff(a, b, f"before/{to}", f"after/{to}")
    (out / "CHANGE.diff").write_text("".join(diff))
    # 契約から、版の名前と、どこから来たかの話を外す。番号と出所の印は残す
    text = changes.contract(k)
    text = text[:text.index("## 5. ")].replace("# picohttpparser `066d2b1e` の契約（1枚。4つの版に共通）", "# picohttpparser の契約")
    head, rest = text.split("出所の印：", 1)
    text = "# picohttpparser の契約\n\n出所の印：" + rest.replace("C0には無い約束。", "").replace("- Q3 公開の宣言は変えない（T1 の A1）", "- Q3 公開の宣言は変えない")
    (out / "CONTRACT.md").write_text(text)
    shutil.copy(HERE / f"items_{which}.md", out / "ITEMS.md")
    (out / "CHANGE.md").write_text(changes.change(k))
    size = {f.relative_to(out).as_posix(): f.stat().st_size for f in sorted(out.rglob("*")) if f.is_file()}
    print(which, size, "合計", sum(size.values()))


main(*sys.argv[1:])
