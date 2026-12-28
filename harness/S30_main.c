#include <assert.h>
#include <string.h>
#include "journal.h"
struct journal { uint32_t count; uint32_t codes[8]; uint8_t text[8][3]; };
#ifdef NL_HEADER
#include NL_HEADER
#endif
int32_t journal_add(struct journal *j, uint32_t code, const uint8_t *text, size_t size) {
    if (j->count >= 8 || size != 3) return -1;
    j->codes[j->count] = code;
    memcpy(j->text[j->count], text, 3);
    j->count++;
    return 0;
}
uint32_t journal_count(const struct journal *j) { return j->count; }
int main(void) {
    struct journal j = {0};
    uint32_t sales[4] = {5, 120, 2000, 35};
    assert(summarize_sales(&j, sales, 4) == 53);
    assert(j.count == 3 && j.codes[0] == 0 && j.codes[1] == 1 && j.codes[2] == 3);
    assert(!memcmp(j.text[0], "005", 3) && !memcmp(j.text[1], "120", 3) && !memcmp(j.text[2], "035", 3));
    struct journal k = {0};
    assert(summarize_sales(&k, sales, 0) == 0);
    return 0;
}
