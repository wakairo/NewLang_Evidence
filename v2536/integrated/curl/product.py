"""curl 8.24.0 の木へ、c48、c16、c19 のPankを入れる。使い方: product.py 木"""
import pathlib, sys
L = pathlib.Path(sys.argv[1]) / "lib"
def body(f, head, new):
    s = (L / f).read_text(); i = s.index(head); j = s.index("\n}\n", i) + 3
    (L / f).write_text(s[:i] + new + s[j:])
def sub(f, a, b):
    s = (L / f).read_text(); assert s.count(a) == 1, (f, a); (L / f).write_text(s.replace(a, b))
body("ws.c", """static CURLcode ws_send_raw_blocking(struct Curl_easy *data,
                                     struct websocket *ws,
                                     const char *buffer, size_t buflen)
{""", """static CURLcode ws_send_raw_blocking(struct Curl_easy *data,
                                     struct websocket *ws,
                                     const char *buffer, size_t buflen)
{
  (void)ws;
  if(!data || !buflen)
    return CURLE_OK;
  return (CURLcode)send_blocking(data, (const uint8_t *)buffer, buflen);
}
""")
sub("ws.c", '#include "ws.h"\n', '#include "ws.h"\n#include "ws_core.h"\n')
sub("mime.c", "static bool mime_open_file(curl_mimepart *part)", "bool mime_open_file(curl_mimepart *part)")
# 入口の約束：書くだけの範囲も、呼ぶ前に初期化してある。上流のバッファはそうでないので、ここで埋める
body("mime.c", "static size_t mime_file_read(char *buffer, size_t size, size_t nitems,", """static size_t mime_file_read(char *buffer, size_t size, size_t nitems,
                             void *instream)
{
  DEBUGASSERT(size == 1);
  (void)size;
  memset(buffer, 0, nitems);
  return mime_file_read_core((curl_mimepart *)instream, (uint8_t *)buffer, nitems);
}
""")
sub("mime.c", '#include "mime.h"\n', '#include "mime.h"\n#include "mime_core.h"\n')
body("progress.c", "void Curl_pgrsSendPause(struct Curl_easy *data, bool enable)\n{", "")
sub("Makefile.inc", "  ws.c\n", "  ws.c \\\n" + " \\\n".join(f"  {n}_core.c \\\n  {n}_core_extern.c" for n in ("ws", "mime", "pause")) + "\n")
