#include "harness.h"
#include ENTRY_HEADER
static uint32_t *w;
static void t1(void) { (void)total_into(w, 4, &w[3]); }
static void t2(void) { split_into(&w[1], &w[1], 12345); }
static void t3(void) { (void)seal(&w[2], &w[3], 2); }
static void t4(void) { (void)seal(&w[2], w, 3); }
static void t5(void) { mirror(&w[5], &w[5]); }
int main(void) {
    uint32_t v[6] = {1, 2, 3, 4, 5, 6};
    w = (uint32_t *)(void *)shared_page();
    EQ(total_into(v, 3, &v[3]), 3); EQ(v[3], 77); EQ(v[2], 3);
    split_into(&v[0], &v[1], 12345); EQ(v[0], 345); EQ(v[1], 12);
    EQ(seal(&v[1], &v[3], 3), 3); EQ(v[2], 88); EQ(v[1], 12); EQ(v[3], 77);
    mirror(&v[4], &v[5]); EQ(v[5], 5);
    expect_trap("A13-ref-in-span", "4", t1); expect_trap("A13-two-refs", "4", t2);
    expect_trap("A13-array-tail", "4", t3); expect_trap("A13-array-head", "4", t4);
    expect_trap("A13-read-write-ref", "4", t5);
    FINISH();
}
