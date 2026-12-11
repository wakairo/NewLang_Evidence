#define _POSIX_C_SOURCE 200809L
#include <errno.h>
#include <execinfo.h>
#include <fcntl.h>
#include <stdbool.h>
#include <stdio.h>
#include <stdlib.h>
#include <unistd.h>

void *__libc_malloc(size_t);
void *__libc_calloc(size_t, size_t);
void *__libc_realloc(void *, size_t);
int __real_main(int, char **);

static bool active;
static size_t count, failure;
static int depth, slot;
static void *frames[20];
static const char *allocation_kind;

static bool injected(const char *kind)
{
    if (!active || ++count != failure)
        return false;
    active = false;
    allocation_kind = kind;
    depth = backtrace(frames, sizeof(frames) / sizeof(frames[0]));
    active = true;
    errno = ENOMEM;
    return true;
}

void *malloc(size_t size)
{
    return injected("malloc") ? NULL : __libc_malloc(size);
}

void *calloc(size_t count, size_t width)
{
    return injected("calloc") ? NULL : __libc_calloc(count, width);
}

void *realloc(void *ptr, size_t size)
{
    return injected("realloc") ? NULL : __libc_realloc(ptr, size);
}

int __wrap_main(int argc, char **argv)
{
    const char *path = getenv("P2193_ALLOCATION_RECEIPT");
    const char *ordinal = getenv("P2193_ALLOCATION_ORDINAL");
    if (!path || !ordinal || (slot = open(path, O_WRONLY | O_CREAT | O_TRUNC, 0600)) < 0)
        return 125;
    failure = strtoul(ordinal, NULL, 10);
    void *warm[1];
    (void)backtrace(warm, 1);
    active = true;
    int result = __real_main(argc, argv);
    active = false;
    dprintf(slot, "status=%d allocations=%zu requested=%zu reached=%d kind=%s\n",
            result, count, failure, depth != 0, allocation_kind ? allocation_kind : "-");
    if (depth)
        backtrace_symbols_fd(frames, depth, slot);
    if (close(slot) != 0)
        return 125;
    return result;
}
