#include "harness.h"
int main(void) {
    size_t starts[8] = {0}, sizes[8] = {0};
    CHECK(csv_split("a,\"b,\"\"c\"\"\",", starts, sizes) == 3);
    CHECK(starts[0] == 0 && sizes[0] == 1); CHECK(starts[1] == 3 && sizes[1] == 7); CHECK(starts[2] == 12 && sizes[2] == 0);
    CHECK(csv_split("", starts, sizes) == 1); CHECK(sizes[0] == 0);
    CHECK(csv_split("1,2,3,4,5,6,7,8", starts, sizes) == 8); CHECK(starts[7] == 14 && sizes[7] == 1);
    CHECK(csv_split("1,2,3,4,5,6,7,8,9", starts, sizes) == -2);
    CHECK(csv_split("\"abc", starts, sizes) == -1);
    CHECK(csv_split("\"a\"b", starts, sizes) == -3);
    CHECK(csv_split("a\"b", starts, sizes) == -3);
    FINISH();
}
