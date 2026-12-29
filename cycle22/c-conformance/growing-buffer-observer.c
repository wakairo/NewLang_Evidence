#include "growing-buffer.h"
#include <assert.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>

static bool observing;
static size_t fail_at, attempts, releases;
static size_t requested[2], order[2];
static void *live[2];

void *__real_calloc(size_t count, size_t size);
void __real_free(void *allocation);

void *__wrap_calloc(size_t count, size_t size)
{
    if (!observing)
        return __real_calloc(count, size);
    assert(attempts < 2 && size == sizeof(uint8_t));
    requested[attempts++] = count;
    if (attempts == fail_at)
        return NULL;
    void *const granted = __real_calloc(count, size);
    assert(granted && granted != live[0]);
    live[attempts - 1] = granted;
    return granted;
}

void __wrap_free(void *allocation)
{
    if (observing) {
        assert(allocation && releases < 2);
        if (live[0] == allocation) {
            order[releases++] = 1;
            live[0] = NULL;
        } else {
            assert(live[1] == allocation);
            order[releases++] = 2;
            live[1] = NULL;
        }
    }
    __real_free(allocation);
}

static void exercise(size_t rejected, uint8_t answer, size_t calls, size_t frees)
{
    assert(!live[0] && !live[1]);
    fail_at = rejected;
    attempts = 0;
    releases = 0;
    observing = true;
    const uint8_t actual = append_three();
    observing = false;
    assert(actual == answer && attempts == calls && releases == frees);
    assert(requested[0] == 1);
    if (calls == 2)
        assert(requested[1] == 4);
    for (size_t i = 0; i < releases; ++i)
        assert(order[i] == i + 1);
    assert(!live[0] && !live[1]);
    printf("fail_at=%zu appended=%u attempts=%zu releases=%zu\n", rejected,
           (unsigned)actual, attempts, releases);
}

int main(void)
{
    exercise(0, 3, 2, 2);
    exercise(1, 0, 1, 0);
    exercise(2, 1, 2, 1);
    return 0;
}
