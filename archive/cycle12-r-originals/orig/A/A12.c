#include "harness.h"
#include ENTRY_HEADER
static unsigned char *page;
static void t1(void) { (void)end_of_bytes((uint32_t *)(void *)page, (const uint8_t *)(UINTPTR_MAX - 3), 16); }
static void t2(void) { (void)end_of_words(page, (uint32_t *)(UINTPTR_MAX - 15), 8); }
int main(void) {
    uint32_t w = 0; const uint8_t v[2] = {1, 2};
    page = shared_page();
    EQ(end_of_bytes(&w, v, 2), 2); EQ(w, 1);
    expect_trap("A12-bytes", "3", t1); expect_trap("A12-words", "3", t2);
    FINISH();
}
