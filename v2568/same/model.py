"""「棚の札」の模型と、試す入力。答えは要求の文だけから書いた（素朴な辞書と文字列）。"""
import random


def run(stage, data, cap):
    """(返す数, 出力)"""
    w = 4 if stage >= 2 else 2
    shelf, i, code = {}, 0, 0
    while i < len(data):
        size = int.from_bytes(data[i + 1:i + 1 + w], "big")
        if len(data) - i < 1 + w or len(data) - i - 1 - w < size or data[i:i + 1] not in (b"A", b"D"):
            code = 1
            break
        text = data[i + 1 + w:i + 1 + w + size]
        if data[i:i + 1] == b"A":
            shelf[text] = shelf.get(text, 0) + 1
        elif stage >= 4 and text.endswith(b"*"):
            shelf = {t: n for t, n in shelf.items() if not t.startswith(text[:-1])}
        else:
            shelf.pop(text, None)
        i += 1 + w + size
    if code and stage < 3:
        return code, b""
    out = b"".join(len(t).to_bytes(w, "big") + (n.to_bytes(4, "big") if stage >= 1 else b"") + t for t, n in shelf.items())
    return (2, b"") if len(out) > cap else (code, out)


def allowed(stage, data, cap):
    """要求が許す入力か：命令は10万個まで"""
    w, i, n = 4 if stage >= 2 else 2, 0, 0
    while i < len(data) and n <= 100000:
        i, n = i + 1 + w + int.from_bytes(data[i + 1:i + 1 + w], "big"), n + 1
    return n <= 100000


def line(stage, kind, text):
    return kind + len(text).to_bytes(4 if stage >= 2 else 2, "big") + text


def public(stage):
    """渡す例：(名前, 入力)"""
    c = lambda *a: b"".join(line(stage, k, t) for k, t in a)
    yield "empty", b""
    yield "two", c((b"A", b"red"), (b"A", b"blue"))
    yield "again", c((b"A", b"red"), (b"A", b"blue"), (b"A", b"red"))
    yield "away", c((b"A", b"red"), (b"A", b"blue"), (b"D", b"red"), (b"D", b"green"))
    yield "bad kind", c((b"A", b"red")) + b"X" + c((b"A", b"blue"))
    if stage >= 4:
        yield "many", c((b"A", b"red"), (b"A", b"reed"), (b"A", b"blue"), (b"D", b"re*"))


def hidden(stage, seed, n):
    """隠した試験：(名前, 入力)。手で書いた物、続けて乱数"""
    c = lambda *a: b"".join(line(stage, k, t) for k, t in a)
    A, D = b"A", b"D"
    yield "empty tag", c((A, b""), (A, b"x"), (A, b""))
    yield "put back", c((A, b"a"), (A, b"b"), (D, b"a"), (A, b"a"))
    yield "put back with count", c((A, b"a"), (A, b"a"), (D, b"a"), (A, b"a"))
    yield "cut head", c((A, b"a")) + b"A\0"
    yield "cut text", c((A, b"a"), (A, b"bcd"))[:-1]
    yield "only a kind", b"A"
    yield "zero bytes", c((A, b"\0"), (A, b"\0\0"), (D, b"\0"))
    yield "high bytes", c((A, b"\xff" * 300), (A, b"\x80"), (A, b"\xff" * 300))
    yield "long", c((A, b"q" * 65535), (A, b"q" * 65534), (D, b"q" * 65535))
    yield "star tag", c((A, b"a*"), (A, b"ab"), (D, b"a*"))
    yield "star all", c((A, b"a"), (A, b""), (D, b"*"), (A, b"a"))
    yield "star longer than the tag", c((A, b"a"), (D, b"abcdefgh*"))
    yield "last tag short, star", c((D, b"abcdefgh*"), (A, b"abc")) + c((D, b"abcd*"))
    head = b"aD" + (b"\0\0\0\7" if stage >= 2 else b"\0\5")  # 札の後ろに続く入力のバイトまで比べると、合ってしまう
    yield "star, compared past the tag", c((A, b"a"), (D, head + b"*"))
    yield "count over a byte", c(*[(A, b"z")] * 300)
    if stage >= 2:
        yield "very long", c((A, b"p" * 200000), (A, b"r"))
        yield "huge size", b"A\xff\xff\xff\xffabc"
    yield from randoms(stage, seed, n)


def randoms(stage, seed, n):
    """乱数の入力。名前から、隠した試験の中身は分からない（関門でも使う）"""
    c = lambda *a: b"".join(line(stage, k, t) for k, t in a)
    A, D = b"A", b"D"
    r = random.Random(f"shelf {stage} {seed}")
    for k in range(n):
        words = [bytes(r.choice(b"ab*\0") for _ in range(r.choice((0, 1, 1, 2, 3, 9)))) for _ in range(r.randint(1, 8))]
        b = c(*[(r.choice((A, A, D)), r.choice(words)) for _ in range(r.choice((1, 3, 8, 30, 200)))])
        p = r.random()
        if p < .15:
            b = b[:r.randint(0, len(b))]
        elif p < .3:
            x = bytearray(b); x[r.randrange(len(x))] = r.randrange(256); b = bytes(x)
        yield "random", b


def large(stage):
    """計算量の確認と、速さの測定：(名前, 小さい入力, 10倍の入力)"""
    r = random.Random(f"shelf large {stage}")
    def mix(n):
        return b"".join(line(stage, r.choice((b"A", b"A", b"A", b"D")), b"tag-%d" % r.randrange(n)) for _ in range(n))
    def flip(n):
        return b"".join(line(stage, b"AD"[i % 2:i % 2 + 1], b"same") for i in range(n))
    for name, f in ("mix", mix), ("flip", flip):
        yield name, f(10000), f(100000)
