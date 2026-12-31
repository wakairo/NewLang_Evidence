#include <stdint.h>
#include <stddef.h>
#include <stdio.h>
#include <stdlib.h>

uint32_t pilot_probe(uint32_t old, uint32_t next, uint64_t n);
void *__real_calloc(size_t, size_t);
void *__real_malloc(size_t);
void __real_free(void *);
static uint64_t role, fail_role;
static size_t live;
static uintptr_t seen[4];
static unsigned count;

void pilot_alloc_role(uint64_t value) { role = value; }

static void *track(void *pointer)
{
    if (pointer != NULL && count < 4) {
        seen[count++] = (uintptr_t)pointer;
        ++live;
    }
    return pointer;
}

static int reject(void)
{
    const int fail = fail_role != 0 && role == fail_role;
    role = 0;
    return fail;
}

void *__wrap_calloc(size_t count, size_t size)
{
    return reject() ? NULL : track(__real_calloc(count, size));
}

void *__wrap_malloc(size_t size)
{
    return reject() ? NULL : track(__real_malloc(size));
}

void __wrap_free(void *pointer)
{
    for (unsigned i = 0; pointer != NULL && i < count; ++i) {
        if (seen[i] == (uintptr_t)pointer) {
            seen[i] = 0;
            --live;
            break;
        }
    }
    __real_free(pointer);
}

int main(void)
{
    for (uint64_t fail = 0; fail <= 2; ++fail) {
        fail_role = fail;
        count = 0;
        const uint32_t result = pilot_probe(7, 39, 13);
        printf("failure-role=%llu result=%u allocations=%u live=%zu\n",
               (unsigned long long)fail, result, count, live);
        if (result != (fail ? 7u : 39u) || live || count != (fail ? fail - 1 : 2))
            return 1;
    }
    return 0;
}
