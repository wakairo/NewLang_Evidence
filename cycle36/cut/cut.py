#!/usr/bin/env python3
"""A copy of a refused program that stops where the compiler refuses it (#2704, prototype C).
usage: cut.py NEWLANGC SOURCE.nl OUT.nl      also writes OUT.json; exit 0 if the compiler takes the copy, 3 if it cannot be cut

The copy differs from the source by stops alone. A stop is `refused_K(); loop () { continue(); }`: a call that never comes back.
  path        put before the statement that holds the refused place: no run of the copy goes past it
  condition   `if (C) { unit } else { stop };` with the condition C that the compiler itself asks for: the runs where C holds go on
So a run of the copy is a run of the source, as far as the copy goes. What is shown of the copy for all runs is shown of the source for
every run that meets no stop, and for the others up to the stop. Whether a stop can be met has to be asked: a refusal is not yet an error.
Only refusals about the state at run time are cut. A program with a wrong name, type or grammar has no runs to speak of."""
import json, os, re, subprocess, sys, tempfile
STATE = re.compile(r"""-PRECISION$|-BOUNDS$|-UNDERFLOW$|-OVERFLOW$|-NONZERO$|DIVISION-ZERO$|DIVISOR-ZERO$|REMAINDER-ZERO$|ARITHMETIC-RANGE$|CONVERSION-RANGE$|^P5-SCOPE-OBLIGATION$|USE-AFTER-CONSUME$
    |STALE-|REF-CONFLICT$|OCCURRENCE-CONFLICT$|DOMAIN-MISMATCH$|ALLOCATION-MISMATCH$|CALL-DOMAIN$|CALL-BACKING$|EXIT-DEPENDENCY$|AVAILABILITY-JOIN$|STORAGE-|-LIVE-|CONSUMED""", re.X)
WORD = re.compile(r"//[^\n]*|\s+|[A-Za-z_]\w*|\d\w*|&&|\|\||=>|->|::|[<>=!]=|<<|>>|.", re.S)
class Source:
    def __init__(s, text):
        s.text = text; s.words = [(m.start(), m[0]) for m in WORD.finditer(text) if not m[0].isspace() and not m[0].startswith("//")]; s.open = {}; stack = []
        for i, (_, x) in enumerate(s.words):
            if x in "({[": stack.append(i)
            elif x in ")}]" and stack: s.open[i] = stack.pop()
    def starts(s, at):
        """Where a statement that holds this place, or a block around it, begins; the nearest first."""
        i = max((j for j, w in enumerate(s.words) if w[0] <= at), default=0); out = []
        if s.words[i][1] in ";}" and i: i -= 1                                  # the end of a statement or block: what came last
        j = i
        while j > 0:
            x = s.words[j - 1][1]
            if x in ";{" or x == "|" or x == "}" and s.ends(j - 1): out.append(s.words[j][0])
            if x == "{" and s.words[j - 2][1] in (")", "{", ";", "=", "=>", "else", "|") or x not in ")}]": j -= 1
            else: j = s.open.get(j - 1, j - 1)
        return list(dict.fromkeys(out))
    def ends(s, i): return False
def compile_(cc, text):
    """None if it is taken, else (offset, code, message, notes, kind)."""
    d = tempfile.mkdtemp(); p = d + "/copy.nl"; open(p, "w").write(text)
    r = subprocess.run([cc, "--check", p], capture_output=True, text=True); os.remove(p); os.rmdir(d)
    if r.returncode == 0: return None
    m = re.search(r":(\d+):(\d+)-\d+:\d+: error\((\w+)\)\[([\w-]+)\]: (.*)", r.stderr)
    if not m: return (0, "?", r.stderr[:200], [], "?")
    L = text.encode().split(b"\n"); at = len(b"\n".join(L[:int(m[1]) - 1]).decode()) + (int(m[1]) > 1) + len(L[int(m[1]) - 1][:int(m[2]) - 1].decode())
    return at, m[4], m[5], re.findall(r"^note: (.*)", r.stderr, re.M), m[3]
def make(text, stops):
    """The copy, and for each place in it the place in the source (None inside a stop)."""
    out, last = "", 0; back = []
    for n, (at, condition, *_) in sorted(enumerate(stops, 1), key=lambda x: (x[1][0], x[0])):
        out += text[last:at]; back += range(last, at); last = at
        stop = f"refused_{n}(); loop () {{ continue(); }}"; new = (f"if ({condition}) {{ unit }} else {{ {stop} }}; " if condition else stop + "; ") ; out += new; back += [None] * len(new)
    out += text[last:]; back += range(last, len(text)); tail = "".join(f"unchecked extern(c) fn refused_{n}() -> unit;\n" for n in range(1, len(stops) + 1))
    return out + "\n" + tail, back + [None] * (len(tail) + 1)
def line(text, at): return f"{text.count(chr(10), 0, at) + 1}:{len(text[text.rfind(chr(10), 0, at) + 1:at].encode()) + 1}"
def cut(cc, text, most=12):
    """(copy, stops, why it could not be cut or None)"""
    s = Source(text); stops = []; copy = text; r = compile_(cc, text); back = list(range(len(text) + 1))
    if "refused_" in text: return text, [], "the source uses the name of the stops"
    while r and len(stops) < most:
        at, code, message, notes, kind = r; place = back[at] if at < len(back) else None
        if place is None: return copy, stops, f"refused inside a stop: {code}"
        if not STATE.search(code): return copy, stops, f"{line(text, place)} {code}: no runs to speak of"
        wanted = next((m[1] for x in notes if (m := re.search(r"write before this statement: assert\((.*)\);$", x))), None); found = None
        for condition in ([wanted] if wanted else []) + [None]:
            for where in s.starts(place):
                t, b = make(text, stops + [(where, condition)]); q = compile_(cc, t)
                if q is None or q[0] < len(b) and b[q[0]] is not None and (b[q[0]], q[1]) != (place, code) and (b[q[0]] > where or STATE.search(q[1]) and b[q[0]] < where): found = (where, condition, t, b, q); break
            if found: break
        if not found: return copy, stops, f"{line(text, place)} {code}: no place for a stop"
        where, condition, copy, back, r = found; stops.append((where, condition, place, code, message))
    return copy, stops, "too many" if r else None
if __name__ == "__main__":
    cc, source, out = sys.argv[1:]; text = open(source).read(); copy, stops, why = cut(cc, text); open(out, "w").write(copy)
    json.dump(dict(cut=why is None, why=why, stops=[dict(stop=n, before=line(text, w), condition=c, refused=line(text, p), code=k, message=m) for n, (w, c, p, k, m) in enumerate(stops, 1)]), open(out + ".json", "w"), indent=1)
    print(open(out + ".json").read()); sys.exit(0 if why is None else 3)
