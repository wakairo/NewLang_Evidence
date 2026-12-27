#include "harness.h"
static void good(const char *text, int32_t expected) { int32_t v = 77; CHECK(parse_i32(text, &v) == 0); CHECK(v == expected); }
static void bad(const char *text, uint8_t reason) { int32_t v = 77; CHECK(parse_i32(text, &v) == reason); CHECK(v == 77); }
int main(void) {
    good("0", 0); good("+7", 7); good("-15", -15); good("2147483647", 2147483647); good("-2147483648", INT32_MIN);
    bad("", 1); bad("-", 1); bad("12x", 2); bad("--1", 2); bad("2147483648", 3); bad("-2147483649", 3); bad("99999999999", 3);
    FINISH();
}
