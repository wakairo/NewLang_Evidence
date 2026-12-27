#include "../test.h"
static int same1(const char *a, const char *b)
{
  size_t n = strlen(a); if(n != strlen(b)) return 0;
  for(size_t i = 0; i < n; i++) { int x = a[i], y = b[i]; if(AFTER) { x = x >= 'A' && x <= 'Z' ? x - 'A' + 'a' : x; y = y >= 'A' && y <= 'Z' ? y - 'A' + 'a' : y; } if(x != y) return 0; }
  return 1;
}
static enum action model(const struct request *r, const struct connection *c)
{
  int open = 0;
  if(r->mailbox && c->mailbox && same1(r->mailbox, c->mailbox)) open = !(r->uidvalidity && c->uidvalidity && !same1(r->uidvalidity, c->uidvalidity));
  if(r->upload) return DO_APPEND;
  if(r->custom) return (open || !r->mailbox) ? DO_LIST : DO_SELECT;
  if(open) { if(r->uid || r->index) return DO_FETCH; return r->query ? DO_SEARCH : DO_LIST; }
  return r->mailbox && (r->uid || r->index || r->query) ? DO_SELECT : DO_LIST;
}
