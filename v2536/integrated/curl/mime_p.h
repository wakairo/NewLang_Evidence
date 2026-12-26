/* mime_core.nl が呼ぶC */
#include "curl_setup.h"
#include "mime.h"
#include "urldata.h"
bool mime_open_file(curl_mimepart *part);  /* mime.c の物。static を外す */
static inline int32_t open_part(curl_mimepart *part) { return mime_open_file(part); }
static inline bool read_part(curl_mimepart *part, void *to, size_t n, size_t *got) {
  clearerr(part->fp);
  *got = fread(to, 1, n, part->fp);
  return ferror(part->fp);
}
