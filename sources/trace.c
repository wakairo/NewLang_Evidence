#include <stdio.h>
#include <stdlib.h>

void *__real_malloc(size_t n);
void *__real_calloc(size_t n, size_t width);
void *__real_aligned_alloc(size_t alignment, size_t size);
void __real_free(void *pointer);

static unsigned calls;
static unsigned fail_at;
static void *live[31];

static void finish(void)
{
    for (unsigned i = 1; i <= calls; ++i)
        if (live[i])
            abort();
    fputc('\n', stderr);
}

static unsigned next(void)
{
    if (!calls) {
        const char *const setting = getenv("TRACK_F_FAIL_AT");
        if (setting)
            fail_at = (unsigned)strtoul(setting, NULL, 10);
        if (atexit(finish))
            abort();
        fputs("TRACK_F", stderr);
    }
    if (++calls >= sizeof(live) / sizeof(*live))
        abort();
    return calls;
}

static void *record(unsigned id, void *pointer)
{
    live[id] = pointer;
    fprintf(stderr, " %c%u", pointer ? 'A' : 'N', id);
    if (!pointer && id != fail_at)
        abort();
    return pointer;
}

void *__wrap_malloc(size_t n)
{
    const unsigned id = next();
    return record(id, id == fail_at ? NULL : __real_malloc(n));
}

void *__wrap_calloc(size_t n, size_t width)
{
    const unsigned id = next();
    return record(id, id == fail_at ? NULL : __real_calloc(n, width));
}

void *__wrap_aligned_alloc(size_t alignment, size_t size)
{
    const unsigned id = next();
    return record(id, id == fail_at ? NULL : __real_aligned_alloc(alignment, size));
}

void __wrap_free(void *pointer)
{
    if (pointer) {
        unsigned id = 1;
        while (id <= calls && live[id] != pointer)
            ++id;
        if (id > calls)
            abort();
        live[id] = NULL;
        fprintf(stderr, " F%u", id);
    }
    __real_free(pointer);
}
