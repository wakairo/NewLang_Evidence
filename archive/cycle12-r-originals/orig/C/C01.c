#include "harness.h"
#include ENTRY_HEADER
int main(void) {
    uint8_t d[6]; memset(d, 9, sizeof d);
    EQ(text_copy("abc", d, 6), 3); EQ(memcmp(d, "abc", 4), 0); EQ(d[4], 9);
    EQ(text_copy("longer text", d, 6), 11); EQ(memcmp(d, "longe", 6), 0);
    EQ(text_copy("12345", d, 6), 5); EQ(memcmp(d, "12345", 6), 0);
    EQ(text_copy("", d, 6), 0); EQ(d[0], 0); EQ(d[1], '2');
    d[0] = 7; EQ(text_copy("xyz", d, 0), 3); EQ(d[0], 7);
    EQ(text_copy("xyz", d, 1), 3); EQ(d[0], 0); EQ(d[1], '2');
    d[0] = 7; EQ(text_copy(NULL, d, 6), 0); EQ(d[0], 0); EQ(d[1], '2');
    FINISH();
}
