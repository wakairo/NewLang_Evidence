#include "api.h"

#include <stdlib.h>
#include <string.h>

int32_t update_pair(const uint8_t *in, size_t n, uint8_t *left, size_t left_cap,
                    uint8_t *right, size_t right_cap, size_t *left_used,
                    size_t *right_used, uint8_t mode)
{
    if (mode > 2 || n > 4096)
        return UPDATE_PAIR_INVALID;
    size_t width = n + 1;
    if (left_cap < width || right_cap < width)
        return UPDATE_PAIR_INVALID;

    uint8_t *staged_left = calloc(1, width);
    if (!staged_left)
        return UPDATE_PAIR_ABORTED;
    uint8_t *staged_right = calloc(1, width);
    if (!staged_right) {
        free(staged_left);
        return UPDATE_PAIR_ABORTED;
    }

    memcpy(staged_left, in, n);
    staged_left[n] = 17;
    memcpy(staged_right, in, n);
    staged_right[n] = 211;

    int32_t status = UPDATE_PAIR_ABORTED;
    if (mode != 2) {
        memcpy(left, staged_left, width);
        *left_used = width;
        memcpy(right, staged_right, width);
        *right_used = width;
        status = UPDATE_PAIR_OK;
    }
    free(staged_right);
    free(staged_left);
    return status;
}
