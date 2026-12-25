#include "harness.h"
#include ENTRY_HEADER
int main(void) {
    int16_t v[5] = {5, -3, 300, 101, 100};
    EQ(count_above(v, 5, 100), 2);
    EQ(cap_samples(v, 4, 100), 2);
    EQ(v[0], 5); EQ(v[1], -3); EQ(v[2], 100); EQ(v[3], 100); EQ(v[4], 100);
    EQ(count_above(v, 5, 100), 0); EQ(count_above(v, 5, 99), 3); EQ(count_above(v, 5, INT16_MIN), 5);
    EQ(cap_samples(v, 0, -100), 0); EQ(v[0], 5);
    EQ(cap_samples(v + 1, 1, -4), 1); EQ(v[0], 5); EQ(v[1], -4); EQ(v[2], 100);
    FINISH();
}
