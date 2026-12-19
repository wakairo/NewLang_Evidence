#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stdio.h>
#include <stdlib.h>
#include <stddef.h>
typedef struct { uint8_t tag; } nl_type_10;
_Static_assert(sizeof(nl_type_10) == 1 && _Alignof(nl_type_10) == 1 && offsetof(nl_type_10, tag) == 0, "NewLang closed sum target layout");
static _Bool nl_fn_10(const nl_type_10 nl_local_1);
static void nl_fn_11(void);

static _Bool nl_fn_10(const nl_type_10 nl_local_1)
{
    (void)nl_local_1;
    const nl_type_10 nl_matched_1_3 = nl_local_1;
    _Bool nl_match_value_1_3;
    switch (nl_matched_1_3.tag) {
    case 1: {
        nl_match_value_1_3 = ((_Bool)1);
        break;
    }
    default: abort();
    }
    return nl_match_value_1_3;
}

static void nl_fn_11(void)
{
    nl_type_10 nl_result_3 = {.tag = 1};
    const nl_type_10 nl_actual_2_0 = nl_result_3;
    const _Bool nl_call_2 = nl_fn_10(nl_actual_2_0);
    const _Bool nl_local_2 = nl_call_2;
    (void)nl_local_2;
    if (!(nl_local_2)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    return;
}

int main(void)
{
    nl_fn_11();
    return 0;
}
