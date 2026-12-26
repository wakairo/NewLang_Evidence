#include <string.h>
#include "unit.h"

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

static enum action choose(const char *want, const char *open, bool validity_differs,
                          bool upload, bool custom, bool uid_or_index, bool query)
{
  bool selected = want && open && !validity_differs && same(want, open);
  if(upload)
    return DO_APPEND;
  if(custom)
    return selected || !want ? DO_LIST : DO_SELECT;
  if(selected)
    return uid_or_index ? DO_FETCH : query ? DO_SEARCH : DO_LIST;
  return want && (uid_or_index || query) ? DO_SELECT : DO_LIST;
}

enum action first_action(const struct request *r, const struct connection *c)
{
  bool differs = r->uidvalidity && c->uidvalidity && !same(r->uidvalidity, c->uidvalidity);
  return choose(r->mailbox, c->mailbox, differs, r->upload, r->custom, r->uid || r->index, r->query);
}
