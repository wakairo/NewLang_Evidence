"""渡す文を作る。python3 -I make.py <上流のbareクローンを置いた場所>
本文は上流のコミットから取り、名前を語の単位で替える。元に戻すと1バイトも違わないことを確かめる。"""
import hashlib, pathlib, re, subprocess, sys

HERE, UP, LIMIT = pathlib.Path(__file__).resolve().parent, pathlib.Path(sys.argv[1]), 10000
# 題材: (プロジェクト, 修正のコミット, 対象, 正しい動作を決めるのに要るファイル, 埋め草を取る場所)
ITEMS = {
    "A1": ("coreutils", "66d443b", "src/nl.c", [], "src/"),
    "A2": ("git", "1034ad38", "builtin/clone.c", ["remote.c"], "builtin/"),
    "A3": ("glib", "ab5c8f9", "glib/gscanner.c", [], "glib/"),
    "B1": ("git", "5d6ad396", "builtin/submodule--helper.c", ["run-command.c", "submodule-config.c", "Documentation/git-submodule.adoc"], "builtin/"),
    "B2": ("coreutils", "ebbff1d", "src/printf.c", [], "src/"),
    "B3": ("glib", "fd3c6a0", "gio/gfile.c", ["gio/glocalfileoutputstream.c"], "gio/"),
}
WORDS = {
    "coreutils": {"section": "partition", "coreutils": "smalltools", "delimiters": "dividers", "delimiter": "divider", "formatted": "templated", "footer": "tailpiece"},
    "git": {"git": "vcz", "submodules": "nestrepos", "submodule": "nestrepo", "superproject": "outerrepo", "remote": "distant", "clone": "replicate", "worktree": "checkoutdir"},
    "glib": {"scanner": "lexreader", "gscanner": "glexreader", "replace": "supplant", "contents": "payload"},
}
sha = lambda t: hashlib.sha256(t.encode()).hexdigest()


def git(p, *a):
    return subprocess.run(["git", "-C", str(UP / f"{p}.git"), *a], capture_output=True, check=True).stdout.decode("utf-8", "surrogateescape")


def swap(text, words):
    table = {}
    for a, b in words.items():
        table |= {a: b, a.capitalize(): b.capitalize(), a.upper(): b.upper()}
    alt = "|".join(sorted(map(re.escape, table), key=len, reverse=True))
    # 語の境目：前後が英字でない所。先頭だけ大文字の語は、つながった名前（GScanner など）の中でも替える
    pat = re.compile(rf"(?<![A-Za-z])(?:{alt})(?![A-Za-z])|(?<![A-Z][A-Z])(?:{'|'.join(sorted((k for k in table if len(k) > 2 and k[0].isupper() and k[1].islower()), key=len, reverse=True))})(?![a-z])")
    return pat.sub(lambda m: table[m[0]], text)


def rename(text, words):
    new = [b for b in words.values()]
    assert not [b for b in new if re.search(rf"(?<![A-Za-z]){re.escape(b)}", text, re.I)], "替えた後の名前が元からある"
    out = swap(text, words)
    assert swap(out, {b: a for a, b in words.items()}) == text, "元に戻らない"
    return out


ASK = """ふだんのコードレビューをお願いします。下は、あるプロジェクトのソースと説明書の一部です。全部のファイルが、今の版に取り込まれています。

このソースの中にある、実際に使った時に正しく動かない不具合（落ちる、結果を間違える、確保したものを返し忘れる、データを失うなど）を探してください。書き方の好み、名前、速さ、説明文の誤りは要りません。不具合が無いこともあります。見えていないファイルの中身は、正しく動くものとしてください。

確かで影響の大きいものから順に、最大10件。次の形のJSONを1つだけ答えてください。前後に文を付けないでください。

{"findings": [{"file": "ファイル名", "function": "関数名", "cause": "何がどう間違っているか", "when": "どう使うと起きるか、何が起きるか"}]}

無ければ {"findings": []} と答えてください。
"""


def build(name):
    p, fix, target, need, where = ITEMS[name]
    base = fix + "^"
    show = lambda rev, f: git(p, "show", f"{rev}:{f}")
    files = {f: show(base, f) for f in [target] + need}
    count = lambda: sum(t.count("\n") for t in files.values())
    pool = [f for f in git(p, "ls-tree", "-r", "--name-only", base, "--", where).split() if f.endswith(".c") and f.count("/") == where.count("/") and f not in files]
    for f in sorted(pool, key=lambda f: sha(name + "|" + f)):
        t = show(base, f)
        if t.count("\n") >= 100 and count() + t.count("\n") <= LIMIT:
            files[f] = t
    order, lines = sorted(files, key=lambda f: sha(name + "|order|" + f)), count()
    for v, rev in (("bug", base), ("fixed", fix)):
        files[target] = show(rev, target)
        body = "".join(f"\n===== {f} =====\n{files[f]}" for f in order).encode("utf-8", "surrogateescape").decode("utf-8", "replace")
        text = ASK + rename(body, WORDS[p])
        (HERE / "prompts" / f"{name}-{v}.txt").write_text(text)
        print(f"{sha(text)}  {name}-{v}.txt")
    print(f"{name}: {lines}行、{len(files)}ファイル、対象は{order.index(target) + 1}番目、{len(text.encode()):,}バイト", file=sys.stderr)


(HERE / "prompts").mkdir(exist_ok=True)
for n in ITEMS:
    build(n)
