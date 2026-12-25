#include "harness.h"
#include ENTRY_HEADER
int main(void) {
    uint32_t v = 7;
    EQ(parse_u32(NULL, &v), 1); EQ(parse_u32("", &v), 2); EQ(parse_u32("12x", &v), 2); EQ(parse_u32("-1", &v), 2);
    EQ(parse_u32("4294967296", &v), 3); EQ(parse_u32("42949672950", &v), 3); EQ(parse_u32("99999999999999999999", &v), 3); EQ(v, 7);
    EQ(parse_u32("0", &v), 0); EQ(v, 0); EQ(parse_u32("0042", &v), 0); EQ(v, 42);
    EQ(parse_u32("4294967295", &v), 0); EQ(v == UINT32_MAX, 1);
    EQ(parse_u32("4294967289", &v), 0); EQ(v == UINT32_C(4294967289), 1);
    EQ(parse_u32("4294967290", &v), 0); EQ(v == UINT32_C(4294967290), 1);
    FINISH();
}
