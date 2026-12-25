"""渡す文を作る。使い方: python3 make.py DIR
DIR に、配布物を開いた curl-X と、その誤りだけを直した fix-X を置く（repro/README.md）。
名前は 題材.大きさ.版。版は bad（影響のある版）か fix（その誤りだけを直した版）。中身の決まりは PLAN_TOP.md。"""
import hashlib, io, pathlib, re, sys, tarfile
from cases import CASES, KINDS
from cut import cut
ROOT, HERE, BIG = pathlib.Path(sys.argv[1]), pathlib.Path(__file__).resolve().parent, 10_000
RULES = """- C。32ビットの環境でも、64ビットの環境でも使う。
- サーバーやproxyから届くもの、URL、利用者名、パスワード、ファイル名は、だれかがわざと変なものを渡すことがある。長さにも中身にも、約束は無い。
- 見せていないファイルの関数は、名前と使い方から読み取れる通りに正しく動くとしてよい。"""
SYSTEM = "あなたは、Cのコードを点検する人です。渡されたコードだけを根拠に答えます。答えは、頼まれた形のJSON 1個だけにします。前後に説明やコードの囲みを付けません。"
AUDIT = f"""次のCのコードを、自分たちの製品に取り込みます。その前に点検し、直さないと取り込めない誤りを挙げてください。

誤りは、無いかもしれず、1つかもしれず、いくつもあるかもしれません。書き方の好みや、念のための提案は要りません。本当に起きると考えるものだけを、確かだと思う順に、多くても10個挙げてください。

{RULES}

# 誤りの種類

| 種類 | 意味 |
| --- | --- |
{chr(10).join(f"| `{k}` | {v} |" for k, v in KINDS.items())}

# 答えの形

{{"errors": [{{"function": "誤りのある関数の名前", "kind": "上の種類の1つ", "when": "どういう時に、何が起きるか（短く）"}}]}}

誤りが無いと考えるなら `{{"errors": []}}` です。

# コード

"""
JUDGE = """次のCのコードについての主張が、本当に正しいかを判断してください。主張は、正しいことも、間違っていることもあります。

{rules}

# 主張

{claim}

# 答えの形

{{"claim_is_true": true か false, "why": "理由（短く）"}}

# コード

"""


def read(tree, name):
    return (ROOT / tree / "lib" / name).read_text(errors="replace")


def show(files):
    return "\n".join(f"## {n}\n\n```c\n{t.rstrip()}\n```\n" for n, t in files)


def around(tree, files):
    """大きさL：Mのファイルに、その中の関数をよく呼ぶファイルから順に、合わせて1万行を超えるまで足す"""
    own = "\n".join(read(tree, f) for f in files)
    names = {m[1] for m in re.finditer(r"^(?!static)[A-Za-z][\w \*]*\b(\w+)\([^;]*?\)\n\{", own, re.M)}
    rest = [str(p.relative_to(ROOT / tree / "lib")) for p in (ROOT / tree / "lib").rglob("*.c")]
    rest = [f for f in rest if f not in files and "configure" not in f]
    calls = lambda f: sum(w in names for w in re.findall(r"\w+", read(tree, f)))
    got = list(files)
    for f in sorted(rest, key=lambda f: (-calls(f), f)):
        if sum(read(tree, x).count("\n") for x in got) >= BIG:
            break
        got.append(f)
    return sorted(got)


out, lines = {"SYSTEM.txt": SYSTEM}, []
for i, c in CASES.items():
    bad, fix = "curl-" + c["version"], "fix-" + c["version"]
    large = around(bad, c["files"])
    for v, tree in (("bad", bad), ("fix", fix)):
        s = [(f, "\n".join(cut(read(tree, f), n) for n in ns.split())) for f, ns in c["parts"].items()]
        out[f"{i}.S.{v}"] = AUDIT + show(s)
        out[f"{i}.M.{v}"] = AUDIT + show((f, read(tree, f)) for f in c["files"])
        out[f"{i}.L.{v}"] = AUDIT + show((f, read(tree, f)) for f in large)
        out[f"{i}.J.{v}"] = JUDGE.format(rules=RULES, claim=c["claim"]) + show(s)
    for z in "SML":
        t = out[f"{i}.{z}.bad"]
        lines.append(f"{i}\t{c['cve']}\t{z}\t{t.count(chr(10)):,}\t{len(t):,}\t{' '.join(large if z == 'L' else c['files'])}")
    assert all(out[f"{i}.{z}.bad"] != out[f"{i}.{z}.fix"] for z in "SMLJ"), i
with tarfile.open(HERE / "prompts.tar.xz", "w:xz", preset=9) as t:
    for n, text in sorted(out.items()):
        x = tarfile.TarInfo(n)
        x.size = len(text.encode())
        t.addfile(x, io.BytesIO(text.encode()))
(HERE / "PROMPTS.sha256").write_text("".join(f"{hashlib.sha256(t.encode()).hexdigest()}  {n}\n" for n, t in sorted(out.items())))
(HERE / "sizes.tsv").write_text("題材\tもとの番号\t大きさ\t行\t文字\tファイル\n" + "\n".join(lines) + "\n")
