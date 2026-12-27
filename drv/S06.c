#include "harness.h"
int main(void) {
    CHECK(glob_match("main.c", "*.c")); CHECK(!glob_match("main.h", "*.c")); CHECK(glob_match("abc", "a?c"));
    CHECK(glob_match("", "*")); CHECK(!glob_match("ab", "a")); CHECK(!glob_match("", "?")); CHECK(glob_match("aXbXc", "a*b*c"));
    const uint8_t names[] = {'c','a','t','c','a','r','d','o','g','c'};
    CHECK(glob_count(names, 10, 3, "ca?") == 2); CHECK(glob_count(names, 10, 0, "*") == 0); CHECK(glob_count(names, 0, 3, "*") == 0);
    FINISH();
}
