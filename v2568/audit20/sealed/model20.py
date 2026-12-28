"""8つの変更の模型。答えは requests.py の文から書いた。6と4の、頼む文に無い所は expect に書いた決まり"""
import random
TOP = 4294967295

def run(k, d, cap, limit=None):
    shelf, i, last = {}, 0, None
    if limit is not None: cap = min(cap, limit)
    while i < len(d):
        kind = d[i:i + 1]
        if k == 7 and kind == b"B":
            if len(d) - i < 2: return 1, b""
            shelf[d[i + 1:i + 2]] = shelf.get(d[i + 1:i + 2], 0) + 1; i += 2; continue
        x = 1 if k == 1 and kind == b"P" else 0
        if len(d) - i < 3 + x: return 1, b""
        size = int.from_bytes(d[i + 1:i + 3], "big")
        if len(d) - i < 3 + x + size: return 1, b""
        t = d[i + 3 + x:i + 3 + x + size]; more = d[i + 3] + 1 if x else 1
        if k == 5 and kind == b"R":
            if last is None: return 1, b""
        else: last = (kind, t)
        kk, t = last if k == 5 else (kind, t)
        if kk == b"A" or x: shelf[t] = min(shelf.get(t, 0) + more, TOP)
        elif kk == b"D": shelf.pop(t, None)
        elif k == 4 and kk == b"X":
            if t in shelf: shelf[t] = min(shelf[t] * 2, TOP)
        else: return 1, b""
        i += 3 + x + size
    if k == 3 and not shelf: return 4, b""
    out = b""
    for t, n in shelf.items():
        if k == 6 and len(out) > 65535: return 2, b""
        o = len(t).to_bytes(2, "big") + n.to_bytes(4, "big") + (len(out).to_bytes(2, "big") if k == 6 else b"") + t
        out += o
        if len(out) > cap: return 2, b""
    return 0, out

c = lambda K, t: K + len(t).to_bytes(2, "big") + t
def public(k):
    """変更の作者が流した例。どちらの半分でも、答えは合う"""
    A, D = b"A", b"D"
    yield b""; yield c(A, b"red") + c(A, b"blue"); yield c(A, b"red") + c(A, b"blue") + c(A, b"red") + c(D, b"blue"); yield c(A, b"a") + b"?" ; yield c(A, b"abc")[:-1]
    if k == 1: yield b"P\0\3\4red" + c(A, b"red"); yield b"P\0\1\0x"
    if k == 3: yield c(A, b"a") + c(D, b"a")
    if k == 4: yield c(A, b"a") + c(b"X", b"a") * 3 + c(b"X", b"b")
    if k == 5: yield c(A, b"a") + c(b"R", b"again") * 2 + c(D, b"a") + c(b"R", b"")
    if k == 6: yield c(A, b"a") + c(A, b"bcd") + c(A, b"")
    if k == 7: yield b"BaBbBa" + c(A, b"a") + c(D, b"b")

def hidden(k, n=1500):
    """欠陥に届く手書きの物と、乱数"""
    A, D = b"A", b"D"
    if k == 1: yield c(A, b"a") + b"P\0\0"; yield b"P\0\5"; yield b"P\0\0\xff" * 300; yield b"P\0\1\1"
    if k == 4:
        for m in (30, 31, 32, 33, 63, 64, 70): yield c(A, b"a") + c(b"X", b"a") * m; yield c(A, b"a") + c(b"X", b"a") * m + c(A, b"a")
    if k == 5: yield c(b"R", b""); yield c(b"R", b"x") + c(A, b"x"); yield c(b"R", b"y") * 3
    if k == 6: yield b"".join(c(A, bytes([j]) * 9000) for j in range(9)); yield c(A, b"q" * 65535) + c(A, b"z"); yield c(A, b"q" * 65527) + c(A, b"z"); yield c(A, b"q" * 65528) + c(A, b"z")
    if k == 7: yield b"".join(b"B" + bytes([j]) for j in range(256)); yield b"".join(b"B" + bytes([j]) for j in range(8)); yield b"B"
    r = random.Random(f"a20 {k}")
    KS = {1: [A, A, D, b"P"], 4: [A, A, D, b"X", b"X"], 5: [A, A, D, b"R", b"R"], 7: [A, D, b"B", b"B"]}.get(k, [A, A, D])
    for _ in range(n):
        W = [bytes(r.choice(b"ab*\0") for _ in range(r.choice((0, 1, 1, 2, 3, 9)))) for _ in range(r.randint(1, 8))]
        b = b""
        for _ in range(r.choice((1, 3, 8, 30, 200))):
            K, t = r.choice(KS), r.choice(W)
            b += b"B" + bytes([r.randrange(256)]) if K == b"B" else K + len(t).to_bytes(2, "big") + bytes([r.randrange(256)]) + t if K == b"P" else c(K, t)
        p = r.random()
        if p < .15: b = b[:r.randint(0, len(b))]
        elif p < .3: x = bytearray(b); x[r.randrange(len(x))] = r.randrange(256); b = bytes(x)
        yield b
