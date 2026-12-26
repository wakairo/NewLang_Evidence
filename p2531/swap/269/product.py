"""Put shim.c in the place of the four functions. usage: product.py TREE"""
import pathlib, sys
f = pathlib.Path(sys.argv[1]) / "lib/mbsalign.c"
s = f.read_text()
here = pathlib.Path(__file__).parent
def lines(t):
    import re
    t = re.sub(r"/\*.*?\*/", "", t, flags=re.S)
    return sum(1 for x in t.split("\n") if x.strip() and x.strip() != "//")
gone = 0
for shim in (here / "shim.c").read_text().split("//\n"):
    name = shim.split("static char *encode")[-1]
    head = [l for l in shim.split("\n") if l and not l[0] in "\t{}" and "static" not in l][0]
    i = s.index(head + "\n{"); j = s.index("\n}\n", i) + 3
    gone += lines(s[i:j])
    s = s[:i] + shim + s[j:]
# the helper that only mbs_nwidth called
k = s.index("static const char *skip_ansi_escape"); j = s.index("\n}\n", k) + 3
gone += lines(s[k:j]); s = s[:k] + s[j:]
s = s.replace('#include "mbsalign.h"\n', '#include "mbsalign.h"\n#include "mbs.h"\n', 1)
f.write_text(s)
print("C lines taken out", gone, "| put in", lines((here / "shim.c").read_text()), "+ mbs_pank.h", lines((here / "mbs_pank.h").read_text()), "| Pank", lines((here / "mbs.nl").read_text().replace("//", "//\n#") if 0 else "\n".join(l for l in (here / "mbs.nl").read_text().split("\n") if not l.startswith("//"))))
