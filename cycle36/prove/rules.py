"""The file of contracts. It stands beside the source, and adds no syntax to
Pank (#2704).

    fn NAME
      requires CONDITION
      ensures CONDITION      # `result` is what it returns
      by contract            # callers go by the contract, not by the body

A number in a condition is a mathematical integer: `a + b` has no bound. The
operators are those of Pank, with `==>` below `||`, and ( ) groups."""
import re

TOKEN = re.compile(r"\s*(?:(\d+)|([A-Za-z_]\w*)|(==>|&&|\|\||[=!<>]=|[-+*/%<>!()]))")
LEVEL = {"==>": 1, "||": 2, "&&": 3, "==": 4, "!=": 4, "<": 4, "<=": 4, ">": 4,
         ">=": 4, "+": 5, "-": 5, "*": 6, "/": 6, "%": 6}


class Mistake(Exception):
    pass


def parse(text):
    items, at = [], 0
    while text[at:].strip():
        m = TOKEN.match(text, at)
        if not m:
            raise Mistake("cannot read `%s`" % text[at:].strip())
        items.append(m.group(m.lastindex))
        at = m.end()
    items.append("")

    def atom():
        x = items.pop(0)
        if x == "(":
            e = level(1)
            if items.pop(0) != ")":
                raise Mistake("`)` is missing in `%s`" % text)
            return e
        if x in ("-", "!"):
            return (x, atom())
        if x.isdigit():
            return ("number", int(x))
        if x in ("true", "false"):
            return ("bool", x == "true")
        if not x or not (x[0].isalpha() or x[0] == "_"):
            raise Mistake("`%s` is not a condition" % text)
        return ("name", x)

    def level(lowest):
        left = atom()
        while LEVEL.get(items[0], 0) >= lowest:
            op = items.pop(0)
            own = LEVEL[op]
            right = level(own if op == "==>" else own + 1)
            if own == 4 and LEVEL.get(items[0]) == 4:
                raise Mistake("comparisons do not chain in `%s`" % text)
            left = (op, left, right)
        return left

    e = level(1)
    if items != [""]:
        raise Mistake("cannot read `%s` after the condition" % items[0])
    return e


def read(path, unit):
    """{name: {"requires": [(text, tree)], "ensures": [...], "contract": b}}"""
    rules, own = {}, None
    with open(path) as f:
        for number, line in enumerate(f, 1):
            line = line.split("#")[0].strip()
            if not line:
                continue
            word, _, rest = line.partition(" ")
            rest = rest.strip()
            try:
                if word == "fn" and rest in unit.functions:
                    if rest in rules:
                        raise Mistake("a second `fn %s`" % rest)
                    own = rules[rest] = {"requires": [], "ensures": [],
                                         "contract": False}
                elif word == "fn":
                    raise Mistake("the source has no function `%s`" % rest)
                elif own is None:
                    raise Mistake("`%s` stands before the first `fn`" % word)
                elif word in ("requires", "ensures"):
                    own[word].append((rest, parse(rest)))
                elif line == "by contract":
                    own["contract"] = True
                else:
                    raise Mistake("cannot read `%s`" % line)
            except Mistake as e:
                raise SystemExit("%s:%d: %s" % (path, number, e))
    for name, own in rules.items():
        if own["contract"] and not own["ensures"]:
            raise SystemExit("%s: `%s` goes by a contract without `ensures`"
                             % (path, name))
    return rules
