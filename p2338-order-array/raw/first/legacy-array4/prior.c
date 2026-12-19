/* SPECULATIVE PR533 original Array4, checked source only. */
#include <stdint.h>
#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
enum { NL_ARRAY4_NONE = 37 };
typedef struct { uint8_t tag; uint8_t payload; } nl_option_10;
typedef nl_option_10 nl_array_11[4];
static void nl_fn_10(void)
{
    nl_array_11 nl_local_1 = {
        { .tag = NL_ARRAY4_NONE },
        { .tag = NL_ARRAY4_NONE },
        { .tag = NL_ARRAY4_NONE + 1, .payload = 83 },
        { .tag = NL_ARRAY4_NONE }
    };
    (void)nl_local_1;
    nl_array_11 nl_local_2 = {
        { .tag = NL_ARRAY4_NONE },
        { .tag = NL_ARRAY4_NONE },
        { .tag = NL_ARRAY4_NONE + 1, .payload = 219 },
        { .tag = NL_ARRAY4_NONE }
    };
    (void)nl_local_2;
    {
        const nl_option_10 *const nl_array4_loan = nl_local_1;
        const nl_option_10 nl_array4_copy = nl_array4_loan[2];
        const uint8_t nl_array4_match =
            nl_array4_copy.tag == NL_ARRAY4_NONE
                ? (uint8_t)83 : nl_array4_copy.payload;
        (void)nl_array4_match;
    }
}
int main(void) { nl_fn_10(); return 0; }
