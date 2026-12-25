"""6件のうち残りの2件。元のファイルから関数を切り出し、ほかを小さな代わりで埋めて動かす。
使い方: python3 repro/two.py DIR WORK"""
import pathlib, subprocess, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from cut import cut
ROOT, WORK = map(pathlib.Path, sys.argv[1:3])

NTLM = r'''
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/mman.h>
#define SIZE_T_MAX SIZE_MAX
#define USE_NSS 1
typedef enum { CURLE_OK, CURLE_OUT_OF_MEMORY = 27 } CURLcode;
struct Curl_easy;
#define Curl_convert_to_network(a, b, c) CURLE_OK
static size_t asked;
static void *ask(size_t n) { asked = n; return malloc(n); }
static void Curl_md4it(unsigned char *o, const unsigned char *p, size_t n) { (void)p; printf("md4に渡した長さ %zu\n", n); memset(o, 0, 16); }
#define malloc(n) ask(n)
static void ascii_to_unicode_le(unsigned char *d, const char *s, size_t n) { (void)d; (void)s; printf("mallocに頼んだ %zu バイトへ、%zu 文字（2倍のバイト）を書く\n", asked, n); exit(1); }
%s
int main(void) {
  size_t n = ((size_t)1 << 31) + 8;
  char *p = mmap(NULL, n + 1, PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_ANONYMOUS | MAP_NORESERVE, -1, 0);
  unsigned char out[21];
  if(p == MAP_FAILED) return 9;
  memset(p, 'a', n); p[n] = 0;
  printf("戻り値 %%d\n", (int)Curl_ntlm_core_mk_nt_hash(NULL, p, out));
}
'''.replace("%%", "%")
X509 = r'''
#include <stdbool.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
typedef enum { CURLE_OK, CURLE_WEIRD_SERVER_REPLY = 8, CURLE_BAD_FUNCTION_ARGUMENT = 43 } CURLcode;
struct dynbuf { int x; };
static CURLcode Curl_dyn_addn(struct dynbuf *s, const void *m, size_t n) { (void)s; (void)m; (void)n; return CURLE_OK; }
#define FALLTHROUGH() __attribute__((fallthrough))
enum { CURL_ASN1_UTF8_STRING = 12, CURL_ASN1_NUMERIC_STRING = 18, CURL_ASN1_PRINTABLE_STRING = 19, CURL_ASN1_TELETEX_STRING = 20, CURL_ASN1_IA5_STRING = 22, CURL_ASN1_VISIBLE_STRING = 26, CURL_ASN1_UNIVERSAL_STRING = 28, CURL_ASN1_BMP_STRING = 30 };
%s
int main(void) {
  static const char bad[4] = { 0x7f, 0, 0, 0 };
  struct dynbuf d;
  printf("戻り値 %%d\n", (int)utf8asn1str(&d, CURL_ASN1_UNIVERSAL_STRING, bad, bad + 4));
}
'''.replace("%%", "%")
for cve, v, path, name, frame, flags in (
        ("CVE-2018-14618（32ビット）", "7.61.0", "lib/curl_ntlm_core.c", "Curl_ntlm_core_mk_nt_hash", NTLM, ["-m32", "-O0"]),
        ("CVE-2018-14618（32ビット、-O1）", "7.61.0", "lib/curl_ntlm_core.c", "Curl_ntlm_core_mk_nt_hash", NTLM, ["-m32"]),
        ("CVE-2018-14618（64ビット）", "7.61.0", "lib/curl_ntlm_core.c", "Curl_ntlm_core_mk_nt_hash", NTLM, ["-m64", "-O0"]),
        ("CVE-2024-6197", "8.8.0", "lib/vtls/x509asn1.c", "utf8asn1str", X509, ["-fsanitize=address"])):
    for t in ("curl-", "fix-"):
        src = WORK / "x.c"
        src.write_text(frame.replace("%s", cut((ROOT / (t + v) / path).read_text(errors="replace"), name)))
        subprocess.run(["gcc-14", "-std=gnu17", "-O1", "-g", "-w", *flags, str(src), "-o", str(WORK / "x")], check=True)
        p = subprocess.run([str(WORK / "x")], capture_output=True, text=True, env={"ASAN_OPTIONS": "detect_leaks=0"})
        asan = [l.split("AddressSanitizer: ")[1] for l in p.stderr.splitlines() if "ERROR: AddressSanitizer" in l]
        print(f"{cve}\t{t}{v}\t終了 {p.returncode}\t{p.stdout.strip()}\t{asan[0][:60] if asan else ''}")
