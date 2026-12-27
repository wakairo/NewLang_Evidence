#include "harness.h"
static const char ledger[] =
    "# day 1\nIN BOLT 100 0.25\nIN NUT 50 0.10\nOUT BOLT 30\nOUT NUT 60\nBACK BOLT 5\nIN GEAR 3 12.50\n"
    "PRICE NUT 0.12\nCOUNT GEAR 2\nLIMIT NUT 60\nOUT WASHER 1\nIN BAD- 1 1.00\nMOVE BOLT\nIN GEAR x 1.00\nOUT GEAR 1 9\n";
static const char expected[] =
    "BOLT         75      0.25        18.75\n"
    "GEAR          2     12.50        25.00\n"
    "NUT          50      0.12         6.00\n"
    "TOTAL 49.75\nMOVED 158 30\nLOW NUT 50 60\n"
    "LINE 5 REASON 7\nLINE 11 REASON 6\nLINE 12 REASON 5\nLINE 13 REASON 1\nLINE 14 REASON 3\nLINE 15 REASON 9\n";
int main(void) {
    uint8_t out[600]; memset(out, 'z', sizeof out);
    int32_t size = close_day((const uint8_t *)ledger, sizeof ledger - 1, out, sizeof out);
    CHECK(size == (int32_t)(sizeof expected - 1)); CHECK(memcmp(out, expected, sizeof expected - 1) == 0); CHECK(out[sizeof expected - 1] == 'z');
    CHECK(close_day((const uint8_t *)"", 0, out, sizeof out) == 21); CHECK(memcmp(out, "TOTAL 0.00\nMOVED 0 0\n", 21) == 0);
    CHECK(close_day((const uint8_t *)ledger, sizeof ledger - 1, out, 10) == -2);
    CHECK(count_rejects((const uint8_t *)ledger, sizeof ledger - 1, 6) == 1);
    FINISH();
}
