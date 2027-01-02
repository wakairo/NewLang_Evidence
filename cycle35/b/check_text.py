"""A small reader of the raw text, for the checks only."""
import re
bare = lambda t: re.sub(r"//[^\n]*", lambda m: " " * len(m[0]), t)
def functions(t):
    """name: (start, body start, end)"""
    b = bare(t); F = {}
    for m in re.finditer(r"\bfn\s+(\w+)\s*\(", b):
        i = m.end(); d = 1
        while d: d += {"(": 1, ")": -1}.get(b[i], 0); i += 1
        j = re.compile(r"[{;]").search(b, i).start()
        if b[j] == ";": F[m[1]] = (m.start(), j, j + 1); continue
        k = j + 1; d = 1
        while d: d += {"{": 1, "}": -1}.get(b[k], 0); k += 1
        F[m[1]] = (m.start(), j, k)
    return F
