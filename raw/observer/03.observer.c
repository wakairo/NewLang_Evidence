/* SPECULATIVE PR533 original Array4, checked source only. */
#include <stdint.h>
#include <limits.h>
#include <stdio.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
enum { NL_ARRAY4_NONE = 37 };
typedef struct { uint8_t tag; uint8_t payload; } nl_option_11;
typedef nl_option_11 nl_array_12[4];
typedef struct { uint8_t f0; uint8_t f1; } nl_type_10;
static void nl_fn_10(void)
{
    nl_type_10 nl_local_1 = { .f0 = 41, .f1 = 6 };
    nl_array_12 nl_local_2 = {
        { .tag = NL_ARRAY4_NONE },
        { .tag = NL_ARRAY4_NONE + 1, .payload = 158 },
        { .tag = NL_ARRAY4_NONE },
        { .tag = NL_ARRAY4_NONE }
    };
    (void)nl_local_2;
    {
        const nl_option_11 *const nl_array4_loan = nl_local_2;
        const nl_option_11 nl_array4_copy = nl_array4_loan[3];
        fprintf(stderr, "OBS case=03 source_array=nl_local_2 idx=3 stride=%zu selected_offset=%td same_original=%d tag=%u\n", sizeof(*nl_array4_loan), &nl_array4_loan[3] - &nl_array4_loan[0], nl_array4_loan == nl_local_2, (unsigned)nl_array4_copy.tag);
        uint8_t nl_array4_match;
        if (nl_array4_copy.tag == NL_ARRAY4_NONE) {
            fprintf(stderr, "OBS case=03 arm=None\n");
            nl_array4_match = (uint8_t)17;
        } else {
            const uint8_t nl_array4_incoming = nl_array4_copy.payload;
            fprintf(stderr, "OBS case=03 arm=Some active_payload=%u\n", (unsigned)nl_array4_incoming);
            {
                uint8_t *const nl_array4_writer = &nl_local_1.f1;
                const uint8_t nl_array4_old = *nl_array4_writer;
                *nl_array4_writer = nl_array4_incoming;
                fprintf(stderr, "OBS case=03 writer_field=f1 old=%u incoming=%u after=%u same_child=%d\n", (unsigned)nl_array4_old, (unsigned)nl_array4_incoming, (unsigned)*nl_array4_writer, nl_array4_writer == &nl_local_1.f1);
                (void)nl_array4_old;
            }
            nl_array4_match = nl_array4_incoming;
        }
        (void)nl_array4_match;
        fprintf(stderr, "OBS case=03 local_scalar=%u selected_tag_after=%u\n", (unsigned)nl_array4_match, (unsigned)nl_array4_loan[3].tag);
    }
    const uint8_t nl_local_5 = nl_local_1.f0;
    (void)nl_local_5;
    const uint8_t nl_local_6 = nl_local_1.f1;
    fprintf(stderr, "OBS case=03 dst_after=%u,%u\n", (unsigned)nl_local_1.f0, (unsigned)nl_local_1.f1);
    (void)nl_local_6;
}
int main(void) { nl_fn_10(); return 0; }
