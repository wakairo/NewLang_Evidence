#include PANK_HEADER
#include <assert.h>
#include <stdio.h>
#include <string.h>
int main(void) {
    const char *csv =
        "date,region,quantity,price\n"
        "2026-01-05,North,10,250\n"
        "2026-01-19,\"South, lower\",4,1000\n"
        "2026-02-02,North,3,250\n"
        "2026-01-30,North,2,300\n"
        "2026-02-11,\"The \"\"Hill\"\"\",1,9000\n"
        "2026-13-01,North,1,1\n"
        "2026-02-12,South,x,5\n"
        "2026-02-12,South,5\n"
        "2026-02-13,\"South, lower\",6,1000\n"
        "2026-02-14,\"open,1,1";
    const char *want =
        "\"The \"\"Hill\"\"\",202602,1,9000\n"
        "\"South, lower\",202602,6,6000\n"
        "\"South, lower\",202601,4,4000\n"
        "\"North\",202601,12,3100\n"
        "\"North\",202602,3,750\n";
    uint8_t out[400] = {0};
    size_t written = 99;
    uint32_t rejected = 99;
    bool ok = summarize_sales((const uint8_t *)csv, strlen(csv), out, sizeof out, &written, &rejected);
    assert(ok);
    assert(rejected == 4);
    assert(written == strlen(want));
    assert(memcmp(out, want, written) == 0);
    puts("ok");
    return 0;
}
