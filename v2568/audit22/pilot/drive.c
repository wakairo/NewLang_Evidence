#include "library.h"

#include <inttypes.h>
#include <stdlib.h>
#include <stdio.h>
#include <time.h>

uint8_t lookup_reference(const uint8_t *samples, size_t length, size_t index);

typedef uint8_t (*reader)(const uint8_t *, size_t, size_t);

static void check(reader read, const uint8_t *samples) {
    size_t cases = 0;
    for (size_t length = 0; length <= 128; ++length) {
        for (size_t index = 0; index <= 256; ++index) {
            const uint8_t expected = index < length ? samples[index] : 0;
            if (read(samples, length, index) != expected)
                abort();
            ++cases;
        }
        if (read(samples, length, SIZE_MAX) != 0)
            abort();
        ++cases;
    }
    printf("%zu cases passed\n", cases);
}

static void measure(reader read, const uint8_t *samples) {
    uint64_t sum = 0;
    const clock_t begin = clock();
    for (size_t rep = 0; rep < 200; ++rep)
        for (size_t length = 0; length <= 128; ++length)
            for (size_t index = 0; index <= 256; ++index)
                sum += read(samples, length, index);
    printf("%.6f s CPU, checksum=%" PRIu64 "\n",
           (double)(clock() - begin) / CLOCKS_PER_SEC, sum);
}

int main(void) {
    uint8_t samples[128];
    for (size_t index = 0; index < sizeof(samples); ++index)
        samples[index] = (uint8_t)(index + 1);
    printf("C: ");
    check(lookup_reference, samples);
    printf("Pank: ");
    check(lookup, samples);
    for (size_t rep = 0; rep < 3; ++rep) {
        printf("C: ");
        measure(lookup_reference, samples);
        printf("Pank: ");
        measure(lookup, samples);
    }
}
