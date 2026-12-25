"""Jojiの問い（2026-12-25）への追加の測定。固定した契約の外。
python3 -I variants.py C_DIR OUT1 OUT2 : 比べるCの側を変える
 OUT1 z32=memcpy を1つずつ写す普通のCの loop に。z39=書く前に空きを確かめる
 OUT2 z32=Pankと同じく2つの長さを毎回確かめる loop に。z39 は OUT1 と同じ
variants.py FILE.nl （NEWLANGC=…） : Pankの写しの関数の中身を memmove 1回に（もしも）"""
import os, pathlib, re, subprocess, sys
if len(sys.argv) == 2:
    g = subprocess.run([os.environ["NEWLANGC"], sys.argv[1]], capture_output=True, text=True, check=True).stdout
    m = re.search(r"^static void nl_fn_\d+\(const nl_read_span_type_\d+ (nl_local_\d+), const nl_write_span_type_\d+ (nl_local_\d+)\)\n\{\n.*?^\}\n", g, re.M | re.S)
    if m:
        r, w = m[1], m[2]
        g = g.replace(m[0], m[0].split("\n")[0] + f"\n{{\n    const size_t n = {r}.length < {w}.length ? {r}.length : {w}.length;\n    if (n) memmove({w}.data, {r}.data, n);\n}}\n")
        g = "#include <string.h>\n" + g
    sys.stdout.write(g); sys.exit()
C, *O = map(pathlib.Path, sys.argv[1:])
z32, z39 = (C / "z32.ok.lib.c").read_text(), (C / "z39.ok.lib.c").read_text()
L = ["static void zmemcpy(void *d, const void *s, size_t n) { unsigned char *a = d; const unsigned char *b = s; for (size_t i = 0; i < n; i++) a[i] = b[i]; }\n",
     "static void copy2(const unsigned char *b, size_t m, unsigned char *a, size_t n) { for (size_t i = 0; i < m; i++) { if (i >= n) return; a[i] = b[i]; } }\n#define zmemcpy(d, s, n) copy2(s, n, d, n)\n"]
put = "{s->pending_buf[s->pending++] = (Bytef)(c);}"
assert z32.count("#define zmemcpy memcpy\n") == 1 and z39.count(put) == 1
z39 = z39.replace(put, "{if (s->pending >= pending_buf_size) abort(); s->pending_buf[s->pending++] = (Bytef)(c);}").replace("#define put_short", "size_t pending_buf_size = 16384;\n#define put_short", 1)
for o, l in zip(O, L):
    o.mkdir(parents=True, exist_ok=True)
    (o / "z32.ok.lib.c").write_text(z32.replace("#define zmemcpy memcpy\n", l)); (o / "z39.ok.lib.c").write_text(z39)
