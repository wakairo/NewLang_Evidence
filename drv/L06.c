#include "harness.h"
static int32_t edit(const char *initial, const char *commands, uint8_t *out, size_t size, size_t *lines, int32_t *refused) {
    return run_edits((const uint8_t *)initial, strlen(initial), (const uint8_t *)commands, strlen(commands), out, size, lines, refused);
}
int main(void) {
    uint8_t out[64]; size_t lines = 99; int32_t refused = 99;
    const char *expected = "hEEllo, thEErEE\nbyEE\n";
    CHECK(edit("hello world\nbye\n", "I 5 ,\nR world/there\nD 0 1\nI 0 H\nX 1 1\nD 99 1\nU\nU\nR e/EE", out, 64, &lines, &refused) == 21);
    CHECK(memcmp(out, expected, 21) == 0); CHECK(lines == 3); CHECK(refused == 2);
    CHECK(edit("", "", out, 64, &lines, &refused) == 0); CHECK(lines == 1); CHECK(refused == 0);
    CHECK(edit("abc", "", out, 2, &lines, &refused) == -2);
    FINISH();
}
