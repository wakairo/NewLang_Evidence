#define _POSIX_C_SOURCE 200809L
#include "probe.h"

#include <errno.h>
#include <inttypes.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <stdbool.h>

enum { TRACE_LIMIT = 32 };

struct allocation_event {
    uintptr_t address;
    unsigned attempt;
    bool live;
};

static struct allocation_event allocations[TRACE_LIMIT];
static unsigned released[TRACE_LIMIT];
static unsigned attempts;
static unsigned successful;
static unsigned releases;
static unsigned fail_at;
static unsigned invalid_releases;
static bool active;
static bool overflow;

void *__real_malloc(size_t);
void *__real_calloc(size_t, size_t);
void *__real_aligned_alloc(size_t, size_t);
int __real_posix_memalign(void **, size_t, size_t);
void __real_free(void *);

static bool inject_failure(void)
{
    if (!active) {
        return false;
    }
    ++attempts;
    if (attempts == fail_at) {
        errno = ENOMEM;
        return true;
    }
    return false;
}

static void *observe_success(void *block)
{
    if (active && block != NULL) {
        if (successful == TRACE_LIMIT) {
            overflow = true;
        } else {
            allocations[successful] = (struct allocation_event) {
                (uintptr_t)block, attempts, true
            };
            ++successful;
        }
    }
    return block;
}

void *__wrap_malloc(size_t size)
{
    if (inject_failure()) {
        return NULL;
    }
    return observe_success(__real_malloc(size));
}

void *__wrap_calloc(size_t count, size_t size)
{
    if (inject_failure()) {
        return NULL;
    }
    return observe_success(__real_calloc(count, size));
}

void *__wrap_aligned_alloc(size_t alignment, size_t size)
{
    if (inject_failure()) {
        return NULL;
    }
    return observe_success(__real_aligned_alloc(alignment, size));
}

int __wrap_posix_memalign(void **out, size_t alignment, size_t size)
{
    if (inject_failure()) {
        return ENOMEM;
    }
    int result = __real_posix_memalign(out, alignment, size);
    if (result == 0) {
        observe_success(*out);
    }
    return result;
}

void __wrap_free(void *block)
{
    if (active && block != NULL) {
        uintptr_t address = (uintptr_t)block;
        bool matched = false;
        for (unsigned i = 0; i < successful; ++i) {
            if (allocations[i].live && allocations[i].address == address) {
                allocations[i].live = false;
                released[releases] = allocations[i].attempt;
                ++releases;
                matched = true;
                break;
            }
        }
        if (!matched) {
            ++invalid_releases;
        }
    }
    __real_free(block);
}

int main(int argc, char **argv)
{
    if (argc != 3 || (argv[1][0] != '0' && argv[1][0] != '1') || argv[1][1] != '\0') {
        return 64;
    }
    char *end = NULL;
    unsigned long requested_failure = strtoul(argv[2], &end, 10);
    if (end == argv[2] || *end != '\0' || requested_failure > TRACE_LIMIT) {
        return 64;
    }

    fail_at = (unsigned)requested_failure;
    active = true;
    uint32_t result = r_observe(argv[1][0] == '1');
    active = false;

    unsigned live = 0;
    for (unsigned i = 0; i < successful; ++i) {
        live += allocations[i].live;
    }
    printf("{\"value\":%" PRIu32 ",\"allocation_attempts\":%u,\"free\":[", result, attempts);
    for (unsigned i = 0; i < releases; ++i) {
        printf("%s%u", i == 0 ? "" : ",", released[i]);
    }
    printf("],\"live\":%u,\"invalid_releases\":%u,\"overflow\":%s}\n",
           live, invalid_releases, overflow ? "true" : "false");
    return 0;
}
