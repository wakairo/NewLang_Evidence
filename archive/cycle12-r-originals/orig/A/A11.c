#include "harness.h"
#include ENTRY_HEADER
static unsigned char *page;
static void t1(void) { (void)size_of_bytes((uint32_t *)(void *)page, page + 64, (size_t)PTRDIFF_MAX + 1); }
static void t2(void) { (void)size_of_words(page, (const uint32_t *)(void *)(page + 64), SIZE_MAX / 4 + 2); }
static void t3(void) { (void)size_of_maybe(page, (uint64_t *)(void *)(page + 64), SIZE_MAX / 8 + 2); }
static void t4(void) { (void)size_of_maybe(page, (uint64_t *)(void *)(page + 64), (size_t)PTRDIFF_MAX / 8 + 1); }
int main(void) {
    uint8_t w = 0; const uint32_t v[2] = {1, 2};
    page = shared_page();
    EQ(size_of_words(&w, v, 2), 2); EQ(size_of_maybe(&w, NULL, SIZE_MAX), 0);
    expect_trap("A11-bytes", "2", t1); expect_trap("A11-words-wrap", "2 or 3", t2);
    expect_trap("A11-option-wrap", "2 or 3", t3); expect_trap("A11-option-edge", "2", t4);
    FINISH();
}
