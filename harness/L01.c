#include PANK_HEADER
#include <assert.h>
#include <stdio.h>
#include <string.h>
int main(void) {
    const char *text =
        "# opening stock\n" "item 1001 15\n" "item 1002 40\n" "item 990 5\n"
        "in W1 1001 50\n" "in W2 1002 30\n" "out W1 1001 20\n" "move W1 W3 1001 25\n"
        "out W1 1001 9\n" "in W4 1001 1\n" "in W1 7777 1\n" "item 1001 3\n"
        "in W1 10x1 4\n" "count W3 990 4\n" "\n" "out W2 1002\n"
        "move W2 W2 1002 5\n" "sell W1 1001 1\n" "in W1 1001 2 extra\n";
    const char *want =
        "item 990 W1=0 W2=0 W3=4 total 4\n"
        "item 1001 W1=5 W2=0 W3=25 total 30\n"
        "item 1002 W1=0 W2=30 W3=0 total 30\n"
        "place W1 5\n" "place W2 30\n" "place W3 29\n"
        "order 990 need 1\n" "order 1002 need 10\n"
        "largest I 1001 50 5\n"
        "line 9 reason 8 5\n" "line 10 reason 4 0\n" "line 11 reason 6 7777\n"
        "line 12 reason 7 1001\n" "line 13 reason 3 0\n" "line 16 reason 2 0\n"
        "line 17 reason 4 0\n" "line 18 reason 1 0\n" "line 19 reason 5 0\n";
    uint8_t out[1000] = {0};
    size_t used = 99;
    uint64_t units = 99;
    int32_t shorts = run_ledger((const uint8_t *)text, strlen(text), 10, out, sizeof out, &used, &units);
    assert(shorts == 2);
    assert(units == 64);
    assert(used == strlen(want));
    assert(memcmp(out, want, used) == 0);
    puts("ok");
    return 0;
}
