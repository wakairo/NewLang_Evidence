#include "harness.h"
#include ENTRY_HEADER
int main(void) {
    const uint8_t in[4] = {0x00, 0x9a, 0xff, 0x10}; uint8_t t[9]; size_t n = 77;
    memset(t, 1, sizeof t);
    EQ(hex_encode(in, 4, t, 7, &n), false); EQ(n, 0); EQ(t[0], 1);
    EQ(hex_encode(in, 4, t, 9, &n), true); EQ(n, 8); EQ(memcmp(t, "009aff10", 8), 0); EQ(t[8], 1);
    EQ(hex_encode(in + 1, 1, t, 2, &n), true); EQ(n, 2); EQ(memcmp(t, "9a9a", 4), 0);
    n = 5; EQ(hex_encode(in, 0, t, 0, &n), true); EQ(n, 0);
    FINISH();
}
