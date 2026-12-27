#include "harness.h"
static void expect(const char *text, size_t chars, size_t words, size_t lines, size_t start, size_t size) {
    size_t out[5] = {9, 9, 9, 9, 9};
    text_stats(text, out);
    CHECK(out[0] == chars); CHECK(out[1] == words); CHECK(out[2] == lines); CHECK(out[3] == start); CHECK(out[4] == size);
}
int main(void) {
    expect("the quick  brown\nfox", 20, 4, 2, 4, 5);
    expect("", 0, 0, 0, 0, 0);
    expect("a\n", 2, 1, 1, 0, 1);
    expect(" \n \n", 4, 0, 2, 0, 0);
    FINISH();
}
