#include "harness.h"
#include ENTRY_HEADER
int main(void) {
    EQ(clamp_level(5, 0, 10), 5); EQ(clamp_level(-5, 0, 10), 0); EQ(clamp_level(50, 0, 10), 10);
    EQ(clamp_level(INT32_MIN, -3, 3), -3); EQ(clamp_level(5, 10, 0), 10);
    EQ(next_ticket(41), 42); EQ(next_ticket(UINT32_MAX), 0);
    EQ(half_up(0), 0); EQ(half_up(7), 4); EQ(half_up(UINT64_MAX) == UINT64_C(9223372036854775808), 1);
    EQ(flip_flag(true), false); EQ(flip_flag(false), true);
    EQ(swap_nibbles(0xa5), 0x5a); EQ(swap_nibbles(0x0f), 0xf0); EQ(swap_nibbles(0xff), 0xff);
    EQ(pages_for(0), 0); EQ(pages_for(1), 1); EQ(pages_for(4096), 1); EQ(pages_for(4097), 2);
    EQ(pages_for(SIZE_MAX) == SIZE_MAX / 4096 + 1, 1);
    FINISH();
}
