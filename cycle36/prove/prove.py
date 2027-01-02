"""Asks Z3 about a checked source, straight from the meaning that CHECK gave it
(#2704, a prototype). No C takes part.

    python3 prove.py --compiler newlangc SOURCE [--rules FILE] [--json FILE]

Each answer is one of
    proved       for every input that `requires` allows
    conditional  only where something holds that is itself not proved
    by-check     Z3 did not decide it, and the compiler has proved it
    refuted      with an input, which was run on the IR and fails there
    undecided    out of time, or the contract of a callee tells too little
    unsupported  an operation that the tool has no meaning for comes before
    contradiction  no input meets `requires`, so nothing was shown
The exit status is 0 only if all are `proved` or `by-check`."""
import argparse
import hashlib
import json
import re
import subprocess
import sys

import ir
import rules as contracts
from terms import Bits, Whole

SOLID = ("proved", "by-check")
LIMIT = 20000


class Solver:
    """One Z3 process, and the text of all that was sent to it."""

    def __init__(self, milliseconds):
        self.p = subprocess.Popen(["z3", "-in", "-smt2"], text=True, bufsize=1,
                                  stdin=subprocess.PIPE, stdout=subprocess.PIPE)
        self.sent = []
        self.tell("(set-option :timeout %d)" % milliseconds)
        self.tell("(set-option :produce-unsat-assumptions true)")

    def tell(self, line):
        self.sent.append(line)
        self.p.stdin.write(line + "\n")

    def ask(self, line):
        self.tell(line)
        self.tell('(echo "--")')
        self.p.stdin.flush()
        got = []
        for text in self.p.stdout:
            if text.strip() == "--":
                return "".join(got).strip()
            got.append(text)
        raise SystemExit("z3 stopped: " + "".join(got))

    def close(self):
        self.p.stdin.close()
        self.p.wait()


class Unknown(Exception):
    pass


class Prover:
    """Walks one function in one encoding."""

    def __init__(self, whole, name, e, milliseconds):
        self.all, self.unit, self.name, self.e = whole, whole.unit, name, e
        self.z3 = Solver(milliseconds)
        self.count = self.operations = 0
        self.held = []        # [(literal, answer or a text)]
        self.unsupported = [] # [(path, place)]
        self.answers = []
        self.inputs = []
        self.loose = False    # a callee was replaced by its contract

    def fresh(self, hint):
        self.count += 1
        return "%s!%d" % (hint, self.count)

    def define(self, hint, sort, term):
        name = self.fresh(hint)
        self.z3.tell("(define-fun %s () %s %s)" % (name, sort, term))
        return name

    def declare(self, hint, type_name):
        name = self.fresh(hint)
        if type_name == "bool":
            self.z3.tell("(declare-const %s Bool)" % name)
            return name
        t = self.unit.types[type_name]
        self.z3.tell("(declare-const %s %s)" % (name, self.e.sort(t)))
        bound = self.e.range(name, t)
        if bound:
            self.z3.tell("(assert %s)" % bound)
        return name

    def hold(self, path, term, by):
        """From here on `term` holds on `path`, and `by` says why."""
        literal = self.fresh("h")
        self.z3.tell("(declare-const %s Bool)" % literal)
        self.z3.tell("(assert (=> (and %s %s) %s))" % (literal, path, term))
        self.held.append((literal, by))

    def check(self, literals):
        got = self.z3.ask("(check-sat-assuming (%s))" % " ".join(literals))
        if got not in ("sat", "unsat"):
            return "unknown"
        return got

    @staticmethod
    def solid(by):
        return isinstance(by, str) or by["answer"] in SOLID

    def need(self, kind, path, term, at, text, chain, checked=False):
        """One thing that has to hold where the path comes to `at`."""
        a = {"function": self.name, "kind": kind, "at": self.unit.place(at),
             "byte": list(at), "needs": text}
        if chain:
            a["through"] = [self.unit.place(c) for c in chain]
        self.answers.append(a)
        bad = self.fresh("bad")
        self.z3.tell("(declare-const %s Bool)" % bad)
        self.z3.tell("(assert (=> %s (and %s (not %s))))" % (bad, path, term))
        a.update(self.decide(bad, path, kind, at, chain, text, checked))
        if kind != "ensures":           # nothing stops a run that breaks it
            self.hold(path, term, a)
        return a

    def decide(self, bad, path, kind, at, chain, text, checked):
        every = [h for h, _ in self.held]
        for where, place in self.unsupported:
            through = self.fresh("through")
            self.z3.tell("(declare-const %s Bool)" % through)
            self.z3.tell("(assert (=> %s (and %s %s)))" % (through, path,
                                                           where))
            if self.check(every + [through]) != "unsat":
                return {"answer": "unsupported", "because": place}
        got = self.check(every + [bad])
        if got == "unknown":
            return ({"answer": "by-check", "basis": "the compiler"} if checked
                    else {"answer": "undecided", "because": "out of time"})
        if got == "sat":
            return self.counterexample(kind, at, chain, text)
        core = self.core(bad)
        weak = [b for h, b in self.held if h in core and not self.solid(b)]
        if weak:
            sure = [h for h, b in self.held if self.solid(b)]
            if self.check(sure + [bad]) == "unsat":
                core, weak = self.core(bad), []
        # Z3 may name a premise that the proof does not need.
        for h in sorted(core):
            if self.check(sorted(core - {h}) + [bad]) == "unsat":
                core = core - {h}
        weak = [b for h, b in self.held if h in core and not self.solid(b)]
        basis = {"solver": "z3", "encoding": self.e.name,
                 "uses": [b if isinstance(b, str) else
                          "%s at %s" % (b["kind"], b["at"])
                          for h, b in self.held if h in core],
                 "premises": [b if isinstance(b, str) else key(b)
                              for h, b in self.held if h in core]}
        # Nothing was shown of an operation that no input comes to.
        if self.check(every + [self.reach(path)]) == "unsat":
            basis["no input comes here"] = [
                b if isinstance(b, str) else key(b) for h, b in self.held
                if h in self.core(None)]
        if weak:
            return {"answer": "conditional", "basis": basis,
                    "because": ["%s at %s is %s" % (b["kind"], b["at"],
                                                    b["answer"])
                                for b in weak],
                    "weak": [key(b) for b in weak]}
        return {"answer": "proved", "basis": basis}

    def reach(self, path):
        literal = self.fresh("reach")
        self.z3.tell("(declare-const %s Bool)" % literal)
        self.z3.tell("(assert (=> %s %s))" % (literal, path))
        return literal

    def core(self, bad):
        got = self.z3.ask("(get-unsat-assumptions)")
        return set(got.strip("()").split()) - {bad}

    def counterexample(self, kind, at, chain, text):
        given = {}
        for name, term, type_name in self.inputs:
            got = self.z3.ask("(get-value (%s))" % term)
            got = got[2 + len(term):-2].strip()
            given[name] = (got == "true" if type_name == "bool" else
                           self.e.read(got, self.unit.types[type_name]))
        answer = {"answer": "refuted", "input": given}
        seen = self.all.replay(self.name, given,
                               text if kind == "ensures" else None)
        if seen == (kind, tuple(at), tuple(map(tuple, chain)),
                    text if kind not in ("assert", "operation") else None):
            return answer
        if self.loose:
            return {"answer": "undecided", "because":
                    "the contract of a callee tells too little"}
        # The tool is wrong somewhere. It must not look like an answer.
        raise SystemExit("MISMATCH in %s at %s: z3 gives %s, the run gives %s"
                         % (self.name, self.unit.place(at), given, seen))

    # ---- The meaning of each operation ----

    def number(self, slot):
        return self.e.value(slot[1], self.unit.types[slot[0]])

    def condition(self, tree, names, text):
        """A condition of the file of contracts, as ("bool" or "number", m)."""
        e, op = self.e, tree[0]
        if op == "number":
            return "number", e.number(tree[1])
        if op == "bool":
            return "bool", "true" if tree[1] else "false"
        if op == "name":
            if tree[1] not in names:
                raise SystemExit("`%s` in `%s` is no number, bool or result of "
                                 "the function" % (tree[1], text))
            slot = names[tree[1]]
            return (("bool", slot[1]) if slot[0] == "bool" else
                    ("number", self.number(slot)))
        parts = [self.condition(x, names, text) for x in tree[1:]]
        kinds = [k for k, _ in parts]
        m = [x for _, x in parts]
        if op in ("!", "&&", "||", "==>"):
            want, made = "bool", "bool"
        elif op in ("==", "!="):
            want, made = kinds[0], "bool"
        else:
            want = "number"
            made = "bool" if op in ("<", "<=", ">", ">=") else "number"
        if any(k != want for k in kinds):
            raise SystemExit("`%s` mixes numbers and bools at `%s`" % (text,
                                                                     op))
        if op in "/%" and (tree[2][0] != "number" or not tree[2][1]):
            raise SystemExit("`%s` divides by what is no number other than 0"
                             % text)
        if want == "bool" and op in ("==", "!="):
            term = "(= %s %s)" % tuple(m)
            return "bool", term if op == "==" else "(not %s)" % term
        if want == "bool":
            return "bool", "(%s %s)" % ({"!": "not", "&&": "and", "||": "or",
                                         "==>": "=>"}[op], " ".join(m))
        if made == "bool":
            return "bool", self.compare(op, *m)
        if len(m) == 1:
            return "number", e.sub(e.number(0), m[0])
        return "number", {"+": e.add, "-": e.sub, "*": e.mul, "/": e.div,
                          "%": e.rem}[op](*m)

    def compare(self, op, a, b):
        e = self.e
        if op in ("==", "!="):
            term = e.equal(a, b)
            return term if op == "==" else "(not %s)" % term
        if op in (">", "<="):
            a, b = b, a
        term = e.less(a, b)
        return term if op in ("<", ">") else "(not %s)" % term

    def within(self, m, t):
        e = self.e
        return "(and (not %s) (not %s))" % (e.less(m, e.number(t.low)),
                                            e.less(e.number(t.high), m))

    def arithmetic(self, o, slots, path, duty):
        e, op, t = self.e, o["op"], self.unit.types[o["type"]]
        a = self.number(slots[0])
        what = self.unit.source(o["at"])
        if op == "neg":
            m = e.sub(e.number(0), a)
        elif op == "convert":
            m = a
            duty(self.within(m, t), "%s fits %s" % (what, t.name))
        else:
            b = self.number(slots[1])
            if op in ("<<", ">>"):
                duty(e.less(b, e.number(t.bits)),
                     "the count of %s is below %d" % (what, t.bits))
                return e.shift(op, a, b, t)
            if op in ("/", "%"):
                duty("(not %s)" % e.equal(b, e.number(0)),
                     "the divisor of %s is not 0" % what)
            m = {"+": e.add, "-": e.sub, "*": e.mul, "/": e.div,
                 "%": e.rem}[op](a, b)
            # The remainder always fits, also that of MIN by -1.
            if t.family != "m" and (op in ("+", "-", "*") or
                                    op == "/" and t.family == "i"):
                duty(self.within(m, t), "the result of %s fits %s" % (what,
                                                                     t.name))
        return e.store(m, t)

    def walk(self, name, values, path, chain, given):
        """Returns [(path, slot, place)] of each way out. `given` tells how
        safe the duties of a callee are: None in the function itself."""
        out = []
        f = self.unit.functions[name]

        def duty(kind, path, term, at, text):
            known = given and given.get((kind, tuple(at)))
            if known and self.solid(known):
                self.hold(path, term, "%s at %s, in %s for every call"
                          % (kind, self.unit.place(at), name))
                return True
            a = self.need(kind, path, term, at, text, chain,
                          kind == "operation" and f["checked"]
                          and self.unit.accepted)
            return self.solid(a)

        def region(ops, path):
            """Returns the path that goes on, or None, and what it yields."""
            for o in ops:
                self.operations += 1
                if self.operations > LIMIT:
                    raise Unknown("more than %d operations" % LIMIT)
                op = o["op"]
                slots = [values.get(a) for a in o.get("args", [])]
                made = None
                if op == "left":
                    return None, None
                if op == "yield":
                    return path, slots[0] if slots else None
                if op == "return":
                    out.append((path, slots[0] if slots else None, o["at"]))
                    return None, None
                if op == "unsupported":
                    self.unsupported.append((path, "%s: `%s`" % (
                        self.unit.place(o["at"]),
                        self.unit.source(o["at"])[:60])))
                    self.without(o, "the tool has none", chain)
                    made = ("?", None) if o["type"] in ("?", "unit") else (
                        o["type"], self.declare("unknown", o["type"]))
                    values[o["out"]] = made
                    continue
                if any(s is None or s[1] is None for s in slots):
                    # It comes from something unsupported, which is before it.
                    if "out" in o:
                        values[o["out"]] = ("?", None)
                    continue
                if op == "name":
                    continue
                if op == "assert":
                    duty("assert", path, slots[0][1], o["at"],
                         self.unit.source(o["at"]))
                    continue
                if op == "const":
                    v = int(o["value"])
                    term = ("true" if v else "false") if o["type"] == "bool" \
                        else self.e.store(self.e.number(v),
                                          self.unit.types[o["type"]])
                elif op == "!":
                    term = "(not %s)" % slots[0][1]
                elif op in ir.COMPARE:
                    term = self.compare(op, *map(self.number, slots))
                elif op == "if":
                    path, term = self.branch(o, slots[0][1], path, region)
                    if path is None:
                        return None, None
                elif op == "call":
                    path, term = self.call(o, slots, path, chain, duty)
                    if path is None:
                        return None, None
                else:
                    term = self.arithmetic(
                        o, slots, path, lambda term, text, o=o, path=path:
                        duty("operation", path, term, o["at"], text))
                if "out" in o:
                    if term is None:
                        values[o["out"]] = ("?", None)
                    else:
                        sort = "Bool" if o["type"] == "bool" else self.e.sort(
                            self.unit.types[o["type"]])
                        values[o["out"]] = (o["type"], self.define("v", sort,
                                                                   term))
            return path, None

        end, _ = region(f["body"], path)
        if end is not None:
            raise SystemExit("the IR of %s does not end" % name)
        return out

    def without(self, o, why, chain):
        """Says where the tool has no meaning. That of a callee tells its own."""
        if not chain:
            self.answers.append({
                "function": self.name, "kind": "unsupported",
                "at": self.unit.place(o["at"]), "byte": list(o["at"]),
                "answer": "unsupported", "because": why,
                "needs": "a meaning for `%s`" % self.unit.source(o["at"])[:60]})

    def branch(self, o, c, path, region):
        ends, got = [], []
        for arm, term in (("then", c), ("else", "(not %s)" % c)):
            inside = self.define("path", "Bool", "(and %s %s)" % (path, term))
            end, value = region(o[arm], inside)
            ends.append(end)
            got.append(value)
        alive = [(e, v) for e, v in zip(ends, got) if e is not None]
        if not alive:
            return None, None
        after = self.define("path", "Bool", "(or false %s)" % " ".join(
            e for e, _ in alive))
        if "out" not in o or any(v is None or v[1] is None for _, v in alive):
            return after, None
        if len(alive) == 1:
            return after, alive[0][1][1]
        return after, "(ite %s %s %s)" % (c, got[0][1], got[1][1])

    def call(self, o, slots, path, chain, duty):
        name, f = o["function"], self.unit.functions.get(o["function"])
        if name == self.name or not f or len(chain) > 60 or \
                name in self.all.open:
            self.unsupported.append((path, "%s: a call that can come back to "
                                     "itself" % self.unit.place(o["at"])))
            self.without(o, "the call can come back to itself", chain)
            return path, None
        known = self.all.decided(name)
        own = self.all.rules.get(name, {"requires": [], "ensures": [],
                                        "contract": False})
        names = {p["name"]: s for p, s in zip(f["parameters"], slots)}
        safe = True
        for text, tree in own["requires"]:
            safe &= duty("requires of " + name, path,
                         self.truth(tree, names, text), o["at"], text)
        if own["contract"]:
            self.loose = True
            if "out" not in o:
                return path, None
            result = (o["type"], self.declare("result", o["type"]))
            names["result"] = result
            for i, (text, tree) in enumerate(own["ensures"]):
                found = [a for a in known if a["kind"] == "ensures"
                         and a["needs"] == text and "through" not in a]
                fine = safe and found and all(map(self.solid, found))
                self.hold(path, self.truth(tree, names, text),
                          "the contract `%s` of %s" % (text, name) if fine else
                          {"kind": "the contract `%s` of %s" % (text, name),
                           "at": self.unit.place(o["at"]),
                           "answer": "not proved"})
            return path, result[1]
        # A duty that the callee meets for every input needs no new question.
        given = {}
        for a in known if safe else []:
            if "through" not in a:
                key = (a["kind"], tuple(a["byte"]))
                if key not in given or not self.solid(a):
                    given[key] = a
        values = {p["value"]: s for p, s in zip(f["parameters"], slots)}
        before = len(self.unsupported)
        outs = self.walk(name, values, path, chain + [o["at"]], given)
        if not outs:
            return None, None
        after = self.define("path", "Bool", "(or false %s)" % " ".join(
            p for p, _, _ in outs))
        if "out" not in o or any(s is None or s[1] is None
                                 for _, s, _ in outs):
            return after, None
        term = outs[-1][1][1]
        for p, s, _ in reversed(outs[:-1]):
            term = "(ite %s %s %s)" % (p, s[1], term)
        return after, term

    def truth(self, tree, names, text):
        kind, term = self.condition(tree, names, text)
        if kind != "bool":
            raise SystemExit("`%s` is a number, not a condition" % text)
        return term

    def function(self):
        f = self.unit.functions[self.name]
        own = self.all.rules.get(self.name, {"requires": [], "ensures": []})
        values, names = {}, {}
        for p in f["parameters"]:
            slot = ("?", None)
            if p["type"] != "?":
                slot = (p["type"], self.declare("in", p["type"]))
                names[p["name"]] = slot
                self.inputs.append((p["name"], slot[1], p["type"]))
            values[p["value"]] = slot
        for text, tree in own["requires"]:
            self.hold("true", self.truth(tree, names, text),
                      "requires `%s`" % text)
        possible = self.check([h for h, _ in self.held])
        out = self.walk(self.name, values, "true", [], None)
        for path, slot, at in out:
            if slot is not None:
                names["result"] = slot
            for text, tree in own["ensures"]:
                if slot and slot[1] is None and "result" in text:
                    self.answers.append(
                        {"function": self.name, "kind": "ensures",
                         "at": self.unit.place(at), "byte": list(at),
                         "needs": text, "answer": "unsupported",
                         "because": "the type of the result"})
                    continue
                self.need("ensures", path, self.truth(tree, names, text), at,
                          text, [])
        if possible != "sat":
            for a in self.answers:
                if possible == "unsat":
                    a.update(answer="contradiction",
                             because="no input meets `requires`")
                    a.pop("basis", None)
                elif a["answer"] == "proved":
                    a.update(answer="undecided", because="out of time for the "
                             "question whether an input meets `requires`")
        return self.answers


def key(a):
    return [a["kind"], a["at"], a.get("through", []), a.get("needs", "")]


def better(one, two):
    """Puts the answers of two encodings together. Both cannot be wrong in
    opposite ways without a mistake in one of them."""
    rank = ["proved", "refuted", "contradiction", "unsupported", "by-check",
            "conditional", "undecided"]
    got, left = [], list(two)
    for a in one:
        b = next((x for x in left if key(x) == key(a)), None)
        if b:
            left.remove(b)
            if {a["answer"], b["answer"]} == {"proved", "refuted"}:
                raise SystemExit("MISMATCH: %s is both proved and refuted"
                                 % key(a))
        got.append(dict(min(a, b or a, key=lambda x: rank.index(x["answer"]))))
    got += map(dict, left)
    # A premise that one encoding left open can be proved in the other.
    for a in got:
        if a["answer"] == "conditional" and all(
                any(key(b) == w and b["answer"] in SOLID for b in got)
                for w in a["weak"]):
            a["answer"] = "proved"
            a.pop("because")
            a.pop("weak")
    return got


class Whole_unit:
    def __init__(self, unit, rules, milliseconds, encodings=(Bits, Whole)):
        self.unit, self.rules, self.ms = unit, rules, milliseconds
        self.encodings = encodings
        self.done, self.open, self.smt = {}, [], {}

    def replay(self, name, given, ensures):
        f, rules = self.unit.functions[name], self.rules
        if ensures and name in rules:       # the run stops at the first one
            rules = {**rules, name: {**rules[name], "ensures": [
                e for e in rules[name]["ensures"] if e[0] == ensures]}}
        try:
            ir.run(self.unit, name, [given.get(p["name"])
                                     for p in f["parameters"]], rules)
        except ir.Stop as stop:
            return stop.why, stop.at, stop.chain, stop.text
        return "returned", None, (), None

    def decided(self, name):
        if name in self.done:
            return self.done[name]
        self.open.append(name)
        answers = None
        for encoding in self.encodings:
            p = Prover(self, name, encoding(), self.ms)
            try:
                got = p.function()
            except Unknown as e:
                got = [{"function": name, "kind": "function", "at": "1:1",
                        "byte": [0, 0], "needs": "all of it",
                        "answer": "undecided", "because": str(e)}]
            p.z3.close()
            self.smt[name, encoding.name] = "\n".join(p.z3.sent) + "\n"
            answers = got if answers is None else better(answers, got)
            if all(a["answer"] not in ("undecided", "by-check", "conditional")
                   for a in answers):
                break
        self.open.pop()
        self.done[name] = answers
        return answers


def sha(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def main():
    p = argparse.ArgumentParser()
    p.add_argument("source")
    p.add_argument("--compiler", required=True)
    p.add_argument("--rules")
    p.add_argument("--json")
    p.add_argument("--smt", help="a directory for the questions to Z3")
    p.add_argument("--timeout", type=int, default=3000, help="milliseconds")
    a = p.parse_args()
    unit = ir.Unit(a.compiler, a.source)
    if not unit.accepted:
        sys.stderr.write(unit.refusal)
        if not unit.readable:
            raise SystemExit("the compiler refuses the source for more than a "
                             "number, so nothing is shown of it")
        print("The compiler refuses this source, and the program cannot be "
              "built. Its numbers are asked here all the same.")
    whole = Whole_unit(unit, contracts.read(a.rules, unit) if a.rules else {},
                       a.timeout)
    answers = []
    for name in unit.functions:
        if not unit.functions[name]["foreign"]:
            answers += whole.decided(name)
    record = {"source": sha(a.source), "compiler": sha(a.compiler),
              "rules": a.rules and sha(a.rules),
              "z3": subprocess.run(["z3", "--version"], text=True,
                                   capture_output=True).stdout.strip(),
              "usize": unit.head["usize"], "accepted": unit.accepted,
              "answers": answers}
    if a.json:
        with open(a.json, "w") as f:
            json.dump(record, f, indent=1)
    if a.smt:
        for (name, encoding), text in whole.smt.items():
            with open("%s/%s.%s.smt2" % (a.smt, name, encoding), "w") as f:
                f.write(text)
    for x in answers:
        print("%s: %s: %s [%s, in %s]%s" % (
            x["at"], x["answer"], x["needs"], x["kind"], x["function"],
            " through " + ", ".join(x["through"]) if "through" in x else ""))
        if "input" in x:
            print("    with " + (", ".join("%s = %s" % (k, str(v).lower())
                                           for k, v in x["input"].items())
                                 or "no input"))
        if "because" in x:
            print("    because " + (x["because"] if isinstance(
                x["because"], str) else "; ".join(x["because"])))
        if x["answer"] != "proved" and "input" not in x:
            print("    missing: a reason for `%s`" % x["needs"])
        if x.get("basis") and x["answer"] == "proved" and x["basis"]["uses"]:
            print("    uses " + "; ".join(x["basis"]["uses"]))
    count = {}
    for x in answers:
        count[x["answer"]] = count.get(x["answer"], 0) + 1
    print("total: " + (", ".join("%d %s" % (n, k) for k, n in
                                 sorted(count.items())) or "nothing to show"))
    return 0 if unit.accepted and all(x["answer"] in SOLID
                                      for x in answers) else 1


if __name__ == "__main__":
    sys.exit(main())
