#include "harness.h"
int main(void) {
    CHECK(compare_names(" Alice", "alice  ") == 0);
    CHECK(compare_names("bob", "Carol") == -1);
    CHECK(compare_names("abc", "ab") == 1);
    CHECK(compare_names("   ", "") == 0);
    CHECK(compare_names("a_", "aB") == -1);
    CHECK(compare_names("a b", "ab") == -1);
    FINISH();
}
