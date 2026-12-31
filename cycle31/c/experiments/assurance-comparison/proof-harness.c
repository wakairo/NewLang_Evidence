#include <stddef.h>
#include <stdint.h>

#if REVISION != 1 && REVISION != 2
#error Select revision 1 or 2
#endif

int32_t select_bytes(const uint8_t *, size_t, uint8_t *, size_t,
                     uint8_t, uint8_t, uint8_t, uint8_t);

void proof_abort(void)
{
    __CPROVER_assert(0, "A5: no abnormal stop for a legal host");
    __CPROVER_assume(0);
}

int main(void)
{
#if VALID_LENGTHS
    size_t in_len = 16;
    size_t out_len = 16;
    uint8_t in[16];
    uint8_t out[16];
#else
    size_t in_len;
    size_t out_len;
    __CPROVER_havoc_object(&in_len);
    __CPROVER_havoc_object(&out_len);
    __CPROVER_assume(in_len <= 32u && out_len <= 32u);
    __CPROVER_assume(in_len != 16u || out_len != 16u);
    uint8_t *in = __CPROVER_allocate(in_len, 0);
    uint8_t *out = __CPROVER_allocate(out_len, 0);
#endif
    __CPROVER_havoc_object(in);
    __CPROVER_havoc_object(out);
    size_t witness_in;
    size_t witness_out;
    __CPROVER_havoc_object(&witness_in);
    __CPROVER_havoc_object(&witness_out);
    uint8_t before_in = witness_in < in_len ? in[witness_in] : 0;
    uint8_t before_out = witness_out < out_len ? out[witness_out] : 0;
    uint8_t start;
    uint8_t count;
    uint8_t threshold;
    uint8_t capacity;
    __CPROVER_havoc_object(&start);
    __CPROVER_havoc_object(&count);
    __CPROVER_havoc_object(&threshold);
    __CPROVER_havoc_object(&capacity);
    int32_t result = select_bytes(in, in_len, out, out_len, start, count, threshold, capacity);

    int valid = in_len == 16u && out_len == 16u && capacity <= 16u;
#if REVISION == 2
    valid = valid && start < 16u && count <= 16u;
#else
    valid = valid && start <= 16u && count <= 16u - start;
#endif
    __CPROVER_assert(valid || result == -1, "invalid call returns -1");
    __CPROVER_assert(!valid || result == -2 || (result >= 0 && result <= capacity),
                     "valid call returns -2 or a feasible length");
    if (witness_in < in_len) {
        __CPROVER_assert(in[witness_in] == before_in, "A2: input preserved");
    }
    if (witness_out < out_len && (result < 0 || witness_out >= (size_t)result)) {
        __CPROVER_assert(out[witness_out] == before_out, "A2: rejection and output suffix preserved");
    }
}
