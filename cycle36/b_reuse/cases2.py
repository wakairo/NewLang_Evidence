#!/usr/bin/env python3
"""cases.py (d9182cb1…, kept as it is) with what C ruled after the first results were seen (#2677, 8304209203 and 8304214160). usage: as cases.py.
No answer is another one. Two questions got the evidence that their answer goes by, and are marked `mended`. What they asked before is asked
too, with the answer that is right for it: two more questions. Some reasons say more (from M)."""
import os, sys
import cases as X
K, R, U = X.K, X.R, X.U; MENDED = " (mended)"
def row(case, q, had, **new):
    i = [i for i, r in enumerate(X.ROWS) if r[:3] == (case, q, had)]; assert len(i) == 1, (case, q); c, q, e, a, w = X.ROWS[i[0]]; X.ROWS[i[0]] = (c, new.get("q", q), new.get("e", e), a, new.get("w", w)); return i[0]
def ask(case, **new):
    i = [i for i, r in enumerate(X.ASKS) if r[0] == case]; assert len(i) == 1, case; c, rec, body, q, a, w = X.ASKS[i[0]]; X.ASKS[i[0]] = (new.get("c", c), new.get("rec", rec), body, q + new.get("mark", ""), a, new.get("w", w)); return rec
i = row("A3", "grow/promise", "", e=X.ROOMS + MENDED, w="another body, and it is told what `n` means now")
X.ROWS.insert(i, ("A3", "grow/promise", X.NO, U, "nobody has told what `n` means now, and without that the body does not say whether the size stays"))
named = dict(X.size["covers"], Exchange=X.OLD["Change"]); old = ask("C5", rec=dict(X.size, covers=named), mark=MENDED, w="the kinds (by the words that this record uses), the targets and the ways are complete, so an empty list means none (§13.5b)"); ask("C8", rec=dict(X.size, covers=named))
X.ASKS.insert([a[0] for a in X.ASKS].index("C5"), ("C5a", old, False, "does it change or end something of t?", U, "today an exchange is told as `Exchange` and not as `Change`, and the record does not say that it is complete for that word"))
for q in ("raw/promise", "same_size/promise"): row("A1", q, "", w="all functions of the unit are the same but for this name, and none that writes the type is new")
row("A3", "same_size/promise", X.YES, w="it is shown again that `grow` leaves the size as it was, and that `size` tells the size")
for c in ("B1", "B2", "B5"): row(c, "next/safe", "", w="the assert is run. That `level` breaks no memory is still what the author of the declaration answers for (§31.2), and stays with the conclusion")
for c in ("C10", "C11"): ask(c, w=[a for a in X.ASKS if a[0] == c][0][5] + ". (`Memory` is here what is held at the exit, and in C9 that it is got at all)")
if __name__ == "__main__":
    if sys.argv[1] == "--check": sys.exit(X.check(os.path.abspath(sys.argv[2])))
    if sys.argv[1] == "--table":
        say = {K: "維持", R: "再検査", U: "情報不足"}
        for c, q, a, w in X.rows(): print(f"| {c} | {q} | {say[a]} | {w} |")
    if sys.argv[1] == "--judge":
        for w in X.judge({tuple(l.rstrip("\n").split("\t")[:2]): l.rstrip("\n").split("\t")[2] for l in open(sys.argv[2])}): print(*w, sep="\t")
    if sys.argv[1] == "--single":
        for x in (K, R, U): print("always", x); X.judge({(c, q): x for c, q, _, _ in X.rows()})
