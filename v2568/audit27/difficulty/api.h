#ifndef UPDATE_PAIR_API_H
#define UPDATE_PAIR_API_H

#include <stddef.h>
#include <stdint.h>

enum {
    UPDATE_PAIR_OK = 0,
    UPDATE_PAIR_INVALID = 2,
    UPDATE_PAIR_ABORTED = 3
};

/* The three byte ranges and the two size_t objects are valid and disjoint. */
int32_t update_pair(const uint8_t *in, size_t n, uint8_t *left, size_t left_cap,
                    uint8_t *right, size_t right_cap, size_t *left_used,
                    size_t *right_used, uint8_t mode);

#endif
