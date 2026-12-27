#include "harness.h"
int main(void) {
    const int32_t a[] = {1, 3, 3, 3, 8};
    size_t first = 9, past = 9;
    CHECK(equal_range(a, 5, 3, &first, &past)); CHECK(first == 1 && past == 4);
    CHECK(!equal_range(a, 5, 4, &first, &past)); CHECK(first == 4 && past == 4);
    CHECK(!equal_range(a, 5, 9, &first, &past)); CHECK(first == 5 && past == 5);
    CHECK(!equal_range(a, 0, 1, &first, &past)); CHECK(first == 0 && past == 0);
    CHECK(nearest(NULL, 0, 4, -1) == -1); CHECK(nearest(a, 0, 4, -1) == -1);
    CHECK(nearest(a, 5, 4, -1) == 8); CHECK(nearest(a, 5, 9, -1) == 8); CHECK(nearest(a, 5, 0, -1) == 1);
    FINISH();
}
