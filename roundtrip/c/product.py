"""Write the swapped hexdump-parse.c files. usage: product.py FIXED.c BAD.c OUTDIR"""
import sys, pathlib
fixed, bad = (open(p).read() for p in sys.argv[1:3]); out = pathlib.Path(sys.argv[3]); out.mkdir(exist_ok=True)
R = "/home/user/rt/"
i = fixed.index("\t\t\t\t\thc = xcalloc(1, sizeof(struct hexdump_clr));\n"); j = fixed.index("\t\t\t\t\thcnext->range -= bcnt;\n", i) + len("\t\t\t\t\thcnext->range -= bcnt;\n")
call = '''\t\t\t\t\tuint8_t r = split_color(hcnext, bcnt, ret_head);

\t\t\t\t\tif (r == 1)
\t\t\t\t\t\terr(XALLOC_EXIT_CODE, "cannot allocate color unit");
\t\t\t\t\tif (r)
\t\t\t\t\t\tbadcnt("_L");
'''
head = "/* [!]color[:string|"
(out / "fixed.c").write_text(fixed); (out / "bad.c").write_text(bad)
for v, core, shim, d in (("pank_a", "a_ok_named", "a", "#define NAMED\n"), ("pank_b", "b_ok", "b", "#define SPAN pk_b_ok_read_span_type_6\n"),
                         ("pank_a_share", "a_bad_share", "a", "#define NO_TEXT\n")):
    s = fixed[:i] + call + fixed[j:]
    k = s.rindex(head, 0, s.index("static struct list_head *color_fmt(char *cfmt, int bcnt)\n{"))
    s = s[:k] + f'{d}#include "{R}gen/{core}.c"\n#include "{R}c/shim_common.h"\n#include "{R}c/shim_{shim}.h"\n\n' + s[k:]
    (out / f"{v}.c").write_text(s)
