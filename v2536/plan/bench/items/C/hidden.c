#include "model.h"
#include <locale.h>
static char *text(void) { if(!rnd(5)) return NULL; static const char *w[] = { "", "INBOX", "inbox", "InBoX", "INBO", "INBOXX", "work", "Work", "a1B", "A1b", "@[`{", "`{@[", "\xc4z", "\xe4z", "17" }; const char *s = w[rnd(15)]; char *p = malloc(strlen(s) + 1); strcpy(p, s); if(rnd(4) == 0 && *p) p[rnd((unsigned)strlen(p))] ^= 32; return p; }
int main(void)
{
#ifndef __SANITIZE_ADDRESS__   /* ASanは strcasecmp を自前の物に替えるので、localeの試験はサニタイザー無しで流す */
  CHECK(setlocale(LC_ALL, "en_US.ISO-8859-1"));
#endif
  for(int r = 0; r < 200000; r++) {
    char *a = text(), *b = text(), *u = text(), *v = text(); if(a && rnd(4) == 0) { free(b); b = malloc(strlen(a) + 1); strcpy(b, a); }
    struct request q = { a, u, rnd(2) ? "X" : 0, rnd(2) ? "1" : 0, rnd(2) ? "2" : 0, rnd(2) ? "s" : 0, rnd(4) == 0 }; struct connection c = { b, v };
    if(!rnd(3)) q.uidvalidity = NULL;
    CHECK(first_action(&q, &c) == model(&q, &c)); free(a); free(b); free(u); free(v);
  }
  for(int x = 1; x < 256; x++) for(int y = 1; y < 256; y++) { char a[2] = { (char)x, 0 }, b[2] = { (char)y, 0 }; struct request q = { .mailbox = a, .uid = "1" }; struct connection c = { b, NULL }; CHECK(first_action(&q, &c) == model(&q, &c));
    struct request z = { .mailbox = "m", .uidvalidity = a, .uid = "1" }; struct connection d = { "m", b }; CHECK(first_action(&z, &d) == model(&z, &d)); }
  puts("hidden tests passed");
}
