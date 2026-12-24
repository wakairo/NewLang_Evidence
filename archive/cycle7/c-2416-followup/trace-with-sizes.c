/* Print every request and release of the generated program in order. */
#include <stddef.h>
#include <stdio.h>
#include <stdlib.h>

void *__real_malloc(size_t);
void __real_free(void *);
void *__wrap_malloc(size_t);
void __wrap_free(void *);

static struct {
    void *memory;
    long request;
    size_t size;
} live[256];
static long requests;

static long setting(const char *name)
{
    const char *const text = getenv(name);
    return text ? strtol(text, NULL, 10) : 0;
}

void *__wrap_malloc(size_t size)
{
    const long fail = setting("P2429_FAIL");
    ++requests;
    if (fail &&
        (requests == fail || (requests > fail && setting("P2429_LATER")))) {
        printf("N%ld:%zu ", requests, size);
        return NULL;
    }
    for (size_t i = 0; i < sizeof(live) / sizeof(*live); ++i) {
        if (live[i].memory)
            continue;
        live[i].memory = __real_malloc(size);
        live[i].request = requests;
        live[i].size = size;
        if (!live[i].memory)
            abort();
        printf("A%ld:%zu ", requests, size);
        return live[i].memory;
    }
    abort();
}

void __wrap_free(void *memory)
{
    for (size_t i = 0; i < sizeof(live) / sizeof(*live); ++i) {
        if (!memory || live[i].memory != memory)
            continue;
        printf("F%ld:%zu ", live[i].request, live[i].size);
        live[i].memory = NULL;
        __real_free(memory);
        return;
    }
    abort();
}
