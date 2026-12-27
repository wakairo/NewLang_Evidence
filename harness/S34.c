#include "sink.h"
#include PANK_HEADER
#include <assert.h>
#include <stdio.h>
bool sink_put(struct sink *s, size_t position, int32_t value) {
    if (s->count >= s->limit) return false;
    s->position[s->count] = position;
    s->value[s->count] = value;
    s->count++;
    return true;
}
void sink_note(struct sink *s, const uint8_t *text, size_t size) {
    s->notes += size > 0 && text[0] == 'f';
    s->note_size = size;
}
int main(void) {
    const int32_t values[5] = {3, 9, 10, -4, 12};
    struct sink big = {.limit = 8}, small = {.limit = 1};
    size_t written = 99;
    assert(report_high(&big, values, 5, 9, &written));
    assert(written == 2 && big.count == 2);
    assert(big.position[0] == 2 && big.value[0] == 10);
    assert(big.position[1] == 4 && big.value[1] == 12);
    assert(!report_high(&small, values, 5, 9, &written));
    assert(written == 0 && small.count == 1);
    assert(small.notes == 1 && small.note_size == 4);
    puts("ok");
    return 0;
}
