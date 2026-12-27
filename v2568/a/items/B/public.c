#include "../test.h"
int main(void)
{
  char b[8]; struct sender s = { { "hello world", 11 }, { "body", 4 }, 0 };
  CHECK(send_more(&s, b, 8) == 8 && !memcmp(b, "hello wo", 8)); CHECK(send_more(&s, b, 8) == 3 && !memcmp(b, "rld", 3));
  CHECK(send_more(&s, b, 8) == 4 && !memcmp(b, "body", 4)); CHECK(send_more(&s, b, 8) == 0);
#if AFTER
  struct sender t = { { "hello world", 11 }, { 0, 0 }, 4 };
  CHECK(send_more(&t, b, 8) == 4 && !memcmp(b, "hell", 4)); CHECK(send_more(&t, b, 8) == 4 && !memcmp(b, "o wo", 4)); CHECK(send_more(&t, b, 8) == 3); CHECK(send_more(&t, b, 8) == 0);
#endif
  puts("public tests passed");
}
