#include "harness.h"
#include ENTRY_HEADER
static unsigned char *page;
#define ODD(type, off) ((type *)((uintptr_t)page + (off)))
static void t1(void) { (void)align_words(page, ODD(const uint32_t, 65), 2); }
static void t2(void) { (void)align_value(page, ODD(const uint64_t, 68)); }
static void t3(void) { align_out(page, ODD(int16_t, 67)); }
static void t4(void) { (void)align_block(page, ODD(const uint32_t, 66)); }
int main(void) {
    uint8_t w = 0; const uint32_t v[2] = {1, 2}; const uint64_t big = 9; int16_t o = 0;
    page = shared_page();
    EQ(align_words(&w, v, 2), 2); EQ(align_value(&w, &big), true); EQ(align_value(&w, NULL), false);
    align_out(&w, &o); EQ(o, -3); EQ(align_block(&w, v), 2);
    EQ(align_words(&w, ODD(const uint32_t, 65), 0), 0); /* length zero is not checked for alignment */
    expect_trap("A14-span", "5", t1); expect_trap("A14-option-value", "5", t2);
    expect_trap("A14-write-ref", "5", t3); expect_trap("A14-array", "5", t4);
    FINISH();
}
