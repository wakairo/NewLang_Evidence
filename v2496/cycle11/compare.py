"""zlib の本体と、答えの一致と速さを比べる。python3 -I compare.py NEWLANGC C_DIR DIR
DIR は today か target。C_DIR は make_c.py の出力。速さは別の翻訳単位にして交互に21回、Pank ÷ C の中央値（10〜90%）。
target の `HeapArray` は {要素の先頭, 個数} の struct と見込んで書いた。違ったら、ここだけを直す（契約とソースは変えない）。"""
import pathlib, re, statistics, subprocess, sys, tempfile

N, C, kind = sys.argv[1], pathlib.Path(sys.argv[2]), sys.argv[3]
H = pathlib.Path(__file__).resolve().parent
today = kind == "today"
SAME32 = r'''
int main(void)
{
    static unsigned char w[16], a[20], b[20];
    unsigned long n = 0, bad = 0;
    for (int i = 0; i < 16; i++) w[i] = (unsigned char)(7 * i + 3);
    for (unsigned size = 0; size <= 16; size++) for (unsigned have = 0; have <= size; have++) for (unsigned next = 0; next <= have; next++) for (int room = -1; room < 2; room++) for (int tell = 0; tell < 2; tell++) for (int mode = 0; mode < 2; mode++) {
        memset(a, 0xEE, 20); memset(b, 0xEE, 20);
        uint32_t la = 99, lb = 99;
        struct inflate_state st = {mode ? 16191 : 5, have, next, w};
        z_stream z = {&st};
        int r = inflateGetDictionary(&z, room < 0 ? NULL : a, tell ? &la : NULL);
        int p = pank(mode ? 16191 : 5, have, next, w, size, room < 0 ? NULL : b, have + (room > 0), tell ? &lb : NULL);
        n++; bad += r != p || la != lb || memcmp(a, b, 20) != 0;
    }
    printf("same %lu of %lu\n", n - bad, n);
    static unsigned char W[32768], A[32768], B[32768];
    for (int i = 0; i < 32768; i++) W[i] = (unsigned char)(i * 31 + (i >> 8));
    for (int s = 0; s < 3; s++) for (int q = 0; q < 3; q++) {
        unsigned size = (unsigned[]){256, 4096, 32768}[s], next = size * (unsigned)q / 2, reps = 60000000 / (size + 500) / 8;
        struct inflate_state st = {16191, size, next, W};
        z_stream z = {&st};
        for (int r = 0; r < 21; r++) {
            uint32_t l;
            double t0 = now();
            for (unsigned k = 0; k < reps; k++) inflateGetDictionary(&z, A, &l);
            double t1 = now();
            for (unsigned k = 0; k < reps; k++) pank(16191, size, next, W, size, B, size, &l);
            double t2 = now();
            printf("time %u/%u %f %f\n", size, next, (t1 - t0) / reps, (t2 - t1) / reps);
        }
        if (memcmp(A, B, size)) puts("DIFF");
    }
}
'''
SAME39 = r'''
int main(void)
{
    unsigned long n = 0, bad = 0;
    for (int v = 0; v <= 16; v++) for (unsigned u = 0; u < 65536; u++) {
        unsigned char a[4] = {1, 2, 3, 4}, b[4] = {1, 2, 3, 4};
        deflate_state s = {a, 1, (ush)u, v}; P p; init(&p, b, 4, 1, (uint16_t)u, v);
        bi_flush(&s); pank(&p, b, 4);
        n++; bad += memcmp(a, b, 4) != 0 || s.pending != p.PENDING || s.bi_buf != p.BUF || s.bi_valid != p.VALID;
    }
    printf("same %lu of %lu\n", n - bad, n);
    static unsigned char A[16384], B[16384];
    for (int r = 0; r < 21; r++) {
        deflate_state s = {A, 0, 0, 0}; P p; init(&p, B, 16384, 0, 0, 0);
        double c = 0, k = 0;
        for (int q = 0; q < 200; q++) {
            s.pending = 0; p.PENDING = 0;
            double t0 = now();
            for (unsigned i = 0; i < 4096; i++) { s.bi_valid = (int)(i % 3 * 8); s.bi_buf = (ush)(i * 77); bi_flush(&s); }
            double t1 = now();
            for (unsigned i = 0; i < 4096; i++) { p.VALID = (int)(i % 3 * 8); p.BUF = (uint16_t)(i * 77); pank(&p, B, 16384); }
            c += t1 - t0; k += now() - t1;
        }
        printf("time 4096 %f %f\n", c / 200 / 4096, k / 200 / 4096);
        if (memcmp(A, B, 16384)) puts("DIFF");
    }
}
'''
NOW = '#include <stdio.h>\n#include <time.h>\nstatic double now(void) { struct timespec s; clock_gettime(CLOCK_MONOTONIC, &s); return (double)s.tv_sec * 1e9 + (double)s.tv_nsec; }\n'
for z in ("z32", "z39"):
    with tempfile.TemporaryDirectory() as t:
        t = pathlib.Path(t)
        g = subprocess.run([N, str(H / z / kind / "ok.nl")], check=True, capture_output=True, text=True).stdout.replace("int main(void)", "int unused_main(void)")
        lib = (C / f"{z}.ok.lib.c").read_text()
        decl = lib[:lib.index("#define")]
        if z == "z32":
            f, args = re.search(r"^static int32_t (nl_fn_\d+)\((.*)\);", g, re.M).groups()
            ty = [re.search(r"nl_\w*type_\d+", a).group() for a in args.split(", ")]
            st, dic, ln = ty[0], ty[-2], ty[-1]
            # 印の番号：Some の tag は、None 1、Some 2
            g += f"\nint32_t pank(uint32_t mode, uint32_t have, uint32_t next, uint8_t *w, size_t size, uint8_t *d, size_t room, uint32_t *l)\n{{\n"
            g += f"    {st} s = {{mode, have, next" + ("" if today else ", {w, size}") + f"}};\n    {dic} o = {{1}}; {ln} n = {{1}};\n"
            g += "    if (d) { o.tag = 2; o.some.data = d; o.some.length = room; }\n    if (l) { n.tag = 2; n.some.data = l; n.some.length = 1; }\n"
            g += f"    return {f}(&s, " + (f"({ty[1]}){{w, size}}, " if today else "") + "o, n);\n}\n"
            m = decl + "int32_t pank(uint32_t, uint32_t, uint32_t, uint8_t *, size_t, uint8_t *, size_t, uint32_t *);\n" + NOW + SAME32
        else:
            pat = r"^static void (nl_fn_\d+)\((nl_type_\d+) \*const nl_local_\d+" + (r", const nl_write_span_type_\d+ nl_local_\d+\);" if today else r"\);")
            f, st = re.search(pat, g, re.M).groups()
            g += f"\nvoid pank(void *s, uint8_t *o, size_t n) {{ (void)o; (void)n; {f}(({st} *)s" + (", (nl_write_span_type_6){o, n}" if today else "") + "); }\n"
            field = "" if today else " uint8_t *data; size_t length;"
            m = decl + f"typedef struct {{ int32_t VALID; uint16_t BUF; size_t PENDING;{field} }} P;\nvoid pank(void *, uint8_t *, size_t);\n"
            m += "static void init(P *p, uint8_t *o, size_t n, size_t at, uint16_t b, int v) { (void)o; (void)n; p->VALID = v; p->BUF = b; p->PENDING = at;" + ("" if today else " p->data = o; p->length = n;") + " }\n" + NOW + SAME39
        (t / "p.c").write_text(g), (t / "m.c").write_text(m), (t / "c.c").write_text(lib)
        for cc in ("gcc-14", "clang"):
            for o in ("-O2", "-O3"):
                for u in "pmc":
                    subprocess.run([cc, "-std=gnu17", o, "-w", "-c", str(t / f"{u}.c"), "-o", str(t / f"{u}.o")], check=True)
                subprocess.run([cc, *(str(t / f"{u}.o") for u in "pmc"), "-o", str(t / "x")], check=True)
                out = subprocess.run([str(t / "x")], check=True, stdout=subprocess.PIPE, text=True).stdout.splitlines()
                rows = {}
                for l in out:
                    if l.startswith("time"):
                        _, k, a, b = l.split()
                        rows.setdefault(k, []).append((float(b) / float(a), float(a)))
                    else:
                        print(z, cc, o, l, sep="\t")
                for k, v in rows.items():
                    r = sorted(x for x, _ in v)
                    print(z, cc, o, k, f"{statistics.median(r):.2f}", f"{r[2]:.2f}〜{r[18]:.2f}", f"C {statistics.median(c for _, c in v):.1f} ns", sep="\t")
