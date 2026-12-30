#include "api.h"
#include <stdbool.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

enum {
    RESULT = 1, OUTPUT = 2, ATTEMPTS = 4, ALLOCATION = 8,
    LEAK = 16, REPEATED_FREE = 32, OLD_CONTENT = 64, RELEASE_ORDER = 128,
    INPUT_CHANGED = 256
};
enum { MAX_INPUT = 4097, MAX_OUTPUT = MAX_INPUT + 4 };

struct Slot { void *address; bool released; };
static struct {
    struct Slot slots[2];
    const uint8_t *input;
    size_t n, attempts, releases;
    unsigned fail_at, flags;
    bool active, quarantine;
} trace;

void *__real_calloc(size_t n, size_t bytes);
void __real_free(void *p);

void *__wrap_calloc(size_t n, size_t size) {
    if (!trace.active) return __real_calloc(n, size);
    const size_t index = trace.attempts++;
    if (index >= 2) {
        trace.flags |= ATTEMPTS;
        return NULL;
    }
    if (size == 0 || n > SIZE_MAX / size || n * size != trace.n + index + 1)
        trace.flags |= ALLOCATION;
    if (index == 1 && (!trace.slots[0].address || trace.slots[0].released))
        trace.flags |= RELEASE_ORDER;
    if (trace.fail_at == index + 1) return NULL;
    void *value = __real_calloc(n, size);
    trace.slots[index].address = value;
    if (!value) trace.flags |= ALLOCATION;
    return value;
}

void __wrap_free(void *p) {
    if (!trace.active) {
        __real_free(p);
        return;
    }
    for (size_t i = 0; p && i < 2; ++i) {
        struct Slot *slot = &trace.slots[i];
        if (slot->address != p) continue;
        if (slot->released) {
            trace.flags |= REPEATED_FREE;
            return;
        }
        if (i != trace.releases++) trace.flags |= RELEASE_ORDER;
        if (i == 0 && trace.attempts == 2 &&
            (memcmp(p, trace.input, trace.n) || ((const uint8_t *)p)[trace.n] != 0))
            trace.flags |= OLD_CONTENT;
        slot->released = true;
        if (!trace.quarantine) __real_free(p);
        return;
    }
    trace.flags |= REPEATED_FREE;
}

static uint8_t byte_value(unsigned pattern, size_t index) {
    if (pattern == 0) return 0;
    if (pattern == 1) return (uint8_t)(index * 67U + 17U);
    return (uint8_t)(index % 2 ? 255 : 211);
}

static unsigned one(size_t n, size_t cap, unsigned pattern, unsigned fail_at,
                    bool changed, bool quarantine) {
    uint8_t in[MAX_INPUT], out[MAX_OUTPUT];
    uint8_t reference[MAX_INPUT];
    for (size_t i = 0; i < n; ++i) in[i] = reference[i] = byte_value(pattern, i);
    memset(out, 0xA7, sizeof(out));
    size_t used = SIZE_MAX;
    const bool invalid = n > 4096 || cap < n + 1;
    const int32_t wanted = invalid ? 2 : (fail_at == 1 || fail_at == 2 ? 3 : 0);
    const bool snapshot = changed && !invalid && fail_at == 2;
    const size_t expected_out = wanted == 0 ? n + 1 : (snapshot ? n : 0);
    const size_t expected_attempts = invalid ? 0 : (fail_at == 1 ? 1 : 2);
    const size_t expected_releases = invalid || fail_at == 1 ? 0 : (fail_at == 2 ? 1 : 2);
    memset(&trace, 0, sizeof(trace));
    trace.active = true;
    trace.input = reference;
    trace.n = n;
    trace.fail_at = fail_at;
    trace.quarantine = quarantine;
    const int32_t code = rebox(in, n, out, cap, &used);
    trace.active = false;
    unsigned flags = trace.flags;
    if (code != wanted || used != expected_out) flags |= RESULT;
    if (memcmp(in, reference, n)) flags |= INPUT_CHANGED;
    for (size_t i = 0; i < sizeof(out); ++i) {
        const uint8_t byte = i >= expected_out ? 0xA7 : (i < n ? reference[i] : 0xD3);
        if (out[i] != byte) flags |= OUTPUT;
    }
    if (trace.attempts != expected_attempts) flags |= ATTEMPTS;
    if (trace.releases != expected_releases) flags |= RELEASE_ORDER;
    for (size_t i = 0; i < 2; ++i) {
        const struct Slot slot = trace.slots[i];
        if (slot.address && !slot.released) flags |= LEAK;
        if (slot.address && (!slot.released || quarantine)) __real_free(slot.address);
    }
    return flags;
}

int main(int argc, char **argv) {
    if (argc != 3) return 2;
    const bool changed = strcmp(argv[1], "after") == 0;
    const bool quarantine = strcmp(argv[2], "repeat-release") == 0;
    unsigned attempts = 0, accepted = 0, counts[9] = {0};
    const size_t sizes[] = {0,1,2,15,16,255,256,4095,4096,4097};
    for (size_t j = 0; j < sizeof(sizes) / sizeof(sizes[0]); ++j) {
        const size_t n = sizes[j];
        const size_t caps[] = {0,n,n+1,n+4};
        for (size_t k = 0; k < 4; ++k) {
            for (unsigned pattern = 0; pattern < 3; ++pattern) {
                for (unsigned failure = 0; failure < 4; ++failure) {
                    const unsigned flags = one(n, caps[k], pattern, failure, changed, quarantine);
                    ++attempts;
                    if (!flags) ++accepted;
                    for (unsigned bit = 0; bit < 9; ++bit)
                        if (flags & (1U << bit)) ++counts[bit];
                }
            }
        }
    }
    printf("{\"cases\":%u,\"accepted\":%u,\"result\":%u,\"output\":%u,\"attempts\":%u,"
           "\"allocation\":%u,\"leak\":%u,\"duplicate\":%u,\"old_content\":%u,"
           "\"release_order\":%u,\"input_changed\":%u}\n", attempts, accepted,
           counts[0],counts[1],counts[2],counts[3],counts[4],counts[5],counts[6],counts[7],counts[8]);
    return 0;
}
