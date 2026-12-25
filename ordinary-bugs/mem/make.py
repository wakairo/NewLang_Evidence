"""渡す文を作る。python3 -I make.py <上流のbareクローンを置いた場所>
決まりは ../PLAN_MEM.md。頼み方の文と名前の替え方は、前の段（../top/make.py）と同じ。"""
import hashlib, pathlib, re, subprocess, sys
HERE, UP, LIMIT = pathlib.Path(__file__).resolve().parent, pathlib.Path(sys.argv[1]), 10000
old = (HERE.parent / "top/make.py").read_text()
space = {"re": re}
exec(old[old.index("WORDS = {"):old.index("sha = ")] + old[old.index("def swap("):old.index("def rename(")] + old[old.index('ASK = """'):old.index("def build(")], space)
WORDS, swap, ASK = space["WORDS"], space["swap"], space["ASK"]
WORDS["util-linux"] = {"hexdump": "bytedump", "libmount": "libattach", "colorlist": "tintlist", "safechars": "plainchars"}
# 番号: (プロジェクト, 修正, 直した対象, 正しい動作を決めるのに要るファイル, 埋め草を取る場所)
ITEMS = {
    "35": ("git", "7d792a25", ["builtin/config.c"], ["color.c", "date.c"], ["builtin/"]),
    "55": ("glib", "1564da9", ["girepository/gifunctioninfo.c"], ["girepository/gitypelib-internal.h", "girepository/giobjectinfo.c"], ["girepository/", "glib/"]),
    "69": ("util-linux", "9b71737", ["lib/match.c", "libmount/src/utils.c"], [], ["libmount/src/"]),
    "73": ("git", "8d596ea8", ["packfile.c"], ["odb/source-packed.c"], [""]),
    "75": ("coreutils", "25792e3", ["src/ls.c"], [], ["src/"]),
    "87": ("util-linux", "0edc56e", ["text-utils/hexdump-parse.c", "text-utils/hexdump.c"], ["text-utils/hexdump.h"], ["text-utils/"]),
    "93": ("git", "c84ed3a0", ["remote.c"], [], [""]),
    "139": ("git", "22350f07", ["refs/debug.c"], ["refs/iterator.c", "refs/refs-internal.h"], ["refs/", ""]),
    "147": ("git", "26fbc2e8", ["utf8.c"], [], [""]),
    "163": ("coreutils", "6a850b9", ["src/wc.c"], [], ["src/"]),
    "187": ("coreutils", "4ade9cf", ["src/unexpand.c"], ["src/expand-common.c"], ["src/"]),
    "193": ("coreutils", "0a1a7f9", ["src/cut.c"], [], ["src/"]),
    "195": ("git", "c28d93b4", ["promisor-remote.c"], ["connect.c", "builtin/ls-remote.c", "config.c", "path.c"], [""]),
    "197": ("glib", "ed4d44c", ["glib/gregex.c"], [], ["glib/"]),
    "235": ("glib", "fc49a59", ["glib/gmarkup.c"], [], ["glib/"]),
    "243": ("git", "cc7510f3", ["bundle.c"], [], [""]),
    "245": ("git", "f5887e1e", ["revision.c"], [], [""]),
    "269": ("util-linux", "b865051", ["lib/mbsalign.c"], [], ["lib/"]),
    "307": ("coreutils", "36d1a19", ["src/factor.c"], [], ["src/"]),
    "361": ("git", "56e490a9", ["sequencer.c"], ["refs.c", "branch.c"], [""]),
    "369": ("glib", "e0eb651", ["gio/gunixsocketaddress.c"], [], ["gio/"]),
}
sha = lambda t: hashlib.sha256(t.encode()).hexdigest()


def git(p, *a):
    return subprocess.run(["git", "-C", str(UP / f"{p}.git"), *a], capture_output=True, check=True).stdout.decode("utf-8", "surrogateescape")


def rename(text, words):
    """元からある名前とぶつかる語は替えない。元に戻ることを確かめる"""
    words = {a: b for a, b in words.items() if not re.search(rf"(?<![A-Za-z]){re.escape(b)}", text, re.I)}
    out = swap(text, words)
    assert swap(out, {b: a for a, b in words.items()}) == text, "元に戻らない"
    return out


def build(name):
    p, fix, target, need, where = ITEMS[name]
    show = lambda rev, f: git(p, "show", f"{rev}:{f}")
    count = lambda d: sum(t.count("\n") for t in d.values())
    small = {f: show(fix + "^", f) for f in target + need}
    large = dict(small)
    for w in where:
        pool = [f for f in git(p, "ls-tree", "-r", "--name-only", fix + "^", *(["--", w] if w else [])).splitlines() if f.endswith(".c") and f.count("/") == w.count("/") and f not in large]
        for f in sorted(pool, key=lambda f: sha(name + "|" + f)):
            t = show(fix + "^", f)
            if t.count("\n") >= 100 and count(large) + t.count("\n") <= LIMIT:
                large[f] = t
    note = []
    # 大きい範囲が、小さい範囲と1割も違わない題材は、L を送らない
    scopes = {"M": small} | ({"L": large} if count(large) >= 1.1 * count(small) else {})
    # 名前は、全部のファイルを見て1度だけ決める
    everything = "".join(large.values()) + "".join(show(fix, f) for f in target)
    words = {a: b for a, b in WORDS[p].items() if not re.search(rf"(?<![A-Za-z]){re.escape(b)}", everything, re.I)}
    for s, files in scopes.items():
        order = sorted(files, key=lambda f: sha(name + "|order|" + f))
        for v, rev in (("bug", fix + "^"), ("fixed", fix)):
            if (s, v) == ("L", "fixed"):
                continue
            body = "".join(f"\n===== {f} =====\n{show(rev, f) if f in target else files[f]}" for f in order)
            text = ASK + rename(body.encode("utf-8", "surrogateescape").decode("utf-8", "replace"), words)
            (HERE / "prompts" / f"{name}.{s}.{v}.txt").write_text(text)
            print(f"{sha(text)}  {name}.{s}.{v}.txt")
        note.append(f"{s} {count(files)}行 {len(files)}ファイル {len(text.encode()):,}バイト")
    print(f"{name}: " + " / ".join(note) + f"　替えた語 {len(words)}", file=sys.stderr)


if __name__ == "__main__":
    for n in ITEMS:
        build(n)
