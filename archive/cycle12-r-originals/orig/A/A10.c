#include "harness.h"
#include ENTRY_HEADER
#define P shared_page_now
static unsigned char *shared_page_now;
static void t1(void) { (void)note_span(P, NULL, 3); }
static void t2(void) { (void)note_span(P, NULL, 0); }
static void t3(void) { (void)note_out(P, NULL, 0); }
static void t4(void) { (void)note_ref(P, NULL); }
static void t5(void) { note_array(P, NULL); }
static void t6(void) { (void)note_text(P, NULL); }
static void t7(void) { const uint32_t v = 1; (void)note_ref(NULL, &v); }
int main(void) {
    uint8_t w = 0; const uint16_t two[2] = {1, 2}; uint32_t b[2] = {0, 6};
    P = shared_page();
    EQ(note_span(&w, two, 2), 2); EQ(w, 1); note_array(&w, b); EQ(b[0], 5); EQ(b[1], 6); EQ(note_text(&w, "ab"), 2);
    expect_trap("A10-span-null-len3", "1", t1); expect_trap("A10-span-null-len0", "1", t2);
    expect_trap("A10-write-span-null-len0", "1", t3); expect_trap("A10-ref-null", "1", t4);
    expect_trap("A10-array-null", "1", t5); expect_trap("A10-cstr-null", "1", t6);
    expect_trap("A10-write-ref-null", "1", t7);
    FINISH();
}
