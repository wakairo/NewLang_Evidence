#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>

enum {
    SLOT_COUNT = 16,
    PRIMARY_BYTES = 2 * SLOT_COUNT,
    REVERSE_BYTES = SLOT_COUNT,
    COMMAND_BYTES = 4,
    MAX_INPUT_BYTES = 256
};

enum { OK, NOT_FOUND, INVALID, OUT_OF_MEMORY, CONFLICT };
enum { PUT, DELETE, GET_KEY, GET_TAG, ADD, SWAP };

typedef struct {
    uint8_t *primary;
    uint8_t *reverse;
} Index;

typedef struct {
    uint8_t status;
    uint8_t key;
    uint8_t tag;
    uint8_t value;
} Response;

int32_t run_index(const uint8_t *commands, size_t n, uint8_t *results,
                  size_t cap);

static bool index_allocate(Index *index)
{
    uint8_t *primary = calloc(PRIMARY_BYTES, sizeof(*primary));
    if (!primary)
        return false;

    uint8_t *reverse = calloc(REVERSE_BYTES, sizeof(*reverse));
    if (!reverse) {
        free(primary);
        return false;
    }
    *index = (Index){primary, reverse};
    return true;
}

static void index_release(const Index *index)
{
    free(index->primary);
    free(index->reverse);
}

static bool index_stage(const Index *index, Index *working)
{
    if (!index_allocate(working))
        return false;
    memcpy(working->primary, index->primary, PRIMARY_BYTES);
    memcpy(working->reverse, index->reverse, REVERSE_BYTES);
    return true;
}

static void index_commit(Index *index, const Index *working)
{
    // Both allocations succeeded. The original two owners stay in place.
    memcpy(index->primary, working->primary, PRIMARY_BYTES);
    memcpy(index->reverse, working->reverse, REVERSE_BYTES);
    index_release(working);
}

static Response failure(uint8_t status)
{
    return (Response){.status = status};
}

static Response find_key(const Index *index, uint8_t key)
{
    const uint8_t tag = index->primary[key];
    if (!tag)
        return failure(NOT_FOUND);
    return (Response){OK, key, (uint8_t)(tag - 1U),
                      index->primary[SLOT_COUNT + key]};
}

static Response find_tag(const Index *index, uint8_t tag)
{
    const uint8_t key = index->reverse[tag];
    if (!key)
        return failure(NOT_FOUND);
    return find_key(index, (uint8_t)(key - 1U));
}

static void erase_key(const Index *index, uint8_t key)
{
    const uint8_t tag = index->primary[key];
    if (tag) {
        index->reverse[tag - 1U] = 0;
        index->primary[key] = 0;
        index->primary[SLOT_COUNT + key] = 0;
    }
}

static Response put(Index *index, uint8_t key, uint8_t tag, uint8_t value)
{
    const uint8_t holder = index->reverse[tag];
    if (holder && holder != key + 1U)
        return failure(CONFLICT);

    Index working;
    if (!index_stage(index, &working))
        return failure(OUT_OF_MEMORY);

    erase_key(&working, key);
    working.primary[key] = (uint8_t)(tag + 1U);
    working.primary[SLOT_COUNT + key] = value;
    working.reverse[tag] = (uint8_t)(key + 1U);
    index_commit(index, &working);
    return (Response){OK, key, tag, value};
}

static Response delete(Index *index, uint8_t key)
{
    const Response previous = find_key(index, key);
    if (previous.status != OK)
        return previous;

    Index working;
    if (!index_stage(index, &working))
        return failure(OUT_OF_MEMORY);

    erase_key(&working, key);
    index_commit(index, &working);
    return previous;
}

static Response add_value(Index *index, uint8_t key, uint8_t delta)
{
    Response current = find_key(index, key);
    if (current.status != OK)
        return current;
    const unsigned sum = (unsigned)current.value + (unsigned)delta;
    if (sum > UINT8_MAX)
        return failure(INVALID);
    return put(index, key, current.tag, (uint8_t)sum);
}

static Response swap_tags(Index *index, uint8_t a, uint8_t b)
{
    const Response left = find_key(index, a);
    if (left.status != OK)
        return left;
    const Response right = find_key(index, b);
    if (right.status != OK)
        return right;
    if (a == b)
        return left;

    Index working;
    if (!index_stage(index, &working))
        return failure(OUT_OF_MEMORY);
    working.primary[a] = (uint8_t)(right.tag + 1U);
    working.primary[b] = (uint8_t)(left.tag + 1U);
    working.reverse[right.tag] = (uint8_t)(a + 1U);
    working.reverse[left.tag] = (uint8_t)(b + 1U);
    index_commit(index, &working);
    return (Response){OK, a, right.tag, left.value};
}

static Response execute(Index *index, const uint8_t *command)
{
    const uint8_t key = command[1];
    if (key >= SLOT_COUNT)
        return failure(INVALID);

    switch (command[0]) {
    case PUT:
        if (command[2] >= SLOT_COUNT)
            return failure(INVALID);
        return put(index, key, command[2], command[3]);
    case DELETE:
        return delete(index, key);
    case GET_KEY:
        return find_key(index, key);
    case GET_TAG:
        return find_tag(index, key);
    case ADD:
        return add_value(index, key, command[3]);
    case SWAP:
        if (command[2] >= SLOT_COUNT)
            return failure(INVALID);
        return swap_tags(index, key, command[2]);
    default:
        return failure(INVALID);
    }
}

int32_t run_index(const uint8_t *commands, size_t n, uint8_t *results,
                  size_t cap)
{
    if (n > MAX_INPUT_BYTES || n % COMMAND_BYTES || cap < n)
        return INVALID;
    if (!n)
        return OK;

    Index index;
    if (!index_allocate(&index))
        return OUT_OF_MEMORY;

    for (size_t i = 0; i < n; i += COMMAND_BYTES) {
        const Response response = execute(&index, commands + i);
        results[i] = response.status;
        results[i + 1] = response.key;
        results[i + 2] = response.tag;
        results[i + 3] = response.value;
    }
    index_release(&index);
    return OK;
}
