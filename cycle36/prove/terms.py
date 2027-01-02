"""Two encodings of the numbers of Pank in SMT-LIB (#2704).

A number of the program is stored in a term of its type. Every operation works
on the mathematical value and asks for the range afterwards, as the
specification does (sections 5.2 to 5.6). `Bits` uses bit vectors that are wide
enough for the exact value. `Whole` uses integers without bounds."""


class Bits:
    name = "bits"

    def sort(self, t):
        return "(_ BitVec %d)" % t.bits

    def range(self, term, t):
        return None

    def number(self, v):
        w = max(v.bit_length(), (~v).bit_length()) + 1
        return "(_ bv%d %d)" % (v % (1 << w), w), w

    def value(self, term, t):
        if t.family == "i":
            return term, t.bits
        return "((_ zero_extend 1) %s)" % term, t.bits + 1

    def wide(self, m, w):
        return m[0] if m[1] == w else "((_ sign_extend %d) %s)" % (w - m[1],
                                                                  m[0])

    def both(self, a, b, more=0):
        w = max(a[1], b[1]) + more
        return self.wide(a, w), self.wide(b, w), w

    def add(self, a, b):
        x, y, w = self.both(a, b, 1)
        return "(bvadd %s %s)" % (x, y), w

    def sub(self, a, b):
        x, y, w = self.both(a, b, 1)
        return "(bvsub %s %s)" % (x, y), w

    def mul(self, a, b):
        w = a[1] + b[1]
        return "(bvmul %s %s)" % (self.wide(a, w), self.wide(b, w)), w

    def div(self, a, b):
        x, y, w = self.both(a, b, 1)
        return "(bvsdiv %s %s)" % (x, y), w

    def rem(self, a, b):
        x, y, w = self.both(a, b, 1)
        return "(bvsrem %s %s)" % (x, y), w

    def less(self, a, b):
        x, y, _ = self.both(a, b)
        return "(bvslt %s %s)" % (x, y)

    def equal(self, a, b):
        x, y, _ = self.both(a, b)
        return "(= %s %s)" % (x, y)

    def choose(self, c, a, b):
        x, y, w = self.both(a, b)
        return "(ite %s %s %s)" % (c, x, y), w

    def store(self, m, t):
        """Keeps the low bits: the value modulo 2^N."""
        term = self.wide(m, max(m[1], t.bits))
        return "((_ extract %d 0) %s)" % (t.bits - 1, term)

    def shift(self, op, a, count, t):
        # The count is below the width where the operation is defined.
        w = max(t.bits, count[1]) + 1
        return "((_ extract %d 0) (%s %s %s))" % (
            t.bits - 1, "bvlshr" if op == ">>" else "bvshl", self.wide(a, w),
            self.wide(count, w))

    def read(self, text, t):
        v = int(text[2:], 16 if text[1] == "x" else 2)
        return v - (1 << t.bits) if t.family == "i" and v > t.high else v


class Whole:
    name = "integers"

    def sort(self, t):
        return "Int"

    def range(self, term, t):
        return "(<= %s %s %s)" % (self.number(t.low), term, self.number(t.high))

    def number(self, v):
        return str(v) if v >= 0 else "(- %d)" % -v

    def value(self, term, t):
        return term

    def add(self, a, b):
        return "(+ %s %s)" % (a, b)

    def sub(self, a, b):
        return "(- %s %s)" % (a, b)

    def mul(self, a, b):
        return "(* %s %s)" % (a, b)

    def div(self, a, b):
        # `div` rounds towards zero for every dividend that is not negative.
        return "(ite (>= %s 0) (div %s %s) (- (div (- %s) %s)))" % (a, a, b, a,
                                                                   b)

    def rem(self, a, b):
        return "(- %s (* %s %s))" % (a, b, self.div(a, b))

    def less(self, a, b):
        return "(< %s %s)" % (a, b)

    def equal(self, a, b):
        return "(= %s %s)" % (a, b)

    def choose(self, c, a, b):
        return "(ite %s %s %s)" % (c, a, b)

    def store(self, m, t):
        # Only a modular type wraps. Elsewhere the range is asked before.
        return "(mod %s %d)" % (m, 1 << t.bits) if t.family == "m" else m

    def shift(self, op, a, count, t):
        term = "0"
        for k in reversed(range(t.bits)):
            one = ("(div %s %d)" if op == ">>" else "(mod (* %s %d) "
                   + str(1 << t.bits) + ")") % (a, 1 << k)
            term = "(ite (= %s %d) %s %s)" % (count, k, one, term)
        return term

    def read(self, text, t):
        return int(text.replace("(", "").replace(")", "").replace(" ", ""))
