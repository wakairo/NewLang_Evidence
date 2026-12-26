#include "../test.h"
static void t(const char *s, const char *w) { char *q = quote(s); CHECK(q && !strcmp(q, w)); free(q); }
int main(void)
{
  t("", ""); t("name", "name"); t("a\"b\\c", "a\\\"b\\\\c");
#if AFTER
  t("a\nb", "a%0ab");
#endif
  puts("public tests passed");
}
