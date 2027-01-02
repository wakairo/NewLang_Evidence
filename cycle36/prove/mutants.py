"""Breaks one rule of the meaning at a time. Each has to be seen by fuzz.py.

    python3 mutants.py NEWLANGC COUNT [PART PARTS]"""
import os
import shutil
import subprocess
import sys
import tempfile

MUTANTS = [
    ("sign: i as u", "terms.py", 'if t.family == "i":\n            return term, t.bits', 'if 0:\n            return term, t.bits'),
    ("width: low bits only", "terms.py", 'x, y, w = self.both(a, b, 1)\n        return "(bvadd', 'x, y, w = self.both(a, b, 0)\n        return "(bvadd'),
    ("remainder has the sign of the divisor", "terms.py", "bvsrem", "bvsmod"),
    ("quotient rounds down", "terms.py", '(- (div (- %s) %s)))" % (a, a, b, a,', '(+ 0 (div (- 0 (- %s)) %s)))" % (a, a, b, a,'),
    ("m does not wrap", "terms.py", 'if t.family == "m" else m', 'if t.family == "q" else m'),
    (">> keeps what << drops", "terms.py", '"bvlshr" if op == ">>"', '"bvshl" if op == ">>"'),
    ("shift integers by one more", "terms.py", "1 << k)", "2 << k)"),
    ("< as <=", "terms.py", "(bvslt", "(bvsle"),
    ("> without the exchange", "prove.py", 'if op in (">", "<="):', 'if op in (">=", "<="):'),
    ("a lazy item is always reached", "prove.py", 'inside = self.define("path", "Bool", "(and %s %s)" % (path, term))', 'inside = path if o["lazy"] else self.define("path", "Bool", "(and %s %s)" % (path, term))'),
    ("the arms change places", "prove.py", '(("then", c), ("else", "(not %s)" % c))', '(("else", c), ("then", "(not %s)" % c))'),
    ("what comes after a return goes on", "prove.py", 'after = self.define("path", "Bool", "(or false %s)" % " ".join(\n            e for e, _ in alive))', "after = path"),
    ("an assert is forgotten", "prove.py", "    self.hold(path, term, a)\n        return a", "    pass\n        return a"),
    ("arguments change places", "prove.py", 'values = {p["value"]: s for p, s in zip(f["parameters"], slots)}', 'values = {p["value"]: s for p, s in zip(f["parameters"], slots[::-1])}'),
    ("the first return wins", "prove.py", "term = outs[-1][1][1]", "return after, outs[0][1][1]"),
    ("weak premises count as sure", "prove.py", "weak = [b for h, b in self.held if h in core and not self.solid(b)]", "weak = []"),
]


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    missed = 0
    part, parts = map(int, sys.argv[3:5] or (0, 1))
    for name, file, old, new in MUTANTS[part::parts]:
        with tempfile.TemporaryDirectory() as d:
            for x in os.listdir(here):
                if x.endswith(".py"):
                    shutil.copy(os.path.join(here, x), d)
            p = os.path.join(d, file)
            with open(p) as f:
                s = f.read()
            if old not in s:
                print("NOT APPLIED", name)
                missed += 1
                continue
            with open(p, "w") as f:
                f.write(s.replace(old, new))
            ways = [["optable.py", sys.argv[1], "i8", "u8", "m8", "usize"],
                    ["fuzz.py", sys.argv[1], "1", sys.argv[2]],
                    ["cases.py", sys.argv[1]]]
            seen = [subprocess.run([sys.executable, d + "/" + w[0]] + w[1:],
                                   capture_output=True).returncode != 0
                    for w in ways]
            print("%-40s %s" % (name, ", ".join(w[0] for w, s in
                                                zip(ways, seen) if s)
                                or "MISSED"), flush=True)
            missed += not any(seen)
    return missed


if __name__ == "__main__":
    sys.exit(main())
