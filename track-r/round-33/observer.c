#define _POSIX_C_SOURCE 200112L
#include <stdbool.h>
#include <errno.h>
#include <inttypes.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>

uint32_t r33_run(bool choose_left, bool other_left);

void *__real_malloc(size_t bytes);
void *__real_calloc(size_t count, size_t bytes);
void *__real_aligned_alloc(size_t alignment, size_t bytes);
int __real_posix_memalign(void **location, size_t alignment, size_t bytes);
void __real_free(void *address);

enum { CAPACITY = 64 };

struct event {
    const char *kind;
    unsigned attempt;
};

struct backing {
    uintptr_t address;
    bool live;
};

static struct event events[CAPACITY];
static struct backing backings[CAPACITY];
static unsigned event_count;
static unsigned attempts;
static unsigned fail_at;
static bool observing;

static void record(const char *kind, unsigned attempt)
{
    if (event_count == CAPACITY) {
        abort();
    }
    events[event_count++] = (struct event){kind, attempt};
}

static bool fail_attempt(void)
{
    if (!observing) {
        return false;
    }
    if (++attempts == CAPACITY) {
        abort();
    }
    if (attempts == fail_at) {
        record("oom", attempts);
        errno = ENOMEM;
        return true;
    }
    return false;
}

static void *record_allocation(void *result)
{
    if (observing) {
        if (result == NULL) {
            record("unexpected-oom", attempts);
        } else {
            backings[attempts] = (struct backing){(uintptr_t)result, true};
            record("alloc", attempts);
        }
    }
    return result;
}

void *__wrap_malloc(size_t bytes)
{
    return fail_attempt() ? NULL : record_allocation(__real_malloc(bytes));
}

void *__wrap_calloc(size_t count, size_t bytes)
{
    return fail_attempt() ? NULL : record_allocation(__real_calloc(count, bytes));
}

void *__wrap_aligned_alloc(size_t alignment, size_t bytes)
{
    return fail_attempt() ? NULL : record_allocation(__real_aligned_alloc(alignment, bytes));
}

int __wrap_posix_memalign(void **location, size_t alignment, size_t bytes)
{
    if (fail_attempt()) {
        return ENOMEM;
    }
    int status = __real_posix_memalign(location, alignment, bytes);
    record_allocation(status == 0 ? *location : NULL);
    return status;
}

void __wrap_free(void *address)
{
    if (observing && address != NULL) {
        unsigned attempt = attempts;
        while (attempt > 0 &&
               (!backings[attempt].live || backings[attempt].address != (uintptr_t)address)) {
            --attempt;
        }
        if (attempt == 0) {
            record("unexpected-free", 0);
        } else {
            backings[attempt].live = false;
            record("free", attempt);
        }
    }
    __real_free(address);
}

int main(int argc, char **argv)
{
    if (argc != 4) {
        return 2;
    }
    fail_at = (unsigned)strtoul(argv[3], NULL, 10);
    observing = true;
    uint32_t value = r33_run(argv[1][0] == '1', argv[2][0] == '1');
    observing = false;
    printf("value %" PRIu32 "\n", value);
    for (unsigned index = 0; index < event_count; ++index) {
        printf("%s %u\n", events[index].kind, events[index].attempt);
    }
    return 0;
}
