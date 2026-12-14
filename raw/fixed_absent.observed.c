#include <stdio.h>
/* SPECULATIVE PR533 original Array4, checked source only. */
#include <stdint.h>
#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
enum { NL_ARRAY4_NONE = 37 };
typedef struct { uint8_t tag; uint8_t payload; } nl_option_11;
typedef nl_option_11 nl_array_12[4];
typedef struct { uint8_t f0; uint8_t f1; } nl_type_10;
static void nl_fn_10(void)
{
    nl_array_12 nl_local_1 = {
        { .tag = NL_ARRAY4_NONE },
        { .tag = NL_ARRAY4_NONE },
        { .tag = NL_ARRAY4_NONE + 1, .payload = 74 },
        { .tag = NL_ARRAY4_NONE }
    };
    (void)nl_local_1;
    unsigned trial_writes = 0;
    nl_type_10 nl_local_2 = { .f0 = 17, .f1 = 193 };
    {
        const nl_option_11 *const nl_array4_loan = nl_local_1;
        size_t trial_index = 4;
        size_t trial_offset = sizeof(nl_local_1);
        const nl_option_11 *const trial_element = &nl_array4_loan[0];
        for (size_t slot = 0; slot < 4; ++slot) {
            if (trial_element == &nl_local_1[slot]) trial_index = slot;
        }
        for (size_t offset = 0; offset < sizeof(nl_local_1); ++offset) {
            if ((const void *)trial_element ==
                (const void *)((const unsigned char *)&nl_local_1 + offset))
                trial_offset = offset;
        }
        const nl_option_11 nl_array4_copy = *trial_element;
        printf("access %zu %zu %zu %zu\n", trial_index, trial_offset,
               sizeof(*trial_element), sizeof(nl_local_1));
        uint8_t nl_array4_match;
        if (nl_array4_copy.tag == NL_ARRAY4_NONE) {
            nl_array4_match = (uint8_t)1;
            puts("arm none");
        } else {
            const uint8_t nl_array4_incoming = nl_array4_copy.payload;
            {
                uint8_t *const nl_array4_writer = &nl_local_2.f0;
                const uint8_t nl_array4_old = *nl_array4_writer;
                *nl_array4_writer = nl_array4_incoming;
                ++trial_writes;
                printf("arm some %u %u %u\n", (unsigned)nl_array4_incoming,
                       (unsigned)nl_array4_old,
                       (unsigned)(nl_array4_writer == &nl_local_2.f0));
                (void)nl_array4_old;
            }
            nl_array4_match = nl_array4_incoming;
        }
        printf("selected %u\n", (unsigned)nl_array4_match);
        (void)nl_array4_match;
    }
    const uint8_t nl_local_5 = nl_local_2.f0;
    (void)nl_local_5;
    const uint8_t nl_local_6 = nl_local_2.f1;
    (void)nl_local_6;
    printf("settings %u %u %u\n", (unsigned)nl_local_5, (unsigned)nl_local_6,
           trial_writes);
    printf("board %u\n", (unsigned)(nl_local_1[0].tag == NL_ARRAY4_NONE &&
           nl_local_1[1].tag == NL_ARRAY4_NONE &&
           nl_local_1[2].tag == NL_ARRAY4_NONE + 1 && nl_local_1[2].payload == 74 &&
           nl_local_1[3].tag == NL_ARRAY4_NONE));
}
int main(void) { nl_fn_10(); return 0; }
