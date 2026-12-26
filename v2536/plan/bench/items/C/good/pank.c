#include <string.h>
#include "unit.h"
#include "port.h"

static bool same(const char *a, const char *b)
{
  for(;; a++, b++) {
    unsigned char x = (unsigned char)*a, y = (unsigned char)*b;
    if(x >= 'A' && x <= 'Z')
      x = (unsigned char)(x + 32);
    if(y >= 'A' && y <= 'Z')
      y = (unsigned char)(y + 32);
    if(x != y)
      return false;
    if(!x)
      return true;
  }
}

enum action first_action(const struct request *r, const struct connection *c)
{
  bool differs = r->uidvalidity && c->uidvalidity && !same(r->uidvalidity, c->uidvalidity);
  return (enum action)choose(r->mailbox, c->mailbox, differs, r->upload, r->custom, r->uid || r->index, r->query);
}
