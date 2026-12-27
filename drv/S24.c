#include "harness.h"
int main(void) {
    uint8_t r[16] = {0};
    const uint8_t expected[16] = {1, 2, 3, 4, 0x11, 0x22, 0x33, 0x44, 0x55, 0x66, 0x77, 0x88, 0xAB, 0xCD, 0x03, 0xE6};
    record_encode(0x01020304u, UINT64_C(0x1122334455667788), 0xABCD, r);
    CHECK(memcmp(r, expected, 16) == 0);
    uint32_t id = 7; uint64_t at = 7; uint16_t value = 7;
    r[5] ^= 1; CHECK(!record_decode(r, &id, &at, &value)); CHECK(id == 7 && at == 7 && value == 7);
    r[5] ^= 1; CHECK(record_decode(r, &id, &at, &value));
    CHECK(id == 0x01020304u && at == UINT64_C(0x1122334455667788) && value == 0xABCD);
    FINISH();
}
