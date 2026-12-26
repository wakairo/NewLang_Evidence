"""Put the Pank functions into a zlib 1.3.2 tree. usage: zlib.py TREE"""
import pathlib, re, sys
t = pathlib.Path(sys.argv[1]); here = pathlib.Path(__file__).parent
def lines(x): return sum(1 for l in re.sub(r"/\*.*?\*/", "", x, flags=re.S).split("\n") if l.strip())
def cut(s, head):
    i = s.index(head); j = s.index("\n}\n", i) + 3
    return s[:i] + s[j:], lines(s[i:j])
def pank(p): return sum(1 for l in p.read_text().split("\n") if l.strip() and not l.startswith("//"))
f = t / "crc32.c"; s = f.read_text()
s, gone = cut(s, "local void write_table(FILE *out, const z_crc_t FAR *table, int k) {")
s = s.replace("   local void write_table(FILE *, const z_crc_t FAR *, int);\n", '#  include "table.h"\n', 1)
f.write_text(s)
print("z12: C out", gone + 1, "in 1, Pank", pank(here / "z12/table.nl"))
f = t / "gzread.c"; s = f.read_text()
s, gone = cut(s, "local int gz_load(gz_statep state,")
s = s.replace('#include "gzguts.h"\n', '#include "load.h"\n', 1)  # gzguts.h can be read only once
def sub(a, b):
    global s
    assert s.count(a) == 1, a
    s = s.replace(a, b)
# load.h: `have` is not a part of the state, and every range is initialized.
sub("""            if (gz_load(state, state->out, state->size << 1, &(state->x.have))
                    == -1)
                return -1;
""", """            if (gz_load(state, state->out, state->size << 1, &have) == -1)
                return -1;
            state->x.have = have;
""")
sub("local int gz_fetch(gz_statep state) {\n", "local int gz_fetch(gz_statep state) {\n    unsigned have = 0;\n")
sub("local int gz_avail(gz_statep state) {\n    unsigned got;\n", "local int gz_avail(gz_statep state) {\n    unsigned got = 0;\n")
sub("state->in = (unsigned char *)malloc(state->want);", "state->in = (unsigned char *)calloc(1, state->want);")
sub("state->out = (unsigned char *)malloc(state->want << 1);", "state->out = (unsigned char *)calloc(2, state->want);")
f.write_text(s)
print("z24: C out", gone + 2 + 3, "in", 1 + 1 + 3 + 3 + lines((here / "z24/gz_pank.h").read_text()), "Pank", pank(here / "z24/load.nl"))
