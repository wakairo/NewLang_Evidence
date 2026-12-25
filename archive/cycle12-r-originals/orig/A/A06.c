#include "harness.h"
#include ENTRY_HEADER
int main(void) {
    uint32_t m = 99, s = 99; int32_t q = 1234; uint8_t c = 250; const uint8_t five = 5, one = 1, none = 0;
    split_seconds(3725, &m, &s); EQ(m, 62); EQ(s, 5);
    split_seconds(0, &m, &s); EQ(m, 0); EQ(s, 0);
    EQ(safe_divide(7, 0, &q), false); EQ(q, 1234);
    EQ(safe_divide(INT32_MIN, -1, &q), false); EQ(q, 1234);
    EQ(safe_divide(-7, 2, &q), true); EQ(q, -3);
    EQ(safe_divide(9, -1, &q), true); EQ(q, -9);
    EQ(safe_divide(INT32_MIN, 1, &q), true); EQ(q == INT32_MIN, 1);
    EQ(bump(&c, &five), true); EQ(c, 255); EQ(bump(&c, &one), false); EQ(c, 255); EQ(bump(&c, &none), true); EQ(c, 255);
    FINISH();
}
