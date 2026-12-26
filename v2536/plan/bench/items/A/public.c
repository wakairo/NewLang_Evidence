#include "page.h"
int main(void)
{
  for(int k = 0; k < 4; k++) for(int r = 0; r < 20; r++) {
    struct made m = make(1024, 0, 8, 10, k, 0, 0); CHECK(m.data);
    CHECK(run(&m, 0) == 0); CHECK(!memcmp(m.data, m.want, (size_t)m.usable)); drop(&m);
  }
  puts("public tests passed");
}
