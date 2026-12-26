#include <stdbool.h>
struct request {
  const char *mailbox;      /* NULL: none given */
  const char *uidvalidity;  /* NULL: none given */
  const char *custom;       /* a custom command, or NULL */
  const char *uid;          /* or NULL */
  const char *index;        /* or NULL */
  const char *query;        /* or NULL */
  bool upload;
};
struct connection {
  const char *mailbox;      /* the mailbox that is open, or NULL */
  const char *uidvalidity;  /* its validity value, or NULL */
};
enum action { DO_APPEND, DO_LIST, DO_FETCH, DO_SEARCH, DO_SELECT };
enum action first_action(const struct request *r, const struct connection *c);
