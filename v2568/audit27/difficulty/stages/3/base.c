#include "api.h"

#include <stdlib.h>
#include <string.h>

typedef struct {
    uint8_t *left;
    uint8_t *right;
} OwnedPair;

typedef enum {
    BOTH_OUTPUTS = 0,
    LEFT_OUTPUT_CANDIDATE = 1,
    CANCEL_UPDATE = 2
} Disposition;

typedef struct {
    OwnedPair pair;
    Disposition disposition;
} PreparedPair;

/* The caller relinquishes the pair and receives it back on either outcome. */
static PreparedPair prepare_pair(OwnedPair pair, const uint8_t *in, size_t n,
                                 uint8_t mode)
{
    memcpy(pair.left, in, n);
    pair.left[n] = 17;
    memcpy(pair.right, in, n);
    pair.right[n] = 211;
    return (PreparedPair){.pair = pair, .disposition = (Disposition)mode};
}

static void publish_pair(const OwnedPair *pair, size_t width, uint8_t *left,
                         uint8_t *right, size_t *left_used, size_t *right_used)
{
    memcpy(left, pair->left, width);
    *left_used = width;
    memcpy(right, pair->right, width);
    *right_used = width;
}

static int32_t finish_pair(PreparedPair prepared, size_t width, uint8_t *left,
                           uint8_t *right, size_t *left_used, size_t *right_used)
{
    int32_t status = UPDATE_PAIR_ABORTED;
    if (prepared.disposition != CANCEL_UPDATE) {
        publish_pair(&prepared.pair, width, left, right, left_used, right_used);
        status = UPDATE_PAIR_OK;
    }
    free(prepared.pair.right);
    free(prepared.pair.left);
    return status;
}

int32_t update_pair(const uint8_t *in, size_t n, uint8_t *left, size_t left_cap,
                    uint8_t *right, size_t right_cap, size_t *left_used,
                    size_t *right_used, uint8_t mode)
{
    if (mode > 2 || n > 4096)
        return UPDATE_PAIR_INVALID;
    size_t width = n + 1;
    if (left_cap < width || right_cap < width)
        return UPDATE_PAIR_INVALID;

    PreparedPair prepared;
    {
        OwnedPair pair = {.left = calloc(1, width), .right = NULL};
        if (!pair.left)
            return UPDATE_PAIR_ABORTED;
        pair.right = calloc(1, width);
        if (!pair.right) {
            free(pair.left);
            return UPDATE_PAIR_ABORTED;
        }
        prepared = prepare_pair(pair, in, n, mode);
    }
    return finish_pair(prepared, width, left, right, left_used, right_used);
}
