"""The thin IR of `newlangc --verification-ir`, and a direct run of it (#2704)."""
import json
import subprocess

WIDTH = {"8": 8, "16": 16, "32": 32, "64": 64}


class Type:
    def __init__(self, name, usize):
        self.name = name
        self.family = "u" if name == "usize" else name[0]
        self.bits = usize if name == "usize" else int(name[1:])
        self.low = -(1 << self.bits - 1) if self.family == "i" else 0
        self.high = (1 << self.bits - (self.family == "i")) - 1


class Unit:
    """Everything that the compiler tells of one source."""

    def __init__(self, compiler, path):
        self.path = path
        with open(path, "rb") as f:
            self.text = f.read()
        run = subprocess.run([compiler, "--verification-ir", path],
                             capture_output=True)
        lines = [json.loads(x) for x in run.stdout.splitlines()]
        if (len(lines) < 2 or lines[0].get("verification_ir") != 1
                or not lines[-1].get("complete")):
            raise SystemExit("the compiler gave no complete IR: "
                             + run.stderr.decode(errors="replace"))
        self.head, self.tail = lines[0], lines[-1]
        self.refusal = run.stderr.decode(errors="replace")
        self.accepted = lines[0]["accepted"] and run.returncode == 0
        # Refused, but for numbers alone: each definition is there as a whole.
        self.readable = self.accepted or lines[0].get("numbers_open") and lines[
            -1]["finished"] and all(x["checked"] for x in lines[1:-1])
        self.functions = {x["function"]: x for x in lines[1:-1]}
        self.types = {n: Type(n, lines[0]["usize"]) for n in
                      ["usize"] + [a + b for a in "ium" for b in WIDTH]}

    def place(self, at):
        before = self.text[:at[0]]
        line = before.count(b"\n") + 1
        return "%d:%d" % (line, at[0] - (before.rfind(b"\n") + 1) + 1)

    def source(self, at):
        return " ".join(self.text[at[0]:at[1]].decode().split())


class Stop(Exception):
    """The run ends here. `why` is the kind of duty that fails."""

    def __init__(self, why, function, at, chain=(), text=None):
        super().__init__(why, function, at, chain, text)
        self.why, self.function, self.at = why, function, tuple(at)
        self.chain, self.text = chain, text


class Left(Exception):
    def __init__(self, value, at):
        super().__init__()
        self.value, self.at = value, at


def truncated(a, b):
    q = abs(a) // abs(b)
    return q if (a < 0) == (b < 0) else -q


def arithmetic(op, t, a, b):
    """The mathematical result, or None where the operation has none."""
    if op == "+":
        return a + b
    if op == "-":
        return a - b
    if op == "*":
        return a * b
    if op in "/%":
        if b == 0:
            return None
        q = truncated(a, b)
        return q if op == "/" else a - b * q
    if b >= t.bits:
        return None
    return a >> b if op == ">>" else (a << b) & t.high


COMPARE = {"==": lambda a, b: a == b, "!=": lambda a, b: a != b,
           "<": lambda a, b: a < b, "<=": lambda a, b: a <= b,
           ">": lambda a, b: a > b, ">=": lambda a, b: a >= b}


def holds(tree, names):
    """A condition of the file of contracts, with numbers."""
    op = tree[0]
    if op in ("number", "bool"):
        return tree[1]
    if op == "name":
        return names[tree[1]]
    a = holds(tree[1], names)
    if len(tree) == 2:
        return -a if op == "-" else not a
    if op == "==>":
        return not a or holds(tree[2], names)
    if op in ("&&", "||"):
        return a and holds(tree[2], names) if op == "&&" else a or holds(
            tree[2], names)
    b = holds(tree[2], names)
    if op in COMPARE:
        return COMPARE[op](a, b)
    return {"+": lambda: a + b, "-": lambda: a - b, "*": lambda: a * b,
            "/": lambda: truncated(a, b),
            "%": lambda: a - b * truncated(a, b)}[op]()


def run(unit, name, arguments, rules, chain=(), depth=0):
    """Runs the IR with numbers. This shares no code with the encodings."""
    f = unit.functions[name]
    if depth > 200:
        raise Stop("unsupported", name, (0, 0), chain)
    values = {p["value"]: a for p, a in zip(f["parameters"], arguments)}

    def region(ops):
        for o in ops:
            op, args = o["op"], [values.get(a) for a in o.get("args", [])]
            if op == "const":
                v = int(o["value"])
                values[o["out"]] = bool(v) if o["type"] == "bool" else v
            elif op == "name" or op == "left":
                pass
            elif op == "yield":
                return args[0] if args else None
            elif op == "return":
                raise Left(args[0] if args else None, o["at"])
            elif op == "assert":
                if not args[0]:
                    raise Stop("assert", name, o["at"], chain)
            elif op == "unsupported":
                raise Stop("unsupported", name, o["at"], chain)
            elif op == "if":
                v = region(o["then"] if args[0] else o["else"])
                if "out" in o:
                    values[o["out"]] = v
            elif op == "call":
                g = o["function"]
                names = {p["name"]: x for p, x in
                         zip(unit.functions[g]["parameters"], args)}
                for text, tree in rules.get(g, {"requires": []})["requires"]:
                    if not holds(tree, names):
                        raise Stop("requires of " + g, name, o["at"], chain,
                                   text)
                v = run(unit, g, args, rules, chain + (tuple(o["at"]),),
                        depth + 1)
                if "out" in o:
                    values[o["out"]] = v
            elif op == "!":
                values[o["out"]] = not args[0]
            elif op in COMPARE:
                values[o["out"]] = COMPARE[op](*args)
            else:
                t = unit.types[o["type"]]
                if op == "convert":
                    v = args[0]
                elif op == "neg":
                    v = -args[0]
                else:
                    v = arithmetic(op, t, *args)
                if t.family == "m" and op != "convert" and v is not None:
                    v %= 1 << t.bits
                if v is None or not t.low <= v <= t.high:
                    raise Stop("operation", name, o["at"], chain)
                values[o["out"]] = v
        return None

    try:
        region(f["body"])
    except Left as left:
        if not chain:
            names = {p["name"]: a for p, a in zip(f["parameters"], arguments)}
            names["result"] = left.value
            for text, tree in rules.get(name, {"ensures": []})["ensures"]:
                if not holds(tree, names):
                    raise Stop("ensures", name, left.at, chain, text)
        return left.value
    raise AssertionError("the IR of %s does not end" % name)
