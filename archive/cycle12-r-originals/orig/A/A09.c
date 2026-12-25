#include "harness.h"
#include ENTRY_HEADER
int main(void) {
    uint32_t w[4] = {1, 2, 3, 4}; size_t n = 55, v = 42;
    /* The optional value lies inside the written range: read once, before the body. */
    fill_from(w, 3, &w[1], &n); EQ(w[0], 2); EQ(w[1], 2); EQ(w[2], 2); EQ(w[3], 4); EQ(n, 3);
    fill_from(w, 3, NULL, &n); EQ(n, 0); EQ(w[0], 2);
    EQ(echo_through(&v, &v), 42); EQ(v, 7);
    EQ(echo_through(NULL, &v), 0);
    uint32_t z[4] = {1, 2, 3, 4};
    EQ(mark_pair(z, 2, &z[2]), 2); EQ(z[1], 2); EQ(z[2], 9); EQ(z[3], 4);  /* touching, after  */
    EQ(mark_pair(z + 1, 3, &z[0]), 3); EQ(z[0], 9); EQ(z[1], 2);           /* touching, before */
    z[3] = 4; EQ(mark_pair(&z[3], 0, &z[3]), 0); EQ(z[3], 9);              /* length zero      */
    EQ(same_value(&z[1], &z[1]), true); EQ(same_value(&z[1], &z[3]), false);
    FINISH();
}
