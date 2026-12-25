#include "harness.h"
#include ENTRY_HEADER
int main(void) {
    uint32_t v[3] = {8, 9, 10};
    EQ(first_or(NULL, 0, 1, 2), 1); EQ(first_or(NULL, 3, 1, 2), 1);
    EQ(first_or(v, 0, 1, 2), 2); EQ(first_or(v, 3, 1, 2), 8); EQ(first_or(v + 2, 1, 1, 2), 10);
    EQ(clear_all(NULL, 0), 0); EQ(clear_all(NULL, SIZE_MAX), 0);
    EQ(clear_all(v, 0), 1); EQ(v[0], 8);
    EQ(clear_all(v, 2), 2); EQ(v[0], 0); EQ(v[1], 0); EQ(v[2], 10);
    FINISH();
}
