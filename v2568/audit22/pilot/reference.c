#include <stddef.h>
#include <stdint.h>

static size_t last_index(size_t length) {
    return length == 0 ? 0 : length - 1;
}

static void record_index(size_t *state, size_t index) {
    *state = index;
}

uint8_t lookup_reference(const uint8_t *samples, size_t length, size_t index) {
    if (length == 0)
        return 0;
    const size_t upper = last_index(length);
    if (index > upper)
        return 0;
    size_t state = 0;
    record_index(&state, index);
    return samples[index];
}
