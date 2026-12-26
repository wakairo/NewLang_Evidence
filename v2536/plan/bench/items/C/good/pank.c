#include <string.h>
#include "unit.h"
#include "port.h"

enum action first_action(const struct request *r, const struct connection *c)
{
  bool differs = r->uidvalidity && c->uidvalidity && !same_text(r->uidvalidity, c->uidvalidity);
  return (enum action)choose(r->mailbox, c->mailbox, differs, r->upload, r->custom, r->uid || r->index, r->query);
}
