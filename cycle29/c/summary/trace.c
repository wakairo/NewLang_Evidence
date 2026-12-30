#include <assert.h>
#include <stdio.h>
#include <stdlib.h>

void *__real_calloc(size_t count, size_t size);
void __real_free(void *pointer);

static void *allocation[2];
static unsigned calls;

void *__wrap_calloc(size_t count, size_t size)
{
    const char *mode = getenv("PANK_GROW_FAIL");
    const unsigned attempt = ++calls;
    assert(attempt <= 2);
    if (mode && (unsigned)strtoul(mode, NULL, 10) == attempt) {
        printf("N%u:%zu\n", attempt, count * size);
        return NULL;
    }
    void *pointer = __real_calloc(count, size);
    assert(pointer);
    allocation[attempt - 1] = pointer;
    printf("A%u:%zu\n", attempt, count * size);
    return pointer;
}

void __wrap_free(void *pointer)
{
    unsigned index = 0;
    for (; index < calls && allocation[index] != pointer; ++index) {
    }
    assert(pointer && index < calls);
    allocation[index] = NULL;
    printf("F%u\n", index + 1);
    __real_free(pointer);
}
