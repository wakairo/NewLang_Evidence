#include "harness.h"
static const char script[] = "let x = 3; let y = x * (4 + 2) - 5; print y; print y > 10 ? y % 4 : -y; print x == 3;";
static void stops(const char *text, uint8_t code, size_t place, size_t printed_count) {
    int64_t out[1]; size_t printed = 99, at = 99;
    CHECK(run_script(text, out, 1, &printed, &at) == code); CHECK(at == place); CHECK(printed == printed_count);
}
int main(void) {
    int64_t out[4] = {0}; size_t printed = 99, at = 99;
    CHECK(run_script(script, out, 4, &printed, &at) == 0); CHECK(printed == 3 && at == 0);
    CHECK(out[0] == 13); CHECK(out[1] == 1); CHECK(out[2] == 1);
    stops("print 1 / 0;", 6, 8, 0); stops("let a = 1", 3, 9, 0); stops("print zz;", 5, 6, 0);
    stops("print 9000000000000000000 + 9000000000000000000;", 7, 26, 0); stops("print 2 $ 3;", 1, 8, 0);
    stops("print 1; print 2;", 8, 9, 1);
    CHECK(count_tokens(script) == 39); CHECK(count_tokens("$") == 0);
    FINISH();
}
