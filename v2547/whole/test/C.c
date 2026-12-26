#include "unit.h"
#include "port.h"
enum action first_action(const struct request *r, const struct connection *c) { return (enum action)t_action(r->mailbox, r->uidvalidity, c->mailbox, c->uidvalidity, r->upload, r->custom, r->uid || r->index, r->query); }
