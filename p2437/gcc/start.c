#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stdio.h>
#include <stdlib.h>
#include <stddef.h>
_Static_assert(SIZE_MAX == UINTMAX_C(18446744073709551615), "NewLang usize target mismatch");

_Static_assert(sizeof(size_t) == 8, "NewLang usize target size");
_Static_assert(_Alignof(size_t) == 8, "NewLang usize target alignment");

#include <stddef.h>
typedef struct { uint8_t f0; uint8_t f1; } nl_type_11;
_Static_assert(sizeof(nl_type_11) == 2 && _Alignof(nl_type_11) == 1, "NewLang nominal target layout");
_Static_assert(offsetof(nl_type_11, f0) == 0, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_11, f1) == 1, "NewLang nominal field layout");
typedef struct { uint8_t f0; uint8_t f1; uint8_t f2; } nl_type_12;
_Static_assert(sizeof(nl_type_12) == 3 && _Alignof(nl_type_12) == 1, "NewLang nominal target layout");
_Static_assert(offsetof(nl_type_12, f0) == 0, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_12, f1) == 1, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_12, f2) == 2, "NewLang nominal field layout");
typedef struct { uint8_t elements[3]; } nl_type_10;
_Static_assert(sizeof(nl_type_10) == 3 && _Alignof(nl_type_10) == 1, "NewLang Array target layout");
typedef struct { const uint8_t *data; size_t length; } nl_read_span_type_10;
typedef struct { uint8_t *data; size_t length; } nl_write_span_type_10;
__attribute__((noinline)) nl_type_12 nl_fn_10(nl_type_10 *const nl_local_5, nl_type_10 *const nl_local_6, const uint8_t nl_local_7, const size_t nl_local_8);


__attribute__((noinline)) nl_type_12 nl_fn_10(nl_type_10 *const nl_local_5, nl_type_10 *const nl_local_6, const uint8_t nl_local_7, const size_t nl_local_8)
{
    (void)nl_local_5;
    (void)nl_local_6;
    (void)nl_local_7;
    (void)nl_local_8;
    nl_type_10 *const nl_actual_3_0 = nl_local_5;
    const nl_write_span_type_10 nl_span_3 = { nl_actual_3_0->elements, 3 };
    (void)nl_span_3;
    const nl_write_span_type_10 nl_local_9 = nl_span_3;
    (void)nl_local_9;
    nl_type_10 *const nl_actual_7_0 = nl_local_6;
    const nl_write_span_type_10 nl_span_7 = { nl_actual_7_0->elements, 3 };
    (void)nl_span_7;
    const nl_write_span_type_10 nl_local_10 = nl_span_7;
    (void)nl_local_10;
    uint8_t nl_local_11 = 1;
    (void)nl_local_11;
    uint8_t nl_local_12 = 0;
    (void)nl_local_12;
    uint8_t nl_local_13 = 3;
    (void)nl_local_13;
    size_t nl_loop_carry_20 = ((size_t)UINTMAX_C(0));
    for (;;) {
        const size_t nl_local_14 = nl_loop_carry_20;
        (void)nl_local_14;
        const _Bool nl_binary_4 = nl_local_14 < nl_local_8;
        if (nl_binary_4) {
            const _Bool nl_binary_4 = nl_local_14 < ((size_t)UINTMAX_C(2));
            if (nl_binary_4) {
                const uint8_t nl_local_15 = nl_local_13;
                (void)nl_local_15;
                const uint8_t nl_int_7_0 = nl_local_15;
                const uint8_t nl_int_7_1 = 255;
                const _Bool nl_binary_7 = (_Bool)((uintmax_t)nl_int_7_0 < (uintmax_t)nl_int_7_1);
                uint8_t nl_if_value_4_8;
                if (nl_binary_7) {
                    const uint8_t nl_int_4_0 = nl_local_15;
                    const uint8_t nl_int_4_1 = 1;
                    const uint8_t nl_binary_4 = (uint8_t)((uintmax_t)nl_int_4_0 + (uintmax_t)nl_int_4_1);
                    nl_if_value_4_8 = nl_binary_4;
                } else {
                    nl_if_value_4_8 = 0;
                }
                const uint8_t nl_local_16 = nl_if_value_4_8;
                (void)nl_local_16;
                {
                    uint8_t *const nl_local_17 = &nl_local_12;
                    (void)nl_local_17;
                    const uint8_t nl_incoming_13 = nl_local_16;
                    *nl_local_17 = nl_incoming_13;
                }
                const nl_write_span_type_10 nl_actual_19_0 = nl_local_9;
                const size_t nl_actual_19_1 = ((size_t)UINTMAX_C(2));
                uint8_t *const nl_span_19 = nl_actual_19_0.data + nl_actual_19_1;
                (void)nl_span_19;
                const uint8_t nl_read_20 = *nl_span_19;
                const uint8_t nl_local_18 = nl_read_20;
                (void)nl_local_18;
                {
                    uint8_t *const nl_local_19 = &nl_local_13;
                    (void)nl_local_19;
                    const uint8_t nl_incoming_25 = nl_local_18;
                    *nl_local_19 = nl_incoming_25;
                }
            } else {
                const uint8_t nl_int_4_0 = nl_local_12;
                const uint8_t nl_int_4_1 = 7;
                const _Bool nl_binary_4 = (_Bool)((uintmax_t)nl_int_4_0 == (uintmax_t)nl_int_4_1);
                if (nl_binary_4) {
                } else {
                    const uint8_t nl_local_15 = 0;
                    (void)nl_local_15;
                    {
                        uint8_t *const nl_local_16 = &nl_local_13;
                        (void)nl_local_16;
                        const uint8_t nl_incoming_7 = nl_local_15;
                        *nl_local_16 = nl_incoming_7;
                    }
                    const uint8_t nl_local_17 = nl_local_7;
                    (void)nl_local_17;
                    {
                        uint8_t *const nl_local_18 = &nl_local_11;
                        (void)nl_local_18;
                        const uint8_t nl_incoming_16 = nl_local_17;
                        *nl_local_18 = nl_incoming_16;
                    }
                }
                const uint8_t nl_int_9_0 = nl_local_7;
                const uint8_t nl_int_9_1 = 5;
                const _Bool nl_binary_9 = (_Bool)((uintmax_t)nl_int_9_0 < (uintmax_t)nl_int_9_1);
                if (nl_binary_9) {
                    const _Bool nl_binary_4 = nl_local_14 < ((size_t)UINTMAX_C(3));
                    if (nl_binary_4) {
                        const uint8_t nl_local_15 = 0;
                        (void)nl_local_15;
                        const nl_write_span_type_10 nl_actual_8_0 = nl_local_10;
                        const size_t nl_actual_8_1 = nl_local_14;
                        uint8_t *const nl_span_8 = nl_actual_8_0.data + nl_actual_8_1;
                        (void)nl_span_8;
                        const uint8_t nl_incoming_5 = nl_local_15;
                        *nl_span_8 = nl_incoming_5;
                    } else {
                    }
                } else {
                }
            }
            const size_t nl_int_9_0 = nl_local_14;
            const size_t nl_int_9_1 = ((size_t)UINTMAX_C(1));
            const size_t nl_binary_9 = (size_t)((uintmax_t)nl_int_9_0 + (uintmax_t)nl_int_9_1);
            const size_t nl_loop_next_10_0 = nl_binary_9;
            nl_loop_carry_20 = nl_loop_next_10_0;
            continue;
        } else {
            break;
        }
    }
    const uint8_t nl_member_24 = nl_local_11;
    const uint8_t nl_member_26 = nl_local_12;
    const uint8_t nl_member_28 = nl_local_13;
    const nl_type_12 nl_product_22 = { .f0 = nl_member_24, .f1 = nl_member_26, .f2 = nl_member_28, };
    return nl_product_22;
}

int main(){ nl_type_10 a={{1,2,3}},b={{4,5,6}},c={{4,5,6}}; nl_type_12 o=nl_fn_10(&a,&b,0,3),p=nl_fn_10(&a,&c,1,4);
printf("%d %d %d ys2=%d | %d %d %d zs2=%d\n",o.f0,o.f1,o.f2,b.elements[2],p.f0,p.f1,p.f2,c.elements[2]);return 0;}