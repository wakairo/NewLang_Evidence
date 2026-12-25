#include "harness.h"
#include ENTRY_HEADER
int main(void) {
    const uint8_t h[4] = {255, 255, 255, 255}, g[4] = {1, 2, 3, 4};
    uint32_t w[4] = {1, 70000, 3, 4}; uint8_t key[5] = {9, 9, 9, 9, 9}; const uint8_t src[5] = {10, 20, 30, 40, 50};
    EQ(header_sum(h), 1020); EQ(header_sum(g), 10);
    reverse_words(w); EQ(w[0], 3); EQ(w[1], 70000); EQ(w[2], 1); EQ(w[3], 4);
    EQ(load_key(key, src, 3), false); EQ(key[0], 9);
    EQ(load_key(key, src + 1, 4), true);
    EQ(key[0], 20); EQ(key[1], 30); EQ(key[2], 40); EQ(key[3], 50); EQ(key[4], 9);
    FINISH();
}
