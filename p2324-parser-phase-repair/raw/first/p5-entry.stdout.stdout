#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stdio.h>
#include <stdlib.h>
#include <stddef.h>
typedef struct { uint8_t tag; union { uint32_t some; }; } nl_type_11;
_Static_assert(sizeof(nl_type_11) == 8 && _Alignof(nl_type_11) == 4 && offsetof(nl_type_11, tag) == 0, "NewLang closed sum target layout");
_Static_assert(offsetof(nl_type_11, some) == 4 && sizeof(uint32_t) == 4 && _Alignof(uint32_t) == 4, "NewLang payload target layout");
static void nl_fn_10(void);

static void nl_fn_10(void)
{
    nl_type_11 nl_result_2 = {.tag = 1};
    const nl_type_11 nl_local_1 = nl_result_2;
    (void)nl_local_1;
    const nl_type_11 nl_matched_1_6 = nl_local_1;
    uint32_t nl_match_value_1_6;
    switch (nl_matched_1_6.tag) {
    case 1: {
        nl_match_value_1_6 = ((uint32_t)UINTMAX_C(41));
        break;
    }
    case 2: {
        const uint32_t nl_local_2 = nl_matched_1_6.some;
        (void)nl_local_2;
        nl_match_value_1_6 = nl_local_2;
        break;
    }
    default: abort();
    }
    const uint32_t nl_local_2 = nl_match_value_1_6;
    (void)nl_local_2;
    const uint32_t nl_int_11_0 = nl_local_2;
    const uint32_t nl_int_11_1 = ((uint32_t)UINTMAX_C(41));
    const _Bool nl_binary_11 = (_Bool)((uintmax_t)nl_int_11_0 == (uintmax_t)nl_int_11_1);
    if (!(nl_binary_11)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    return;
}

int main(void)
{
    nl_fn_10();
    return 0;
}
