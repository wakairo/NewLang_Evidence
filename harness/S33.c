#include PANK_HEADER
#include <assert.h>
#include <stdio.h>
#include <string.h>
int main(void) {
    uint8_t out[32] = {0};
    uint8_t tiny[4] = {0};
    size_t used = 99;
    assert(url_encoded_size("a b/\xC3\xA9") == 14);
    assert(url_encode("a b/\xC3\xA9", out, sizeof out, &used));
    assert(used == 14);
    assert(memcmp(out, "a%20b%2F%C3%A9", 14) == 0);
    assert(!url_encode("a b/", tiny, sizeof tiny, &used));
    assert(used == 0);
    assert(url_checksum(NULL, 0) == 0);
    assert(url_checksum((const uint8_t *)"ab", 2) == 5863208u);
    puts("ok");
    return 0;
}
