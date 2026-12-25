#include "harness.h"
#include ENTRY_HEADER
int main(void) {
    uint8_t a[6] = {1, 2, 3, 4, 5, 6}, b[6] = {1, 2, 3, 4, 5, 6}, d[4] = {1, 2, 3, 4};
    uint32_t t[3] = {1, 2, UINT32_MAX};
    EQ(copy_forward(a + 1, 5, a, 5), 5);
    EQ(a[0], 1); EQ(a[1], 1); EQ(a[2], 1); EQ(a[3], 1); EQ(a[4], 1); EQ(a[5], 1);
    EQ(copy_forward(b, 4, b + 2, 4), 4);
    EQ(b[0], 3); EQ(b[1], 4); EQ(b[2], 5); EQ(b[3], 6); EQ(b[4], 5); EQ(b[5], 6);
    EQ(copy_forward(d, 2, d, 4), 2); EQ(d[0], 1); EQ(d[1], 2); EQ(d[2], 3);
    EQ(add_into(t, 3, t, 3), true); EQ(t[0], 2); EQ(t[1], 4); EQ(t[2], UINT32_MAX - 1);
    EQ(add_into(t + 1, 2, t, 2), true); EQ(t[0], 2); EQ(t[1], 6); EQ(t[2], 4);
    EQ(add_into(t, 3, t, 2), false); EQ(t[0], 2);
    FINISH();
}
