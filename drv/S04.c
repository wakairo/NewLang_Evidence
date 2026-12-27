#include "harness.h"
static void expect(uint32_t n, bool hex, const char *text) {
    uint8_t out[12]; memset(out, 'z', sizeof out);
    size_t size = format_u32(n, hex, out, sizeof out);
    CHECK(size == strlen(text)); CHECK(memcmp(out, text, strlen(text)) == 0); CHECK(out[strlen(text)] == 'z');
}
int main(void) {
    expect(0, false, "0"); expect(4294967295u, false, "4294967295"); expect(1070, false, "1070");
    expect(0, true, "0"); expect(4294967295u, true, "ffffffff"); expect(0xa0b, true, "a0b");
    uint8_t small[2] = {'z', 'z'};
    CHECK(format_u32(255, false, small, 2) == 0); CHECK(small[0] == 'z' && small[1] == 'z');
    CHECK(format_u32(255, true, small, 2) == 2); CHECK(small[0] == 'f' && small[1] == 'f');
    FINISH();
}
