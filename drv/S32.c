#include "harness.h"
static void expect(const char *text, uint8_t code, size_t place) { size_t at = 77; CHECK(check_brackets(text, &at) == code); CHECK(at == place); }
int main(void) {
    expect("", 0, 77); expect("a(b)[c]{d}", 0, 77); expect("([{}])", 0, 77);
    expect("(]", 1, 1); expect("((", 2, 1); expect(")", 1, 0);
    FINISH();
}
