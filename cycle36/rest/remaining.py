#!/usr/bin/env python3
"""What is left to do where a program is refused (#2677, a trial). usage:
  remaining.py NEWLANGC SOURCE.nl [--contracts check|assume] [--record ASSURANCE.py] [--json]
  remaining.py --next DIFF.json     what to do next for each state of the record (the JSON of `assurance.py diff`)
The verdict is that of the compiler on the source as it is, and so is the exit status. All else was tried on copies: a fact is told as known only
if the compiler takes a copy that needs it there. Nothing of the copies is a proof of the program, and no C is made of them."""
import argparse, json, os, re, subprocess, sys, tempfile, time
TYPES = {f"{s}{b}": ((0, 2**b - 1) if s == "u" else (-2**(b - 1), 2**(b - 1) - 1)) for s in "ui" for b in (8, 16, 32, 64)} | {"usize": (0, 2**64 - 1), "isize": (-2**63, 2**63 - 1)}
WORD = re.compile(r"//[^\n]*|\s+|[A-Za-z_]\w*|\d\w*|<<%?|>>|&&|\|\||=>|::|->|==|!=|<=|>=|[-+*]%|.", re.S)
KEYS = set("if else let match return break continue loop assert true false unit fn struct sum in".split())
def words(t): return [(m.start(), m[0]) for m in WORD.finditer(t) if not m[0].isspace() and not m[0].startswith("//")]
def is_name(x): return bool(re.match(r"[A-Za-z_]\w*$", x)) and x not in KEYS and x not in TYPES and x != "_"

class Late(Exception): pass
class Source:
    def __init__(s, cc, text, contracts, seconds=20):
        s.until = time.time() + seconds; s.cc, s.text, s.contracts, s.runs, s.pures = cc, text, contracts, 0, {}; s.dir = tempfile.mkdtemp(); s.w = words(text); s.memo = {}
        s.lines = [0] + [m.end() for m in re.finditer("\n", text)]; s.f = {}; w = s.w; s.close = {}; stack = []
        for i, (_, x) in enumerate(w):
            if x in "({": stack.append(i)
            elif x in ")}" and stack: s.close[stack.pop()] = i
        for i, (at, x) in enumerate(w):
            if x == "fn" and i + 2 < len(w) and w[i + 2][1] == "(" and i + 2 in s.close:
                end = s.close[i + 2]; body = next((j for j in range(end, len(w)) if w[j][1] in "{;"), len(w) - 1); c = w[body][1] == ";"
                names = [w[j][1] for j in range(i + 3, end) if w[j + 1][1] == ":" and w[j - 1][1] in ("(", ",", "nonnull")]
                s.f[w[i + 1][1]] = dict(at=at, parameters=names, body=body, end=body if c else s.close.get(body, len(w) - 1), foreign=c)
    def at(s, byte): n = max(i for i, l in enumerate(s.lines) if l <= byte); return f"{n + 1}:{len(s.text[s.lines[n]:byte].encode()) + 1}"
    def made(s, edits):
        """The copy with (start, end, new) put in, and a way back from a place in it."""
        out, back, last = [], [], 0; size = 0
        for a, b, new in sorted(edits, key=lambda e: (e[0], e[1])):
            out += [s.text[last:a], new]; back += [(size, last, True), (size + a - last, a, False)]; size += a - last + len(new); last = max(last, b)
        out.append(s.text[last:]); back.append((size, last, True)); return "".join(out), back
    def check(s, edits):
        """None if the copy is taken, else the first refusal: (place in the source, place in the copy, is it inside what was put in, code, message, notes)."""
        text, back = s.made(edits)
        if text in s.memo: return s.memo[text]
        p = s.dir + "/copy.nl"; open(p, "w").write(text); s.runs += 1
        if time.time() > s.until: raise Late
        r = subprocess.run([s.cc, "--contracts=" + s.contracts, "--check", p], capture_output=True, text=True); out = None
        if r.returncode:
            L = r.stderr.replace(p + ":", "").splitlines(); m = re.match(r"(\d+):(\d+)-(\d+):(\d+): error\((\w+)\)\[([\w-]+)\]: (.*)", L[0]) if L else None
            if not m: out = (0, 0, False, "?", r.stderr[:200], [], "?", r.returncode)
            else:
                start = [0] + [q.end() for q in re.finditer("\n", text)][:]; line = lambda l, c: start[l - 1] + len(text[start[l - 1]:].encode()[:c - 1].decode(errors="ignore")); q = line(int(m[1]), int(m[2])); z = line(int(m[3]), int(m[4]))
                a, o, own = [b for b in back if b[0] <= q][-1]; out = (o + (q - a if own else 0), q, not own, m[6], m[7], [l[6:] for l in L[1:] if l.startswith("note: ")], m[5], r.returncode, text[q:z])
        s.memo[text] = out; return out
    def function(s, byte): return next((n for n, d in s.f.items() if d["at"] <= byte <= s.w[d["end"]][0]), None)
    def before(s, byte):
        """Places before byte where a statement can begin, the nearest first."""
        i = max(j for j, (a, _) in enumerate(s.w) if a <= byte); f = s.f[s.function(byte)]; out = []; j = i
        opens = {b: a for a, b in s.close.items()}
        while j > f["body"] and len(out) < 6:
            x = s.w[j - 1][1]
            if x in (";", "{", "}") or x == "|": out.append(s.w[j][0])
            j = opens[j - 1] if x in ")}" and j - 1 in opens else j - 1
        return out

    def pure(s, n):
        """Whether a call of n is the same value wherever it stands: it gets and gives numbers only, and calls nothing else than such."""
        if n not in s.f or s.f[n]["foreign"]: return False
        if n not in s.pures:
            d = s.f[n]; a = next(i for i, x in enumerate(s.w) if x[0] == d["at"]); s.pures[n] = True; head = [s.w[i][1] for i in range(a + 2, d["body"])]; body = [s.w[i][1] for i in range(d["body"], d["end"])]
            s.pures[n] = all(x in TYPES or x == "bool" for i, x in enumerate(head) if is_name(x) and x not in d["parameters"] or x in TYPES) and all(s.pure(x) for x in body if x in s.f)
        return s.pures[n]
    def stable(s, fn, text):
        """Whether the text means the same value at every place of fn where its names mean the same. What reads memory does not."""
        W = [x for _, x in words(text)]; d = s.f[fn]; spans = {s.w[i][1] for i in range(d["body"]) if s.w[i][0] > d["at"] and s.w[i + 1][1] == ":" and s.w[i + 2][1] == "span"}; lent = {s.w[i + 2][1] for i in range(d["body"], d["end"] - 1) if s.w[i][1].startswith("loan_")}
        for i, x in enumerate(W):
            after = W[i + 1] if i + 1 < len(W) else ""
            if x in lent or x in ("loop", "match", "let", "|", "=", "@"): return False
            if after == "(" and is_name(x) and not s.pure(x) and not (x == "len" and x not in s.f and W[i + 2] in spans and W[i + 3] == ")"): return False
        return True
    def writes(s, where, op):
        """Whether anything that could write, or could give another value the next time, is called from this place on until the operation at op has
        its operands. A call around the operation comes after it, and so does all that stands behind its last operand."""
        i = next(j for j, (a, _) in enumerate(s.w) if a >= where); o = z = next(j for j, (a, _) in enumerate(s.w) if a >= op); k = 0
        if s.w[o + 1][1] == "(": z = s.close[o + 1] + 1
        else:
            while z < len(s.w) and k >= 0 and (k or s.w[z][1] not in (",", ";")): k += (s.w[z][1] in "({") - (s.w[z][1] in ")}"); z += 1
        while i < z and i + 1 < len(s.w):
            x = s.w[i][1]
            if x == "loop": return True
            if i != o and s.w[i + 1][1] == "(" and i < o < s.close[i + 1]: i += 1; continue
            if s.w[i + 1][1] == "(" and is_name(x) and (x in s.f or x not in ("read", "len", "array_span", "element", "subspan", "loan_read", "ref_from_ptr")) and not s.pure(x): return True
            i += 1
        return False

TRY = "let z_try = u8(1) / {{ if ({}) {{ u8(1) }} else {{ u8(0) }} }}; "            # taken only where the condition is proved
def provable(s, edits, where, first, condition):
    """Whether the compiler proves the condition at the place, if the edits are taken as given. None if the question does not fit there."""
    first, condition = (re.sub(r"\bz(\d+)_", r"zt\1_", x) for x in (first, condition)); return asked(s, [(where, where, first + TRY.format(condition))] + edits)     # it comes before all that is taken as given there
def asked(s, E):
    """What a copy with one question in it says: True if it is taken, False if it is refused just for the question, None for any other refusal."""
    r = s.check(E)
    return True if r is None else False if r[2] and r[3] == "INTEGER-ARITHMETIC-PRECISION" and r[8] == "/" and s.made(E)[0][:r[1]].endswith("let z_try = u8(1) ") else None

def find(s, F):
    """Takes one missing condition after the other as given, until the copy is taken. Fills F with the failures and returns the last refusal or None."""
    while True:
        r = s.check([e for f in F for e in f["edits"]])
        if r is None or len(F) == 20: return r
        text = next((n.split("write before this statement: ", 1)[1] for n in r[5] if "write before this statement: " in n), None)
        if not text or r[2] or s.function(r[0]) is None: return r if text or r[6] != "precision" else r[:6] + ("none", *r[7:])
        text = text.replace(" and use the new name here", "").replace(" (or a wider bound that is enough)", ""); k = len(F) + 1; parts = re.findall(r"let (part\d*) = (.*?); (?=let part|assert)", text)
        first = ""; asserts = re.findall(r"assert\((.*?)\);(?= assert|$)", text); swap = []
        for name, e in parts: new = f"z{k}_{name}"; first += f"let {new} = {e}; "; asserts = [re.sub(rf"\b{name}\b", new, a) for a in asserts]; swap.append((new, e))
        found = None
        moves = [e for _, e in swap if not s.stable(s.function(r[0]), e)] or [a for a in asserts if not s.stable(s.function(r[0]), a)]; order = False
        for where in s.before(r[0]):
            if moves and s.writes(where, r[0]):                           # before the statement it would be read at another time: it has to stay where it is
                order = True
                if len(swap) != 1 or not s.stable(s.function(r[0]), asserts[0]) or len(asserts) != 1: break
                new, e = swap[0]; t = [x for _, x in words(e)]; c = [i for i in range(len(s.w) - len(t) + 1) if s.w[i][0] >= where and [x for _, x in s.w[i:i + len(t)]] == t]
                for i in sorted(c, key=lambda i: abs(s.w[i][0] - r[0]))[:2]:
                    a, b = s.w[i][0], s.w[i + len(t) - 1][0] + len(t[-1]); E = [(a, b, f"{{ {first}assert({asserts[0]}); {new} }}")]; n = s.check([e for f in F for e in f["edits"]] + E)
                    if n is None or (n[0], n[3]) != (r[0], r[3]) and not (n[2] and n[0] == a): found = (a, E); break
                break
            if any(bound(s, s.function(r[0]), n, where) != bound(s, s.function(r[0]), n, r[0]) for x in [a for a in asserts] + [e for _, e in swap] for n in names(s, x) if n not in dict(swap)): break       # a name means another value there
            E = [(where, where, first + "".join(f"assert({a}); " for a in asserts))]; lost, twice = False, len({e for _, e in swap}) < len(swap)            # the same words on both sides: the first name is the left one
            for new, e in swap:                                     # the use that is nearest to the refused place
                t = [x for _, x in words(e)]; c = [i for i in range(len(s.w) - len(t) + 1) if s.w[i][0] >= where and [x for _, x in s.w[i:i + len(t)]] == t]
                if not c: lost = True; break
                i = min(c, key=lambda i: (twice and new == swap[0][0] and s.w[i][0] > r[0], abs(s.w[i][0] - r[0]))); E.append((s.w[i][0], s.w[i + len(t) - 1][0] + len(t[-1]), new))
            if lost: continue
            n = s.check([e for f in F for e in f["edits"]] + E)
            if n is None or (n[0], n[3]) != (r[0], r[3]) and not (n[2] and n[0] == where): found = (where, E); break
        if not found:                                               # a condition that can never hold is no missing proof
            given = [e for f in F for e in f["edits"]]; no = " || ".join(f"!{{ {a} }}" for a in asserts)
            if order: return r[:6] + ("order", *r[7:])
            if any(provable(s, given, q, first, no) for q in s.before(r[0])[:3]): r = r[:5] + (r[5] + ["never"], "never", *r[7:])
            return r
        F.append(dict(function=s.function(r[0]), byte=r[0], at=s.at(r[0]), code=r[3], operation=r[8], message=r[4], needed=next((re.split("; compare|; ", n.split("needed here: ", 1)[1])[0] for n in r[5] if "needed here: " in n), r[4]),
                      where=found[0], inplace=order, edits=found[1], first=first, asserts=asserts, swap=dict(swap)))

def sides(c):
    """(left, comparison, right) of a condition at its outer level."""
    w = words(c); k = 0
    for i, (a, x) in enumerate(w):
        k += (x in "({") - (x in ")}")
        if not k and x in ("<", "<=", ">", ">=", "==", "!="): return c[:a].strip(), x, c[a + len(x):].strip()
    return c, None, None
def names(s, e): w = words(e); return list(dict.fromkeys(x for i, (_, x) in enumerate(w) if is_name(x) and (i == 0 or w[i - 1][1] != "@") and not (i + 1 < len(w) and w[i + 1][1] == "(")))
def plain(f, t):
    for new, e in f["swap"].items(): t = re.sub(rf"\b{new}\b", lambda m: e, t)
    return t

def said(f, t):
    """The same for the reader. A value that is read where it is used keeps a name of its own: read again it may be another one."""
    return re.sub(r"\bz\d+_(part\d*)\b", r"\1", t) if f["inplace"] else plain(f, t)

def known(s, F, f):
    """What the compiler can prove at the place, of the values that the condition speaks of."""
    given = [e for g in F for e in g["edits"]]; out = []; mess = f["inplace"] or s.writes(f["where"], f["byte"])
    def ask(c):
        """The copy has the missing condition after the question, so it cannot help to answer it. What could be another value by then is not asked."""
        if mess and not s.stable(f["function"], c): return None
        if not f["inplace"]: return provable(s, given, f["where"], f["first"], c)
        (a, b, new), = f["edits"]; k = new.index("assert("); return asked(s, [(a, b, new[:k] + TRY.format(c) + new[k:]) if x is f["edits"][0] else x for x in given])
    def bounds(e):
        t = next((t for t, (lo, hi) in TYPES.items() if ask(f"{e} <= {t}({hi})")), None)
        if not t: return None
        lo, hi = TYPES[t]; a, b = lo, hi
        while a < b:
            m = (a + b) // 2
            if ask(f"{e} <= {t}({m})"): b = m
            else: a = m + 1
        up = a; a, b = lo, hi
        if lo == 0:
            while a < b:
                m = (a + b + 1) // 2
                if ask(f"{t}({m}) <= {e}"): a = m
                else: b = m - 1
        f.setdefault("low", {})[e] = f"{t}({a})"
        if up == a: out.append(f"{e} == {t}({a})")
        else: out.extend([f"{e} <= {t}({up})"] * (up != hi) + [f"{t}({a}) <= {e}"] * (a != lo))
        return t
    seen = []
    for c in f["asserts"]:
        l, op, r = sides(c); E = [x for x in (l, r) if x and names(s, x)]
        inner = [m[1] for x in E for m in [re.match(r"(?:%s)\((.*)\)$" % "|".join(TYPES), plain(f, x))] if m and sides("(" + m[1] + ")")[1] is None and balanced(m[1])]      # what is converted says more than the converted
        for e in [x for x in E if not any(plain(f, x).endswith(f"({i})") for i in inner)] + inner + [n for x in E for n in names(s, plain(f, x))] + around(s, f)[0]:
            if e not in seen: seen.append(e); bounds(e)
        if len(E) == 2: out += [next((g for g in (f"{l} == {r}", f"{l} < {r}", f"{l} <= {r}", f"{r} < {l}", f"{r} <= {l}") if ask(g)), None)]
        out += [g for n in names(s, plain(f, c)) for m in ("len(" + x + ")" for x in s.f[f["function"]]["parameters"]) if m not in (l, r) or n not in (l, r) for g in (f"{n} < {m}",) if ask(g)]
    out += [c for c in around(s, f)[1] if ask(c)]
    return list(dict.fromkeys(said(f, x) for x in out if x))

def balanced(t):
    k = 0
    for _, x in words(t):
        k += (x in "({") - (x in ")}")
        if k < 0: return False
    return not k
def around(s, f):
    """The variables of the loops around the place, and the conditions of the arms that it is in."""
    w, d, L, C = s.w, s.f[f["function"]], [], []; i = lambda b: next(j for j in range(len(w)) if w[j][0] >= b); at = i(f["where"])
    for j in range(d["body"], at):
        if w[j][1] == "loop" and j + 1 in s.close: b = s.close[j + 1] + 1; L += [w[q][1] for q in range(j + 2, b) if w[q + 1][1] == "=" and w[q - 1][1] in "(,"] if b < at <= s.close[b] else []
        if w[j][1] == "if" and j + 1 in s.close:
            a = s.close[j + 1] + 1; c = text_of(s, j + 2, a - 1)
            if a < at <= s.close[a]: C.append(c)
            elif s.close[a] < at and w[s.close[a] + 1][1] == "else" and at <= s.close.get(s.close[a] + 2, 0): C.append("!{ " + c + " }")
    return L, C

def text_of(s, i, j): return s.text[s.w[i][0]:s.w[j - 1][0] + len(s.w[j - 1][1])] if j > i else ""
def bound(s, fn, name, byte):
    """The place that gives the name its meaning at byte: (kind, token). Kinds: let, loop, memory, pattern (an arm or a let that takes a value apart), parameter, None."""
    d = s.f[fn]; w = s.w; i = max(j for j, (a, _) in enumerate(w) if a <= byte); up = []                                     # the blocks around byte
    for a, b in s.close.items():
        if a < i < b or a < i == b: up.append((a, b))
    def until(j, stop):
        k = 0
        while j < len(w) and (k or w[j][1] not in stop) and k >= 0: k += (w[j][1] in "({") - (w[j][1] in ")}"); j += 1
        return j
    def has(a, b):
        """Whether the pattern between the tokens gives this name. A label before ":" inside it gives none."""
        k = 0
        for j in range(a, b):
            k += (w[j][1] in "({") - (w[j][1] in ")}")
            if w[j][1] == name and w[j + 1][1] not in ("(", "{", "::") and w[j - 1][1] != "::" and not (k and w[j + 1][1] == ":"): return True
        return False
    for j in range(i, d["body"], -1):
        x = w[j][1]
        if x not in ("let", "|", "loop", "=>"): continue
        if any(a < j < b and (a, b) not in up for a, b in s.close.items() if w[a][1] == "{"): continue                      # its block has ended
        if x == "let":
            e = until(j + 1, ("=",)); z = until(e + 1, (";",))
            if w[z][0] <= byte and has(j + 1, e): return ("let" if w[j + 1][1] == name else "pattern"), j
        elif x == "loop":
            if w[j + 1][1] == "(" and w[s.close[j + 1] + 1][0] <= byte < w[s.close[s.close[j + 1] + 1]][0] and any(w[q][1] == name and w[q + 1][1] in ("=", ":") and w[q - 1][1] in ("(", ",") for q in range(j + 2, s.close[j + 1])): return "loop", j
        elif x == "|":
            if w[j - 1][1] == name and not (w[j + 1][1] == "{" and s.close[j + 1] < i): return "memory", j
        else:
            # the pattern may have commas and braces of its own, so look on from the head of the match
            m = max((q for q, b in up if w[q][1] == "{" and q < j < b), default=d["body"]); q = m + 1; a = q
            while q < j:
                if w[q][1] in "({" : q = s.close.get(q, q) + 1; continue
                if w[q][1] == "," or w[q][1] == "=>" and w[q + 1][1] == "{": a = q + 1 if w[q][1] == "," else s.close[q + 1] + 1; q = a; continue
                q += 1
            if has(a, j) and i < until(j + 1, (",",)): return "pattern", j
    return ("parameter", -1) if name in d["parameters"] else (None, None)
def origin(s, fn, name, byte, depth=0):
    """Where the value of a local comes from, by the text: (where, whose, place in the source, tokens of its definition)."""
    w = s.w; kind, j = bound(s, fn, name, byte)
    if kind == "let":
        e = j + 2
        while w[e][1] != "=": e += 1
        k, z = 0, e + 1
        while z < len(w) and (k or w[z][1] != ";"): k += (w[z][1] in "({") - (w[z][1] in ")}"); z += 1
        return source(s, fn, e + 1, z, w[j][0], depth, name)
    return (kind, name, s.f[fn]["at"], None) if kind == "parameter" else (kind if kind in ("loop", "memory") else "unknown", name, w[j][0] if kind else byte, None)
def source(s, fn, i, z, byte, depth=0, name=None):
    w = s.w
    if w[i][1] in ("if", "match"): return "join", name or w[i][1], w[i][0], (i, z)
    if w[i][1] == "loop": return "loop", name or "loop", w[i][0], None
    for j in range(i, z):
        x = w[j][1]; call = j + 1 < len(w) and w[j + 1][1] == "("
        if call and x in s.f: return ("C" if s.f[x]["foreign"] else "result"), x, w[j][0], None
        if call and x == "read" and x not in s.f: return "memory", re.sub(r"\s", "", text_of(s, j + 2, s.close[j + 1])), w[j][0], None
        if is_name(x) and not call and depth < 20: return origin(s, fn, x, byte - 1 if byte else w[j][0], depth + 1)
    return "unknown", name, w[i][0], None

def breaks(s, F, f):
    given = [e for g in F for e in g["edits"]]; l, op, r = sides(f["asserts"][0]); e = plain(f, l if names(s, plain(f, l)) or "(" in plain(f, l) and not names(s, plain(f, r or "")) else r or l); t = Source.__new__(Source); ws = words(e)
    hit = next(((n, k) for k, (_, n) in enumerate(ws) if n in s.f or n == "read" or is_name(n) and not (k + 1 < len(ws) and ws[k + 1][1] == "(")), (None, 0)); n = hit[0]; c = f["asserts"][0]
    if n in s.f: where, whose, at, tokens = "C" if s.f[n]["foreign"] else "result", n, s.f[n]["at"], None
    elif n == "read": k = e.index("read(") + 5; where, whose, at, tokens = "memory", re.sub(r"\s", "", next(e[k:z] for z in range(k, len(e) + 1) if e[z:z + 1] in (")", "") and balanced(e[k:z]))), f["byte"], None
    elif n: where, whose, at, tokens = origin(s, f["function"], n, f["where"])
    else: where, whose, at, tokens = "unknown", e, f["byte"], None
    out = dict(where=where, whose=whose, at=s.at(at))
    if where == "join" and tokens and s.w[tokens[0]][1] == "if":    # which arm does not have it
        i = tokens[0]; a = s.close[i + 1] + 1; arms = []; at_let = next((j for j in range(i, max(i - 6, 0), -1) if s.w[j][1] == "let"), None)
        while True:
            b = s.close[a]; arms.append((a, b)); i = b + 1
            if i < tokens[1] and s.w[i][1] == "else": a = i + 1 if s.w[i + 1][1] == "{" else s.close[i + 2] + 1
            else: break
        out["arms"] = []; need = [plain(f, x) for x in f["asserts"] if whose in names(s, plain(f, x))]; l, op, r = sides(need[0]) if need else (None, None, None)       # all that is needed of this value
        out["need"] = " && ".join(need)
        here = lambda a: all(bound(s, f["function"], n, f["where"]) == (("let", at_let) if n == whose else bound(s, f["function"], n, s.w[a + 1][0])) for n in {n for x in f["asserts"] for n in names(s, plain(f, x))})    # a name that was given anew asks of another value
        for a, b in arms:
            q = s.w[a][0]; z = s.w[b][0]; c2 = re.sub(rf"\b{whose}\b", "z_v", " && ".join(need)); ok = None
            for c3 in (c for c in (c2, *([re.sub(rf"\b{whose}\b", "z_v", plain(f, f"{l} {op} {f['low'][r]}"))] if len(need) == 1 and op in ("<", "<=") and r in f.get("low", {}) else [])) if need and here(a) and s.stable(f["function"], c)):        # the other side may be unknown in the arm; then its least value
                r2 = s.check(given + [(q, q, "{ let z_v = "), (z + 1, z + 1, "; " + TRY.format(c3) + "z_v }")]); ok = True if r2 is None else False if r2[2] and r2[3] == "INTEGER-ARITHMETIC-PRECISION" and r2[8] == "/" else None
                if ok is not None: break
            out["arms"].append([s.at(s.w[a][0]), re.sub(r"\s+", " ", text_of(s, a + 1, b)), ok])
    if where == "parameter":
        c1 = [plain(f, x) for x in f["asserts"]]; P = s.f[f["function"]]["parameters"]; used = {n for x in c1 for n in names(s, x)}; out["callers"] = []; here = all(s.stable(f["function"], x) for x in c1) and all(bound(s, f["function"], n, f["where"])[0] == "parameter" for n in used)
        for j in range(len(s.w) - 1):
            g = s.function(s.w[j][0])
            if s.w[j][1] != f["function"] or s.w[j + 1][1] != "(" or s.w[j - 1][1] == "fn" or g is None: continue
            args, k, a, cuts = [], 0, j + 2, []
            for q in range(j + 2, s.close[j + 1] + 1):
                if q == s.close[j + 1] or s.w[q][1] == "," and not k: args.append(text_of(s, a, q)); a = q + 1; cuts.append(q)
                k += (s.w[q][1] in "({") - (s.w[q][1] in ")}")
            ok = None
            if here and len(args) >= len(P):
                ask = " && ".join(re.sub(r"[A-Za-z_]\w*", lambda m: "z_" + m[0] if m[0] in used else m[0], x) for x in c1)
                # the question stands where the call is: after all the arguments that are needed, which keep their order
                last = max(P.index(n) for n in used); w = s.w; at = [w[j][0]] + [w[q][0] for q in cuts[:last + 1]]; E = [(w[j][0], w[j + 1][0] + 1, f"{{ let z_{P[0]} = ")] + [(a, a + 1, f"; let z_{P[i]} = ") for i, a in enumerate(at[1:-1], 1)]
                tail = f"{f['function']}({', '.join('z_' + p for p in P[:last + 1])}"; end = w[cuts[-1]][0]; E += [(at[-1], at[-1] + (last < len(P) - 1), "; " + TRY.format(ask) + tail + (", " if last < len(P) - 1 else ""))] + [(end, end + 1, ") }")]
                ok = asked(s, given + E)
                if ok is None and all(s.stable(g, x) for x in args[:last + 1]):
                    first = "".join(f"let z_{n} = {args[P.index(n)]}; " for n in P if n in used); ok = next((v for v in (provable(s, given, q, first, ask) for q in s.before(w[j][0])[:3]) if v is not None), None) or None
            out["callers"].append([g, s.at(s.w[j][0]), ok])
    return out

WHO = {"branch": "作者が、来た時の動きを決める。意味が変わる", "assert": "実行時に止まる。偽にならない事は、未確認の仕事として残る", "proof": "機械が確かめる。書き方を変えるだけなら、意味が同じ事は別に示す"}
def steps(f):
    b = f["breaks"]; c = " && ".join(said(f, a) for a in f["asserts"]); w = b["whose"]; S = []
    if b["where"] == "result": S.append(("proof", f"{w} の式を、結果が必ず {c} を満たす形にする"))
    if b["where"] == "join":
        bad = [a for a in b.get("arms", []) if a[2] is False]
        if bad: S.append(("proof", "、".join(f"{a[0]} の腕「{a[1]}」" for a in bad) + f" でも {b['need']} が言える式にする"))
    if b["where"] == "memory": S.append(("proof", f"{w} は読むたびに別の値と見る。let で1度読み、確かめたその名前を使う"))
    S.append(("branch", f"if ({c}) で分ける" + ("。else は break などで抜ける" if b["where"] == "loop" else ""))); S.append(("assert", ("assert で止める。その場で、値の代わりに書く（文の前へ動かすと、メモリの読み書きの順が変わる）：" if f["inplace"] else "assert で止める：") + f["text"])); return [dict(kind=k, text=t, who=WHO[k], tried=k == "assert") for k, t in S]

def waits(s, F, tool):
    """Which conclusions of the copy go by the conditions that were only taken as given."""
    text, _ = s.made([e for f in F for e in f["edits"]]); p = s.dir + "/given.nl"; open(p, "w").write(text); r = subprocess.run([sys.executable, "-B", tool, "record", s.cc, p, "--contracts", s.contracts], capture_output=True, text=True)
    if r.returncode: return False
    R = json.loads(r.stdout)["rows"]; start = [0] + [m.end() for m in re.finditer("\n", text)]
    E = sorted((e for f in F for e in f["edits"]), key=lambda e: (e[0], e[1]))
    def start_of(e): i = next(i for i, x in enumerate(E) if x is e); return e[0] + sum(len(new) - (b - a) for a, b, new in E[:i])
    for n, f in enumerate(F):
        q = start_of(f["edits"][0]); z = q + len(f["edits"][0][2]); place = lambda x: start[int(x.split(":")[0]) - 1] + int(x.split(":")[1]) - 1
        mine = {x["id"] for x in R if x["operation"] == "assert" and q <= place(x["at"]) < z}; f["waits"] = sorted({x["function"] for x in R if x["ground"] in ("static", "unverified") and mine & set(x["relies"])}, key=lambda g: (g != f["function"], g))
    return True

def remaining(cc, text, contracts="check", tool=None, seconds=20):
    s = Source(cc, text, contracts, seconds); r = s.check([])
    if r is None: return dict(format=0, accepted=True, exit=0, left=0, complete=True, failures=[])
    F, late = [], False
    try: last = find(s, F)
    except Late: last, late = r, True
    for f in F:
        f["text"] = f["first"].strip() + (" " if f["first"] else "") + " ".join(f"assert({a});" for a in f["asserts"]); f["text"] = re.sub(r"z\d+_part", "part", f["text"]); f["known"] = None
        if f["inplace"]: f["text"] = f"{{ {f['text']} part }}"
        try: f["known"] = known(s, F, f) if last is None else None
        except Late: late = True
        try: f["breaks"] = breaks(s, F, f)
        except Late: late = True; f["breaks"] = dict(where="unknown", whose=f["operation"], at=f["at"])
    told = waits(s, F, tool) if tool and last is None and F else False
    out = dict(format=0, accepted=False, exit=r[7], complete=last is None, left=len(F) + (last is not None and not late), late=late, checks=s.runs, failures=[dict(function=f["function"], at=f["at"], operation=f["operation"], code=f["code"], needed=f["needed"], condition=[said(f, a) for a in f["asserts"]], names={k.split("_", 1)[1]: v for k, v in f["swap"].items()} if f["inplace"] else {}, known=f["known"], known_if=list(range(1, len(F) + 1)), breaks=f["breaks"], waits=f.get("waits") if told else None, next=steps(f)) for n, f in enumerate(F, 1)])
    if last and not late: out["stopped"] = dict(at=s.at(last[0]), code=last[3], cause=last[6], message=last[4], needed=None if last[6] not in ("precision", "order", "none") else next((n for n in last[5]), None))
    return out

def show(D):
    SAY = {"parameter": "引数 {} に、範囲の約束が無い", "result": "関数 {} の結果について、要る事が言えない", "loop": "くり返しの {} は、次の周で要る事が言えない", "join": "{} は、腕の合流の後では言えない", "memory": "メモリ {} を読んだ値は、確かめられていない", "C": "Cの関数 {} の結果。約束があっても、コンパイラは読まない", "unknown": "{} がどこで決まるかは、この道具では分からない"}
    if D["accepted"]: print("受理されました。残りの証明はありません。"); return
    print(f"断られました。残りは{'' if D['complete'] else '少なくとも'} {D['left']} 件です。（下は、足りない条件を仮に足した写しで調べた物で、証明ではありません）\n「分かっている事」は、足した条件がそこまで成り立ってきた実行についての事実です。")
    for n, f in enumerate(D["failures"], 1):
        b = f["breaks"]; c = " && ".join(f["condition"]); print(f"\n{n}. {f['function']} {f['at']}「{f['operation']}」　要る事：{c}" + "".join(f"（{k} は、ここで使う {v} の、その時の値）" for k, v in f["names"].items()))
        print("   分かっている事：" + ("調べていない（ほかの誤りが残る）" if f["known"] is None else "、".join(f["known"]) or "この値について、型のほかに言える事は見つからない")); print(f"   切れた所：{b['at']} " + SAY[b["where"]].format(b["whose"]))
        for a in b.get("arms", []): print(f"     腕 {a[0]}「{a[1]}」で {b['need']}：" + {True: "言える", False: "言えない", None: "調べられない"}[a[2]])
        for g in b.get("callers", []): print(f"     呼ぶ側 {g[0]} {g[1]}：" + {True: "もう言えている。渡す所で失う", False: "ここでも言えない", None: "調べられない"}[g[2]])
        if f["waits"]: print("   これを待つ関数：" + "、".join(f["waits"]))
        for x in f["next"]: print(f"   次の一手：{x['text']}（{x['who']}）")
    if D["late"]: print("\n時間の上限（20秒）で止めた。「調べていない」は、言えないという意味ではない")
    if "stopped" in D: x = D["stopped"]; print(f"\n{len(D['failures']) + 1}. {x['at']} {x['code']}：{x['message']}\n   " + ("要る条件は、ここでは必ず偽。足りないのは証明ではない。値か式を直す" if x["cause"] == "never" else "コンパイラは、ここに足す条件を勧めていない。この先は調べていない" if x["cause"] == "none" else "この文は、ほかの読み書きもする。勧められた条件を文の前へ動かすと順が変わるので、この先は調べていない" if x["cause"] == "order" else "コンパイラが勧める条件を足しても、同じ所で断られる。この先は調べていない" if x["cause"] == "precision" else "証明の不足ではない。先にここを直す。この先は調べていない"))

def next_steps(r):
    """A line for each reason why a row of the record has to be looked at: what the reader has to do."""
    if r["after"] in ("continues", "reestablished", "same behaviour") or r.get("own") == "same" or r["ground"] == "static" or "--contracts" not in r["because"]: return [next_step(r)]
    rest = [x for x in r["because"] if x != "--contracts"]; return ["検査の設定（--contracts）が変わった。assert が新しい設定でも成り立つ事を、確かめ直す"] + ([next_step({**r, "because": rest})] if rest else [])
def next_step(r):
    a, g = r["after"], r["guarantee"]; w = "、".join(f"{x.split('/')[0]} の {x.split('/')[-1]}" for x in r.get("waits_for", []))
    if a == "continues": return "何もしない。前の根拠がそのまま使える"
    if a == "reestablished": return "何もしない。コンパイラが新しい版で示し直した"
    if a == "same behaviour": return "動きは前と同じ。引数や欄の意味を変えたかだけを、作者に確かめる"
    if r["ground"] == "static" and r.get("own") != "same": return f"{w} を先に確かめる。この行そのものは、コンパイラが新しい版で示し直した"
    if r.get("own") == "same": return f"{w} を先に確かめる。済めば、この行はそのまま続く"
    if r.get("meaning"): return "、".join(r["meaning"]) + " が、読む欄の意味を変えていないかを確かめる。変えていなければ、前の根拠が使える"
    if a == "unknown" and any("C promises" in x for x in r["because"]): return "Cの側の約束の文を、新旧の両方で渡す（--contract）"
    return {"answer": "新しい文が、望む答えを出すかを読み直す", "stop": "新しい版で、この assert が偽にならないかを確かめる" if r["operation"] == "assert" else "新しい版で、終わる事を確かめる", "boundary": "Cの側が、新しい宣言と約束を守るかを確かめる", "access": "作者が、参照の先が生きている事をもう一度引き受ける"}.get(g, "新しい版で確かめ直す")

if __name__ == "__main__":
    if sys.argv[1] == "--next":
        D = json.load(open(sys.argv[2])); G = {}
        if not D["accepted"]: print("新しい版は断られた。先に remaining.py NEWLANGC SOURCE で、残りの証明を見る"); sys.exit(0)
        for r in D["rows"]:
            for t in next_steps(r): G.setdefault((r["after"], t), []).append(r)
        for (a, t), R in sorted(G.items(), key=lambda g: ["expired", "unknown", "same behaviour", "reestablished", "continues"].index(g[0][0])): print(f"[{a}] {len(R)} 行：{t}" + ("" if a in ("continues", "reestablished") else "\n    " + "、".join(f"{r['function']} {r['at']}" + ("" if r["guarantee"] == "answer" else " " + r["operation"]) for r in R)))
        if D["lost"]: print(f"[無くなった行] {len(D['lost'])} 行：無くしてよい物だったかを確かめる\n    " + "、".join(f"{r['function']} {r['at']} {r['operation']}（前の版）" for r in D["lost"]))
        for p in D.get("proofs", []): print(f"[証明 {p['name']}] {p['after']}：" + ("何もしない" if p["after"] == "continues" else "新しい版について、証明を作り直すか、外す"))
        sys.exit(0)
    a = argparse.ArgumentParser(); a.add_argument("cc"); a.add_argument("source"); a.add_argument("--contracts", default="check", choices=["check", "assume"]); a.add_argument("--record"); a.add_argument("--json", action="store_true"); g = a.parse_args()
    D = remaining(os.path.abspath(g.cc), open(g.source).read(), g.contracts, g.record); print(json.dumps(D, indent=1, ensure_ascii=False)) if g.json else show(D); sys.exit(D["exit"])
