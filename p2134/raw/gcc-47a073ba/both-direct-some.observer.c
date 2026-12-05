#include <stdio.h>
#include <stdlib.h>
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
        { .tag = NL_ARRAY4_NONE + 1, .payload = 53 },
        { .tag = NL_ARRAY4_NONE }
    };
    (void)nl_local_1;
    nl_type_10 nl_local_2 = { .f0 = 37, .f1 = 144 };
    {
        const nl_option_11 *const nl_array4_loan = nl_local_1;
        const nl_option_11 *const observed_operand = &(nl_array4_loan[2]);
        if (observed_operand != &nl_local_1[2] ||
            sizeof(nl_local_1) != 4 * sizeof(*observed_operand) ||
            (uintptr_t)&nl_local_1[1] - (uintptr_t)&nl_local_1[0] != sizeof(*observed_operand))
            abort();
        puts("actual operand");
        const nl_option_11 nl_array4_copy = *observed_operand;
        uint8_t nl_array4_match;
        if (nl_array4_copy.tag == NL_ARRAY4_NONE) {
            puts("None");
            nl_array4_match = (uint8_t)19;
        } else {
            const uint8_t nl_array4_incoming = nl_array4_copy.payload;
            printf("Some %u\n", (unsigned)nl_array4_incoming);
            {
                uint8_t *const nl_array4_writer = &nl_local_2.f1;
                const uint8_t nl_array4_old = *nl_array4_writer;
                *nl_array4_writer = nl_array4_incoming;
                if (nl_array4_writer != &nl_local_2.f1)
                    abort();
                printf("write 1 %u %u\n", (unsigned)nl_array4_old,
                       (unsigned)*nl_array4_writer);
                (void)nl_array4_old;
            }
            nl_array4_match = nl_array4_incoming;
        }
        (void)nl_array4_match;
        printf("display %u\n", (unsigned)nl_array4_match);
    }
    const uint8_t observed_f1 = nl_local_2.f1;
    (void)observed_f1;
    const uint8_t observed_f0 = nl_local_2.f0;
    (void)observed_f0;
    printf("post %u %u\n", (unsigned)observed_f0, (unsigned)observed_f1);
}
int main(void) { nl_fn_10(); return 0; }
