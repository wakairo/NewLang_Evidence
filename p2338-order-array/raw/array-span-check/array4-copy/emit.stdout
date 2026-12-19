#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stdlib.h>
#include <stddef.h>
typedef struct { uint8_t tag; union { uint8_t some; }; } nl_type_10;
_Static_assert(sizeof(nl_type_10) == 2 && _Alignof(nl_type_10) == 1 && offsetof(nl_type_10, tag) == 0, "NewLang closed sum target layout");
_Static_assert(offsetof(nl_type_10, some) == 1 && sizeof(uint8_t) == 1 && _Alignof(uint8_t) == 1, "NewLang payload target layout");
typedef struct { nl_type_10 elements[4]; } nl_type_11;
_Static_assert(sizeof(nl_type_11) == 8 && _Alignof(nl_type_11) == 1, "NewLang Array target layout");
static void nl_fn_10(void);

static void nl_fn_10(void)
{
    nl_type_10 nl_result_4 = {.tag = 2, .some = 17};
    const nl_type_10 nl_element_4 = nl_result_4;
    nl_type_10 nl_result_5 = {.tag = 1};
    const nl_type_10 nl_element_5 = nl_result_5;
    nl_type_10 nl_result_7 = {.tag = 2, .some = 61};
    const nl_type_10 nl_element_7 = nl_result_7;
    nl_type_10 nl_result_8 = {.tag = 1};
    const nl_type_10 nl_element_8 = nl_result_8;
    const nl_type_11 nl_array_2 = { .elements = { nl_element_4, nl_element_5, nl_element_7, nl_element_8, } };
    const nl_type_11 nl_local_1 = nl_array_2;
    (void)nl_local_1;
    const nl_type_11 nl_local_2 = nl_local_1;
    (void)nl_local_2;
    (void)nl_local_2;
    return;
}

int main(void)
{
    nl_fn_10();
    return 0;
}
