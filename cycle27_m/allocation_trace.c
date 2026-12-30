/* Test fixture for GCC and GNU ld's --wrap. */
#include <stddef.h>
#include <stdio.h>
#include <stdlib.h>

enum { capacity = 8 };
static void *live[capacity];
static size_t failure_mask, attempts, allocations, releases;

void *__real_malloc(size_t size);
void *__real_calloc(size_t count, size_t size);
void __real_free(void *address);

static void report(void) {
    fprintf(stderr, "TOTAL %zu %zu %zu\n", attempts, allocations, releases);
    if (allocations != releases) {
        _Exit(94);
    }
}

static int request(size_t bytes) {
    if (attempts == 0) {
        const char *requested = getenv("PANK_TEST_FAILURE_MASK");
        failure_mask = requested ? (size_t)strtoul(requested, NULL, 10) : 0;
        if (atexit(report) != 0) {
            _Exit(94);
        }
    }
    ++attempts;
    if (attempts > capacity) {
        _Exit(94);
    }
    if ((failure_mask & ((size_t)1 << (attempts - 1))) != 0) {
        fprintf(stderr, "N%zu:%zu\n", attempts, bytes);
        return 0;
    }
    return 1;
}

static void *record(void *address, size_t bytes) {
    if (address == NULL) {
        _Exit(94);
    }
    live[attempts - 1] = address;
    ++allocations;
    fprintf(stderr, "A%zu:%zu\n", attempts, bytes);
    return address;
}

void *__wrap_malloc(size_t size) {
    if (request(size)) {
        return record(__real_malloc(size), size);
    }
    return NULL;
}

void *__wrap_calloc(size_t count, size_t size) {
    size_t bytes = count * size;
    if (request(bytes)) {
        return record(__real_calloc(count, size), bytes);
    }
    return NULL;
}

void __wrap_free(void *address) {
    for (size_t slot = 0; slot != attempts; ++slot) {
        if (address != NULL && live[slot] == address) {
            live[slot] = NULL;
            ++releases;
            fprintf(stderr, "F%zu\n", slot + 1);
            __real_free(address);
            return;
        }
    }
    _Exit(94);
}
