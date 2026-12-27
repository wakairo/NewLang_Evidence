"""Expand the two authoring macros into plain Pank: @"text" -> Array<u8,N>{...}, @0*N[:T] -> N zero literals."""
import re, sys
def text(m):
    s = m.group(1)
    b = s.encode()
    return f"Array<u8,{len(b)}>{{" + ", ".join(f"u8({c})" for c in b) + "}"
def zeros(m):
    n, t = int(m.group(1)), m.group(2) or "u8"
    one = {"bool": "false", "byte": "byte(u8(0))"}.get(t, f"{t}(0)")
    return ", ".join([one] * n)
def expand(s):
    s = re.sub(r'@"((?:[^\n]|\n)*?)";', lambda m: text(m) + ";", s)
    return re.sub(r'@0\*(\d+)(?::(\w+))?', zeros, s)
if __name__ == "__main__":
    open(sys.argv[2], "w").write(expand(open(sys.argv[1]).read()))
