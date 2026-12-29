#include "record.h"
#include "stub.h"

#include <assert.h>
#include <stdlib.h>
#include <string.h>

size_t src_read(struct src *s, uint8_t *into, size_t count)
{
    size_t remaining = s->size - s->used;
    if (count > remaining)
        count = remaining;
    if (count)
        memcpy(into, s->data + s->used, count);
    s->used += count;
    return count;
}

int main(int argc, char **argv)
{
    assert(argc == 2);
    const int variant = atoi(argv[1]);
    struct src s = {.data = {3, 3, 1, 2, 4}, .size = 5};
    uint32_t weight = 1337;
    size_t limit = 5;
    const char *failure = getenv("P2507_FAIL");
    int expected = 0;
    switch (variant) {
    case 0: expected = failure && !strcmp(failure, "1") ? -3 : 0; break;
    case 1: s.size = 0; expected = 1; break;
    case 2: s.size = 1; expected = -1; break;
    case 3: limit = 2; expected = -2; break;
    case 4: s.size = 4; expected = -1; break;
    default: abort();
    }
    assert(read_record(&s, limit, &weight) == expected);
    assert(weight == (expected == 0 ? 21u : 1337u));
    assert(s.used == (variant == 3 || expected == -3 ? 2 : s.size));
    return 0;
}
