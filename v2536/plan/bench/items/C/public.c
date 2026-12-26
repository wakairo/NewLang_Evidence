#include "model.h"
int main(void)
{
  struct connection c = { "INBOX", "17" }; struct request r = { .mailbox = "INBOX", .uid = "3" };
  CHECK(first_action(&r, &c) == DO_FETCH); r.uidvalidity = "18"; CHECK(first_action(&r, &c) == DO_SELECT); r.uidvalidity = "17"; CHECK(first_action(&r, &c) == DO_FETCH);
  r.mailbox = "work"; CHECK(first_action(&r, &c) == DO_SELECT); r.mailbox = NULL; CHECK(first_action(&r, &c) == DO_LIST);
  r.mailbox = "inbox"; CHECK(first_action(&r, &c) == (AFTER ? DO_FETCH : DO_SELECT)); r.upload = true; CHECK(first_action(&r, &c) == DO_APPEND);
  puts("public tests passed");
}
