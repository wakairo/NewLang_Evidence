#include <stdio.h>
#include <stdlib.h>

void *__real_malloc(size_t size);
void __real_free(void *pointer);
void *__wrap_malloc(size_t size);
void __wrap_free(void *pointer);

static struct {
    void *pointer;
    size_t size;
} requests[8];
static size_t request_count;
static unsigned long fail_mask;

static void settled(void)
{
    for (size_t i = 0; i < request_count; ++i)
        if (requests[i].pointer)
            abort();
}

void *__wrap_malloc(size_t size)
{
    const size_t id = ++request_count;
    if (id > sizeof(requests) / sizeof(requests[0]))
        abort();
    if (id == 1) {
        const char *value = getenv("F2467_FAIL_MASK");
        fail_mask = value ? strtoul(value, NULL, 10) : 0;
        if (atexit(settled))
            abort();
    }
    if (fail_mask & (1UL << (id - 1))) {
        printf("N%zu:%zu\n", id, size);
        return NULL;
    }
    void *pointer = __real_malloc(size);
    if (!pointer)
        abort();
    requests[id - 1].pointer = pointer;
    requests[id - 1].size = size;
    printf("A%zu:%zu\n", id, size);
    return pointer;
}

void __wrap_free(void *pointer)
{
    for (size_t i = 0; i < request_count; ++i) {
        if (requests[i].pointer && requests[i].pointer == pointer) {
            printf("F%zu:%zu\n", i + 1, requests[i].size);
            requests[i].pointer = NULL;
            __real_free(pointer);
            return;
        }
    }
    abort();
}
