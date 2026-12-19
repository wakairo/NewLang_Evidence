#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stdio.h>
#include <stdlib.h>
#include <stddef.h>
typedef struct { uint8_t elements[1]; } nl_type_10;
_Static_assert(sizeof(nl_type_10) == 1 && _Alignof(nl_type_10) == 1, "NewLang Array target layout");
typedef struct { const uint8_t *data; size_t length; } nl_read_span_type_10;
typedef struct { uint8_t *data; size_t length; } nl_write_span_type_10;
static uint8_t nl_fn_10(const nl_type_10 nl_local_2);
static void nl_fn_11(void);

static uint8_t nl_fn_10(const nl_type_10 nl_local_2)
{
    (void)nl_local_2;
    return 137;
}

static void nl_fn_11(void)
{
    const uint8_t nl_element_3 = 137;
    const nl_type_10 nl_array_2 = { .elements = { nl_element_3, } };
    const nl_type_10 nl_local_1 = nl_array_2;
    (void)nl_local_1;
    const nl_type_10 nl_actual_6_0 = nl_local_1;
    const uint8_t nl_call_6 = nl_fn_10(nl_actual_6_0);
    const uint8_t nl_local_3 = nl_call_6;
    (void)nl_local_3;
    const uint8_t nl_int_12_0 = nl_local_3;
    const uint8_t nl_int_12_1 = 137;
    const _Bool nl_binary_12 = (_Bool)((uintmax_t)nl_int_12_0 == (uintmax_t)nl_int_12_1);
    if (!(nl_binary_12)) {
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
