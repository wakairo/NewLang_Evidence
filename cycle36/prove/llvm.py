"""The same IR as LLVM IR, to see whether a second reader needs anything more
from it (#2704). A trial, and no back end: no loops, no memory, no C ABI.

    python3 llvm.py NEWLANGC SOURCE > OUT.ll"""
import sys

import ir


class Writer:
    def __init__(self, unit):
        self.unit, self.lines, self.marks, self.count = unit, [], [], 0

    def type(self, name):
        return ("void" if name == "unit" else "i1" if name == "bool" else
                "i%d" % self.unit.types[name].bits)

    def fresh(self, hint="t"):
        self.count += 1
        return "%s%d" % (hint, self.count)

    def put(self, line):
        self.lines.append("  " + line)

    def make(self, line):
        name = "%" + self.fresh()
        self.put("%s = %s" % (name, line))
        return name

    def label(self, name):
        self.lines.append(name + ":")

    def function(self, f):
        self.values = {p["value"]: (p["type"], "%%a%d" % p["value"])
                       for p in f["parameters"]}
        self.result = self.type(f["result"])
        self.lines.append("define %s @pank_%s(%s) {" % (
            self.result, f["function"], ", ".join(
                "%s %%a%d" % (self.type(p["type"]), p["value"])
                for p in f["parameters"])))
        self.region(f["body"])
        self.lines.append("}")

    def region(self, ops):
        """The value that the region yields, or False if nothing goes on."""
        for o in ops:
            op, args = o["op"], [self.values[a] for a in o.get("args", [])]
            made = None
            if op in ("name",):
                continue
            if op == "left":
                return False
            if op == "yield":
                return args[0] if args else None
            if op == "return":
                self.put("ret %s %s" % (self.result, args[0][1]) if args
                         else "ret void")
                return False
            if op == "unsupported":
                raise ValueError("unsupported")
            if op == "const":
                made = str(int(o["value"]))
            elif op == "assert":
                good, bad = self.fresh("good"), self.fresh("bad")
                self.put("br i1 %s, label %%%s, label %%%s" % (args[0][1], good,
                                                               bad))
                self.label(bad)
                self.marks.append(o["at"][0])
                self.put("call void @_Exit(i32 %d)" % len(self.marks))
                self.put("unreachable")
                self.label(good)
            elif op == "if":
                made = self.branch(o, args[0][1])
                if made is False:
                    return False
            elif op == "call":
                line = "call %s @pank_%s(%s)" % (
                    self.type(o.get("type", "unit")), o["function"], ", ".join(
                        "%s %s" % (self.type(t), v) for t, v in args))
                made = self.make(line) if "out" in o else self.put(line)
            else:
                made = self.operation(o, args)
            if "out" in o:
                self.values[o["out"]] = (o["type"], made)
        raise ValueError("a region does not end")

    def branch(self, o, condition):
        names = [self.fresh("arm"), self.fresh("arm")]
        after, ends = self.fresh("after"), []
        self.put("br i1 %s, label %%%s, label %%%s" % (condition, *names))
        for arm, name in zip(("then", "else"), names):
            self.label(name)
            got = self.region(o[arm])
            if got is not False:
                # An arm can end in another block than it began with.
                last = self.fresh("end")
                self.put("br label %" + last)
                self.label(last)
                self.put("br label %" + after)
                ends.append((got, last))
        if not ends:
            return False
        self.label(after)
        if "out" not in o:
            return None
        return self.make("phi %s %s" % (self.type(o["type"]), ", ".join(
            "[ %s, %%%s ]" % (v[1], b) for v, b in ends)))

    def operation(self, o, args):
        op, a = o["op"], args[0][1]
        if op == "!":
            return self.make("xor i1 %s, true" % a)
        t = self.unit.types[o["of"]]
        sort, signed = "i%d" % t.bits, t.family == "i"
        if op in ir.COMPARE:
            word = {"==": "eq", "!=": "ne", "<": "lt", "<=": "le", ">": "gt",
                    ">=": "ge"}[op]
            if op not in ("==", "!="):
                word = "su"[not signed] + word
            return self.make("icmp %s %s %s, %s" % (word, sort, a, args[1][1]))
        if op == "neg":
            return self.make("sub %s 0, %s" % (sort, a))
        if op == "convert":
            to = self.unit.types[o["type"]]
            if to.bits == t.bits:
                return a
            return self.make("%s %s %s to i%d" % (
                "trunc" if to.bits < t.bits else "sext" if signed else "zext",
                sort, a, to.bits))
        b = args[1][1]
        if op in ("<<", ">>"):
            count = self.unit.types[args[1][0]]
            if count.bits != t.bits:
                b = self.make("trunc i%d %s to %s" % (count.bits, b, sort))
            return self.make("%s %s %s, %s" % ("shl" if op == "<<" else "lshr",
                                               sort, a, b))
        if op == "%" and signed:
            # MIN % -1 is 0 in Pank, and has no meaning in LLVM.
            one = self.make("icmp eq %s %s, -1" % (sort, b))
            b = self.make("select i1 %s, %s 1, %s %s" % (one, sort, sort, b))
        word = {"+": "add", "-": "sub", "*": "mul", "/": "div", "%": "rem"}[op]
        if op in "/%":
            word = "su"[not signed] + word
        return self.make("%s %s %s, %s" % (word, sort, a, b))


def write(unit):
    w = Writer(unit)
    w.lines.append("declare void @_Exit(i32) noreturn")
    for f in unit.functions.values():
        w.function(f)
    return "\n".join(w.lines) + "\n", w.marks


if __name__ == "__main__":
    print(write(ir.Unit(*sys.argv[1:3]))[0], end="")
