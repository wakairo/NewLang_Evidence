#if defined(__GNUC__) && !defined(__clang__) && (__GNUC__ < 14 || (__GNUC__ == 14 && __GNUC_MINOR__ < 2))
#error "NewLang C17 requires GCC 14.2 or later, or Clang; older GCC can miscompile valid C (PR114207)"
#endif
#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stddef.h>
_Static_assert(SIZE_MAX == UINTMAX_C(18446744073709551615), "NewLang usize target mismatch");

_Static_assert(sizeof(size_t) == 8, "NewLang usize target size");
_Static_assert(_Alignof(size_t) == 8, "NewLang usize target alignment");

#include <stddef.h>
_Static_assert(PTRDIFF_MAX == INTMAX_C(9223372036854775807), "NewLang range size mismatch");
typedef struct { void *data; size_t length; } nl_heap_array;
static void *(*volatile nl_allocate_zeroed)(size_t, size_t) = calloc;
static inline _Bool nl_try_heap_array(nl_heap_array *array, size_t length, size_t size)
{
    array->data = NULL;
    array->length = length;
    if (length - 1 < PTRDIFF_MAX / size)
        array->data = nl_allocate_zeroed(length, size);
    return !length || array->data;
}
static void (*volatile nl_release_zeroed)(void *) = free;
static inline void nl_release_heap(nl_heap_array array)
{
    if (array.length)
        nl_release_zeroed(array.data);
}
typedef struct { size_t f0; size_t f1; } nl_type_20;
_Static_assert(sizeof(nl_type_20) == 16 && _Alignof(nl_type_20) == 8, "NewLang nominal target layout");
_Static_assert(offsetof(nl_type_20, f0) == 0, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_20, f1) == 8, "NewLang nominal field layout");
typedef struct { size_t f0; size_t f1; } nl_type_22;
_Static_assert(sizeof(nl_type_22) == 16 && _Alignof(nl_type_22) == 8, "NewLang nominal target layout");
_Static_assert(offsetof(nl_type_22, f0) == 0, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_22, f1) == 8, "NewLang nominal field layout");
typedef struct { uint8_t f0; size_t f1; size_t f2; size_t f3; uint32_t f4; } nl_type_25;
_Static_assert(sizeof(nl_type_25) == 40 && _Alignof(nl_type_25) == 8, "NewLang nominal target layout");
_Static_assert(offsetof(nl_type_25, f0) == 0, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_25, f1) == 8, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_25, f2) == 16, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_25, f3) == 24, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_25, f4) == 32, "NewLang nominal field layout");
typedef struct { nl_heap_array f0; size_t f1; nl_heap_array f2; size_t f3; nl_heap_array f4; size_t f5; nl_heap_array f6; size_t f7; uint32_t f8; } nl_type_32;
_Static_assert(sizeof(nl_type_32) == 104 && _Alignof(nl_type_32) == 8, "NewLang nominal target layout");
_Static_assert(offsetof(nl_type_32, f0) == 0, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_32, f1) == 16, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_32, f2) == 24, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_32, f3) == 40, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_32, f4) == 48, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_32, f5) == 64, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_32, f6) == 72, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_32, f7) == 88, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_32, f8) == 96, "NewLang nominal field layout");
typedef struct { uint8_t tag; } nl_type_11;
_Static_assert(sizeof(nl_type_11) == 1 && _Alignof(nl_type_11) == 1 && offsetof(nl_type_11, tag) == 0, "NewLang closed sum target layout");
typedef struct { uint8_t tag; union { size_t variant_1; nl_type_11 variant_2; }; } nl_type_12;
_Static_assert(sizeof(nl_type_12) == 16 && _Alignof(nl_type_12) == 8 && offsetof(nl_type_12, tag) == 0, "NewLang closed sum target layout");
_Static_assert(offsetof(nl_type_12, variant_1) == 8 && sizeof(size_t) == 8 && _Alignof(size_t) == 8, "NewLang payload target layout");
_Static_assert(offsetof(nl_type_12, variant_2) == 8 && sizeof(nl_type_11) == 1 && _Alignof(nl_type_11) == 1, "NewLang payload target layout");
typedef struct { uint8_t tag; union { nl_type_20 some; }; } nl_type_21;
_Static_assert(sizeof(nl_type_21) == 24 && _Alignof(nl_type_21) == 8 && offsetof(nl_type_21, tag) == 0, "NewLang closed sum target layout");
_Static_assert(offsetof(nl_type_21, some) == 8 && sizeof(nl_type_20) == 16 && _Alignof(nl_type_20) == 8, "NewLang payload target layout");
typedef struct { uint8_t tag; union { nl_type_22 some; }; } nl_type_23;
_Static_assert(sizeof(nl_type_23) == 24 && _Alignof(nl_type_23) == 8 && offsetof(nl_type_23, tag) == 0, "NewLang closed sum target layout");
_Static_assert(offsetof(nl_type_23, some) == 8 && sizeof(nl_type_22) == 16 && _Alignof(nl_type_22) == 8, "NewLang payload target layout");
typedef struct { uint8_t tag; union { size_t some; }; } nl_type_24;
_Static_assert(sizeof(nl_type_24) == 16 && _Alignof(nl_type_24) == 8 && offsetof(nl_type_24, tag) == 0, "NewLang closed sum target layout");
_Static_assert(offsetof(nl_type_24, some) == 8 && sizeof(size_t) == 8 && _Alignof(size_t) == 8, "NewLang payload target layout");
typedef struct { uint8_t tag; union { nl_type_25 some; }; } nl_type_26;
_Static_assert(sizeof(nl_type_26) == 48 && _Alignof(nl_type_26) == 8 && offsetof(nl_type_26, tag) == 0, "NewLang closed sum target layout");
_Static_assert(offsetof(nl_type_26, some) == 8 && sizeof(nl_type_25) == 40 && _Alignof(nl_type_25) == 8, "NewLang payload target layout");
typedef struct { uint8_t tag; union { nl_heap_array some; }; } nl_type_28;
_Static_assert(sizeof(nl_type_28) == 24 && _Alignof(nl_type_28) == 8 && offsetof(nl_type_28, tag) == 0, "NewLang closed sum target layout");
_Static_assert(offsetof(nl_type_28, some) == 8 && sizeof(nl_heap_array) == 16 && _Alignof(nl_heap_array) == 8, "NewLang payload target layout");
typedef struct { uint8_t tag; union { nl_heap_array some; }; } nl_type_30;
_Static_assert(sizeof(nl_type_30) == 24 && _Alignof(nl_type_30) == 8 && offsetof(nl_type_30, tag) == 0, "NewLang closed sum target layout");
_Static_assert(offsetof(nl_type_30, some) == 8 && sizeof(nl_heap_array) == 16 && _Alignof(nl_heap_array) == 8, "NewLang payload target layout");
typedef struct { uint8_t tag; union { nl_type_32 some; }; } nl_type_33;
_Static_assert(sizeof(nl_type_33) == 112 && _Alignof(nl_type_33) == 8 && offsetof(nl_type_33, tag) == 0, "NewLang closed sum target layout");
_Static_assert(offsetof(nl_type_33, some) == 8 && sizeof(nl_type_32) == 104 && _Alignof(nl_type_32) == 8, "NewLang payload target layout");
typedef struct { uint8_t tag; union { nl_heap_array some; }; } nl_type_34;
_Static_assert(sizeof(nl_type_34) == 24 && _Alignof(nl_type_34) == 8 && offsetof(nl_type_34, tag) == 0, "NewLang closed sum target layout");
_Static_assert(offsetof(nl_type_34, some) == 8 && sizeof(nl_heap_array) == 16 && _Alignof(nl_heap_array) == 8, "NewLang payload target layout");
typedef struct { uint8_t elements[1]; } nl_type_13;
_Static_assert(sizeof(nl_type_13) == 1 && _Alignof(nl_type_13) == 1, "NewLang Array target layout");
typedef struct { uint8_t elements[3]; } nl_type_14;
_Static_assert(sizeof(nl_type_14) == 3 && _Alignof(nl_type_14) == 1, "NewLang Array target layout");
typedef struct { uint8_t elements[2]; } nl_type_15;
_Static_assert(sizeof(nl_type_15) == 2 && _Alignof(nl_type_15) == 1, "NewLang Array target layout");
typedef struct { uint8_t elements[23]; } nl_type_16;
_Static_assert(sizeof(nl_type_16) == 23 && _Alignof(nl_type_16) == 1, "NewLang Array target layout");
typedef struct { uint8_t elements[18]; } nl_type_17;
_Static_assert(sizeof(nl_type_17) == 18 && _Alignof(nl_type_17) == 1, "NewLang Array target layout");
typedef struct { uint8_t elements[5]; } nl_type_18;
_Static_assert(sizeof(nl_type_18) == 5 && _Alignof(nl_type_18) == 1, "NewLang Array target layout");
typedef struct { uint8_t elements[17]; } nl_type_19;
_Static_assert(sizeof(nl_type_19) == 17 && _Alignof(nl_type_19) == 1, "NewLang Array target layout");
typedef struct { const uint8_t *data; size_t length; } nl_read_span_type_6;
typedef struct { uint8_t *data; size_t length; } nl_write_span_type_6;
typedef struct { const size_t *data; size_t length; } nl_read_span_type_7;
typedef struct { size_t *data; size_t length; } nl_write_span_type_7;
typedef struct { const nl_type_25 *data; size_t length; } nl_read_span_type_25;
typedef struct { nl_type_25 *data; size_t length; } nl_write_span_type_25;
static nl_type_33 nl_fn_47(const nl_heap_array nl_local_5, const nl_heap_array nl_local_6);
static nl_type_33 nl_fn_46(const size_t nl_local_1, const size_t nl_local_2);
static nl_type_28 nl_fn_28(const nl_read_span_type_6 nl_local_34, const size_t nl_local_35);
static _Bool nl_fn_54(nl_type_32 *const nl_local_24, const size_t nl_local_25);
static _Bool nl_fn_52(nl_type_32 *const nl_local_38, const size_t nl_local_39);
static _Bool nl_fn_35(nl_type_32 *const nl_local_21, const size_t nl_local_22, const nl_read_span_type_6 nl_local_23);
static nl_type_12 nl_fn_36(nl_type_32 *const nl_local_16, const size_t nl_local_17, const nl_read_span_type_6 nl_local_18);
static nl_type_12 nl_fn_37(nl_type_32 *const nl_local_9, const size_t nl_local_10, const nl_read_span_type_6 nl_local_11);
static nl_type_12 nl_fn_34(nl_type_32 *const nl_local_57, const size_t nl_local_58, const nl_read_span_type_6 nl_local_59);
static _Bool nl_fn_53(nl_type_32 *const nl_local_134, const size_t nl_local_135);
static nl_type_24 nl_fn_56(nl_type_32 *const nl_local_131, const size_t nl_local_132, const size_t nl_local_133);
static nl_type_12 nl_fn_22(nl_type_32 *const nl_local_125, const size_t nl_local_126, const size_t nl_local_127);
static nl_type_12 nl_fn_23(nl_type_32 *const nl_local_118, const size_t nl_local_119, const size_t nl_local_120);
static nl_type_12 nl_fn_20(nl_type_32 *const nl_local_112, const size_t nl_local_113);
static void nl_fn_13(nl_type_32 *const nl_local_5);
static nl_type_12 nl_fn_51(nl_type_32 *const nl_local_181, const nl_read_span_type_6 nl_local_182, const nl_read_span_type_6 nl_local_183);
static _Bool nl_fn_55(nl_type_32 *const nl_local_209, const nl_type_25 nl_local_210);
static _Bool nl_fn_64(nl_type_32 *const nl_local_199);
static void nl_fn_15(nl_type_32 *const nl_local_174);
static size_t nl_fn_63(nl_type_32 *const nl_local_250, const size_t nl_local_251);
static size_t nl_fn_65(nl_type_32 *const nl_local_301, const size_t nl_local_302);
static void nl_fn_14(nl_type_32 *const nl_local_249);
static void nl_fn_12(nl_type_32 *const nl_local_306);
static void nl_fn_43(void);
static void nl_fn_10(nl_type_32 *const nl_local_2);
static size_t nl_fn_11(const nl_type_12 nl_local_2);
static void nl_fn_16(const nl_type_32 *const nl_local_2);
static void nl_fn_17(const nl_type_32 nl_local_2);
static size_t nl_fn_18(const nl_read_span_type_6 nl_local_2);
static size_t nl_fn_19(const nl_type_32 *const nl_local_3, const nl_read_span_type_6 nl_local_4);
static _Bool nl_fn_21(nl_type_32 *const nl_local_4, const size_t nl_local_5, const size_t nl_local_6);
static uint8_t nl_fn_24(void);
static void nl_fn_29(const nl_type_32 *const nl_local_4, const nl_read_span_type_6 nl_local_5, const size_t nl_local_6);
static nl_type_24 nl_fn_30(const nl_type_32 *const nl_local_4, const nl_read_span_type_6 nl_local_5, const size_t nl_local_6);
static void nl_fn_31(nl_type_32 *const nl_local_2);
static size_t nl_fn_32(void);
static size_t nl_fn_33(const nl_type_32 *const nl_local_2);
static uint8_t nl_fn_38(void);
static size_t nl_fn_39(const size_t nl_local_3, const size_t nl_local_4);
static size_t nl_fn_40(void);
static nl_type_26 nl_fn_41(const nl_type_32 *const nl_local_2);
static nl_type_23 nl_fn_42(const nl_type_32 *const nl_local_3, const size_t nl_local_4);
static _Bool nl_fn_44(nl_type_32 *const nl_local_3, const size_t nl_local_4);
static _Bool nl_fn_26(nl_type_32 *const nl_local_2);
static _Bool nl_fn_25(nl_type_32 *const nl_local_2);
static _Bool nl_fn_27(nl_type_32 *const nl_local_3, const size_t nl_local_4);
static _Bool nl_fn_45(const nl_read_span_type_6 nl_local_4, const size_t nl_local_5, const nl_read_span_type_6 nl_local_6);
static nl_type_21 nl_fn_48(const nl_type_32 *const nl_local_3, const size_t nl_local_4);
static _Bool nl_fn_49(nl_type_32 *const nl_local_3, const nl_type_25 nl_local_4);
static uint8_t nl_fn_50(const nl_type_12 nl_local_2);
static nl_type_18 nl_fn_57(void);
static nl_type_19 nl_fn_58(void);
static _Bool nl_fn_59(const nl_type_32 *const nl_local_3, const nl_read_span_type_6 nl_local_4);
static nl_type_16 nl_fn_60(void);
static nl_type_16 nl_fn_61(void);
static nl_type_17 nl_fn_62(void);
static nl_type_13 nl_fn_66(void);
static nl_type_15 nl_fn_67(void);
static nl_type_14 nl_fn_68(void);

static nl_type_33 nl_fn_47(const nl_heap_array nl_local_5, const nl_heap_array nl_local_6)
{
    (void)nl_local_5;
    (void)nl_local_6;
    const size_t nl_call_2 = nl_fn_32();
    nl_type_34 nl_result_3 = {.tag = 1};
    if (nl_try_heap_array(&nl_result_3.some, nl_call_2, sizeof(nl_type_25)))
        nl_result_3.tag = 2;
    const nl_type_34 nl_matched_1_4 = nl_result_3;
    nl_type_33 nl_match_value_1_4;
    switch (nl_matched_1_4.tag) {
    case 1: {
        nl_release_heap(nl_local_5);
        nl_release_heap(nl_local_6);
        nl_type_33 nl_result_8 = {.tag = 1};
        nl_match_value_1_4 = nl_result_8;
        break;
    }
    case 2: {
        const nl_heap_array nl_local_8 = nl_matched_1_4.some;
        (void)nl_local_8;
        nl_type_28 nl_result_3 = {.tag = 1};
        if (nl_try_heap_array(&nl_result_3.some, ((size_t)UINTMAX_C(8)), sizeof(uint8_t)))
            nl_result_3.tag = 2;
        const nl_type_28 nl_matched_2_4 = nl_result_3;
        nl_type_33 nl_match_value_2_4;
        switch (nl_matched_2_4.tag) {
        case 1: {
            nl_release_heap(nl_local_5);
            nl_release_heap(nl_local_6);
            nl_release_heap(nl_local_8);
            nl_type_33 nl_result_11 = {.tag = 1};
            nl_match_value_2_4 = nl_result_11;
            break;
        }
        case 2: {
            const nl_heap_array nl_local_9 = nl_matched_2_4.some;
            (void)nl_local_9;
            const nl_heap_array nl_member_4 = nl_local_5;
            const size_t nl_member_6 = ((size_t)UINTMAX_C(0));
            const nl_heap_array nl_member_8 = nl_local_6;
            const size_t nl_member_10 = ((size_t)UINTMAX_C(1));
            const nl_heap_array nl_member_12 = nl_local_8;
            const size_t nl_member_14 = ((size_t)UINTMAX_C(0));
            const nl_heap_array nl_member_16 = nl_local_9;
            const size_t nl_member_18 = ((size_t)UINTMAX_C(0));
            const uint32_t nl_member_20 = ((uint32_t)UINTMAX_C(0));
            const nl_type_32 nl_product_2 = { .f0 = nl_member_4, .f1 = nl_member_6, .f2 = nl_member_8, .f3 = nl_member_10, .f4 = nl_member_12, .f5 = nl_member_14, .f6 = nl_member_16, .f7 = nl_member_18, .f8 = nl_member_20, };
            nl_type_33 nl_result_21 = {.tag = 2, .some = nl_product_2};
            nl_match_value_2_4 = nl_result_21;
            break;
        }
        default: abort();
        }
        nl_match_value_1_4 = nl_match_value_2_4;
        break;
    }
    default: abort();
    }
    return nl_match_value_1_4;
}

static nl_type_33 nl_fn_46(const size_t nl_local_1, const size_t nl_local_2)
{
    (void)nl_local_1;
    (void)nl_local_2;
    nl_type_28 nl_result_3 = {.tag = 1};
    if (nl_try_heap_array(&nl_result_3.some, nl_local_1, sizeof(uint8_t)))
        nl_result_3.tag = 2;
    const nl_type_28 nl_matched_1_4 = nl_result_3;
    nl_type_33 nl_match_value_1_4;
    switch (nl_matched_1_4.tag) {
    case 1: {
        nl_type_33 nl_result_2 = {.tag = 1};
        nl_match_value_1_4 = nl_result_2;
        break;
    }
    case 2: {
        const nl_heap_array nl_local_3 = nl_matched_1_4.some;
        (void)nl_local_3;
        nl_type_30 nl_result_3 = {.tag = 1};
        if (nl_try_heap_array(&nl_result_3.some, nl_local_2, sizeof(size_t)))
            nl_result_3.tag = 2;
        const nl_type_30 nl_matched_2_4 = nl_result_3;
        nl_type_33 nl_match_value_2_4;
        switch (nl_matched_2_4.tag) {
        case 1: {
            nl_release_heap(nl_local_3);
            nl_type_33 nl_result_5 = {.tag = 1};
            nl_match_value_2_4 = nl_result_5;
            break;
        }
        case 2: {
            const nl_heap_array nl_local_4 = nl_matched_2_4.some;
            (void)nl_local_4;
            const nl_heap_array nl_actual_2_0 = nl_local_3;
            const nl_heap_array nl_actual_2_1 = nl_local_4;
            const nl_type_33 nl_call_2 = nl_fn_47(nl_actual_2_0, nl_actual_2_1);
            nl_match_value_2_4 = nl_call_2;
            break;
        }
        default: abort();
        }
        nl_match_value_1_4 = nl_match_value_2_4;
        break;
    }
    default: abort();
    }
    return nl_match_value_1_4;
}

static nl_type_28 nl_fn_28(const nl_read_span_type_6 nl_local_34, const size_t nl_local_35)
{
    (void)nl_local_34;
    (void)nl_local_35;
    nl_type_28 nl_result_3 = {.tag = 1};
    if (nl_try_heap_array(&nl_result_3.some, nl_local_35, sizeof(uint8_t)))
        nl_result_3.tag = 2;
    const nl_type_28 nl_matched_1_4 = nl_result_3;
    nl_type_28 nl_match_value_1_4;
    switch (nl_matched_1_4.tag) {
    case 1: {
        nl_type_28 nl_result_2 = {.tag = 1};
        nl_match_value_1_4 = nl_result_2;
        break;
    }
    case 2: {
        nl_heap_array nl_local_36 = nl_matched_1_4.some;
        (void)nl_local_36;
        _Bool nl_loan_result_2;
        {
            nl_heap_array *const nl_local_37 = &nl_local_36;
            (void)nl_local_37;
            nl_heap_array *const nl_actual_5_0 = nl_local_37;
            const nl_write_span_type_6 nl_span_5 = { (uint8_t *)nl_actual_5_0->data, nl_actual_5_0->length };
            (void)nl_span_5;
            const nl_write_span_type_6 nl_local_38 = nl_span_5;
            (void)nl_local_38;
            const nl_read_span_type_6 nl_actual_9_0 = nl_local_34;
            const size_t nl_span_length_9 = nl_actual_9_0.length;
            const size_t nl_int_12_0 = nl_span_length_9;
            const nl_write_span_type_6 nl_actual_11_0 = nl_local_38;
            const size_t nl_span_length_11 = nl_actual_11_0.length;
            const size_t nl_int_12_1 = nl_span_length_11;
            const _Bool nl_binary_12 = (_Bool)((uintmax_t)nl_int_12_0 <= (uintmax_t)nl_int_12_1);
            _Bool nl_if_value_3_13;
            if (nl_binary_12) {
                const nl_write_span_type_6 nl_actual_6_0 = nl_local_38;
                const size_t nl_actual_6_1 = ((size_t)UINTMAX_C(0));
                const nl_read_span_type_6 nl_actual_5_0 = nl_local_34;
                const size_t nl_span_length_5 = nl_actual_5_0.length;
                const size_t nl_actual_6_2 = nl_span_length_5;
                const nl_write_span_type_6 nl_span_6 = { nl_actual_6_2 ? nl_actual_6_0.data + nl_actual_6_1 : NULL, nl_actual_6_2 };
                (void)nl_span_6;
                const nl_write_span_type_6 nl_actual_8_0 = nl_span_6;
                const nl_read_span_type_6 nl_actual_8_1 = nl_local_34;
                if (nl_actual_8_0.length)
                    memmove(nl_actual_8_0.data, nl_actual_8_1.data, nl_actual_8_0.length * sizeof(*nl_actual_8_0.data));
                nl_if_value_3_13 = ((_Bool)1);
            } else {
                nl_if_value_3_13 = ((_Bool)0);
            }
            nl_loan_result_2 = nl_if_value_3_13;
        }
        const _Bool nl_local_39 = nl_loan_result_2;
        (void)nl_local_39;
        nl_type_28 nl_if_value_2_17;
        if (nl_local_39) {
            nl_type_28 nl_result_3 = {.tag = 2, .some = nl_local_36};
            nl_if_value_2_17 = nl_result_3;
        } else {
            nl_release_heap(nl_local_36);
            nl_type_28 nl_result_5 = {.tag = 1};
            nl_if_value_2_17 = nl_result_5;
        }
        nl_match_value_1_4 = nl_if_value_2_17;
        break;
    }
    default: abort();
    }
    return nl_match_value_1_4;
}

static _Bool nl_fn_54(nl_type_32 *const nl_local_24, const size_t nl_local_25)
{
    (void)nl_local_24;
    (void)nl_local_25;
    size_t *const nl_field_ref_3 = &(nl_local_24->f1);
    const size_t nl_read_4 = *nl_field_ref_3;
    const size_t nl_local_26 = nl_read_4;
    (void)nl_local_26;
    const size_t nl_int_9_0 = nl_local_26;
    const size_t nl_call_8 = nl_fn_40();
    const size_t nl_int_9_1 = nl_call_8;
    const _Bool nl_binary_9 = (_Bool)((uintmax_t)nl_int_9_0 > (uintmax_t)nl_int_9_1);
    _Bool nl_if_value_1_10;
    if (nl_binary_9) {
        nl_if_value_1_10 = 1;
    } else {
        const size_t nl_int_4_0 = nl_local_25;
        const size_t nl_call_3 = nl_fn_40();
        const size_t nl_int_4_1 = nl_call_3;
        const _Bool nl_binary_4 = (_Bool)((uintmax_t)nl_int_4_0 > (uintmax_t)nl_int_4_1);
        nl_if_value_1_10 = nl_binary_4;
    }
    if (nl_if_value_1_10) {
        return ((_Bool)0);
    } else {
    }
    const size_t nl_int_16_0 = nl_local_26;
    const size_t nl_int_16_1 = nl_local_25;
    const size_t nl_binary_16 = (size_t)((uintmax_t)nl_int_16_0 + (uintmax_t)nl_int_16_1);
    const size_t nl_local_28 = nl_binary_16;
    (void)nl_local_28;
    nl_heap_array *const nl_field_ref_20 = &(nl_local_24->f0);
    nl_heap_array *const nl_actual_21_0 = nl_field_ref_20;
    const nl_write_span_type_6 nl_span_21 = { (uint8_t *)nl_actual_21_0->data, nl_actual_21_0->length };
    (void)nl_span_21;
    const nl_write_span_type_6 nl_actual_22_0 = nl_span_21;
    const size_t nl_span_length_22 = nl_actual_22_0.length;
    const size_t nl_local_29 = nl_span_length_22;
    (void)nl_local_29;
    const _Bool nl_binary_27 = nl_local_28 <= nl_local_29;
    if (nl_binary_27) {
        return ((_Bool)1);
    } else {
    }
    nl_heap_array *const nl_field_ref_33 = &(nl_local_24->f0);
    nl_heap_array *const nl_actual_34_0 = nl_field_ref_33;
    const nl_write_span_type_6 nl_span_34 = { (uint8_t *)nl_actual_34_0->data, nl_actual_34_0->length };
    (void)nl_span_34;
    const nl_write_span_type_6 nl_actual_31_0 = nl_span_34;
    const size_t nl_actual_35_0 = nl_local_29;
    const size_t nl_actual_35_1 = nl_local_28;
    const size_t nl_call_35 = nl_fn_39(nl_actual_35_0, nl_actual_35_1);
    const size_t nl_actual_31_1 = nl_call_35;
    const nl_type_28 nl_call_31 = nl_fn_28((nl_read_span_type_6){ nl_actual_31_0.data, nl_actual_31_0.length }, nl_actual_31_1);
    const nl_type_28 nl_matched_1_38 = nl_call_31;
    _Bool nl_match_value_1_38;
    switch (nl_matched_1_38.tag) {
    case 1: {
        nl_match_value_1_38 = ((_Bool)0);
        break;
    }
    case 2: {
        const nl_heap_array nl_local_36 = nl_matched_1_38.some;
        (void)nl_local_36;
        nl_heap_array *const nl_field_ref_4 = &(nl_local_24->f0);
        const nl_heap_array nl_incoming_2 = nl_local_36;
        const nl_heap_array nl_replace_old_2 = *nl_field_ref_4;
        *nl_field_ref_4 = nl_incoming_2;
        nl_release_heap(nl_replace_old_2);
        nl_match_value_1_38 = ((_Bool)1);
        break;
    }
    default: abort();
    }
    return nl_match_value_1_38;
}

static _Bool nl_fn_52(nl_type_32 *const nl_local_38, const size_t nl_local_39)
{
    (void)nl_local_38;
    (void)nl_local_39;
    size_t *const nl_field_ref_3 = &(nl_local_38->f3);
    const size_t nl_read_4 = *nl_field_ref_3;
    const size_t nl_local_40 = nl_read_4;
    (void)nl_local_40;
    const size_t nl_int_9_0 = nl_local_40;
    const size_t nl_call_8 = nl_fn_40();
    const size_t nl_int_9_1 = nl_call_8;
    const _Bool nl_binary_9 = (_Bool)((uintmax_t)nl_int_9_0 > (uintmax_t)nl_int_9_1);
    _Bool nl_if_value_1_10;
    if (nl_binary_9) {
        nl_if_value_1_10 = 1;
    } else {
        const size_t nl_int_4_0 = nl_local_39;
        const size_t nl_call_3 = nl_fn_40();
        const size_t nl_int_4_1 = nl_call_3;
        const _Bool nl_binary_4 = (_Bool)((uintmax_t)nl_int_4_0 > (uintmax_t)nl_int_4_1);
        nl_if_value_1_10 = nl_binary_4;
    }
    if (nl_if_value_1_10) {
        return ((_Bool)0);
    } else {
    }
    const size_t nl_int_16_0 = nl_local_40;
    const size_t nl_int_16_1 = nl_local_39;
    const size_t nl_binary_16 = (size_t)((uintmax_t)nl_int_16_0 + (uintmax_t)nl_int_16_1);
    const size_t nl_local_42 = nl_binary_16;
    (void)nl_local_42;
    nl_heap_array *const nl_field_ref_20 = &(nl_local_38->f2);
    nl_heap_array *const nl_actual_21_0 = nl_field_ref_20;
    const nl_write_span_type_7 nl_span_21 = { (size_t *)nl_actual_21_0->data, nl_actual_21_0->length };
    (void)nl_span_21;
    const nl_write_span_type_7 nl_actual_22_0 = nl_span_21;
    const size_t nl_span_length_22 = nl_actual_22_0.length;
    const size_t nl_local_43 = nl_span_length_22;
    (void)nl_local_43;
    const _Bool nl_binary_27 = nl_local_42 <= nl_local_43;
    if (nl_binary_27) {
        return ((_Bool)1);
    } else {
    }
    const size_t nl_actual_31_0 = nl_local_43;
    const size_t nl_actual_31_1 = nl_local_42;
    const size_t nl_call_31 = nl_fn_39(nl_actual_31_0, nl_actual_31_1);
    nl_type_30 nl_result_34 = {.tag = 1};
    if (nl_try_heap_array(&nl_result_34.some, nl_call_31, sizeof(size_t)))
        nl_result_34.tag = 2;
    const nl_type_30 nl_matched_1_35 = nl_result_34;
    _Bool nl_match_value_1_35;
    switch (nl_matched_1_35.tag) {
    case 1: {
        nl_match_value_1_35 = ((_Bool)0);
        break;
    }
    case 2: {
        const nl_heap_array nl_local_48 = nl_matched_1_35.some;
        (void)nl_local_48;
        nl_heap_array *const nl_field_ref_4 = &(nl_local_38->f2);
        const nl_heap_array nl_incoming_2 = nl_local_48;
        const nl_heap_array nl_replace_old_2 = *nl_field_ref_4;
        *nl_field_ref_4 = nl_incoming_2;
        nl_release_heap(nl_replace_old_2);
        nl_type_32 *const nl_actual_8_0 = nl_local_38;
        nl_fn_31(nl_actual_8_0);
        nl_match_value_1_35 = ((_Bool)1);
        break;
    }
    default: abort();
    }
    return nl_match_value_1_35;
}

static _Bool nl_fn_35(nl_type_32 *const nl_local_21, const size_t nl_local_22, const nl_read_span_type_6 nl_local_23)
{
    (void)nl_local_21;
    (void)nl_local_22;
    (void)nl_local_23;
    nl_type_32 *const nl_actual_2_0 = nl_local_21;
    const nl_read_span_type_6 nl_actual_5_0 = nl_local_23;
    const size_t nl_span_length_5 = nl_actual_5_0.length;
    const size_t nl_actual_2_1 = nl_span_length_5;
    const _Bool nl_call_2 = nl_fn_54(nl_actual_2_0, nl_actual_2_1);
    const _Bool nl_binary_6 = !nl_call_2;
    _Bool nl_if_value_1_7;
    if (nl_binary_6) {
        nl_if_value_1_7 = 1;
    } else {
        nl_type_32 *const nl_actual_2_0 = nl_local_21;
        const nl_read_span_type_6 nl_actual_4_0 = nl_local_23;
        const size_t nl_call_4 = nl_fn_18(nl_actual_4_0);
        const size_t nl_actual_2_1 = nl_call_4;
        const _Bool nl_call_2 = nl_fn_52(nl_actual_2_0, nl_actual_2_1);
        const _Bool nl_binary_6 = !nl_call_2;
        nl_if_value_1_7 = nl_binary_6;
    }
    if (nl_if_value_1_7) {
        return ((_Bool)0);
    } else {
    }
    nl_heap_array *const nl_field_ref_12 = &(nl_local_21->f0);
    nl_heap_array *const nl_actual_13_0 = nl_field_ref_12;
    const nl_write_span_type_6 nl_span_13 = { (uint8_t *)nl_actual_13_0->data, nl_actual_13_0->length };
    (void)nl_span_13;
    const nl_write_span_type_6 nl_local_36 = nl_span_13;
    (void)nl_local_36;
    size_t *const nl_field_ref_17 = &(nl_local_21->f1);
    const size_t nl_read_18 = *nl_field_ref_17;
    const size_t nl_local_37 = nl_read_18;
    (void)nl_local_37;
    const _Bool nl_binary_23 = nl_local_22 > nl_local_37;
    _Bool nl_if_value_1_24;
    if (nl_binary_23) {
        nl_if_value_1_24 = 1;
    } else {
        const size_t nl_int_5_0 = nl_local_37;
        const nl_write_span_type_6 nl_actual_4_0 = nl_local_36;
        const size_t nl_span_length_4 = nl_actual_4_0.length;
        const size_t nl_int_5_1 = nl_span_length_4;
        const _Bool nl_binary_5 = (_Bool)((uintmax_t)nl_int_5_0 > (uintmax_t)nl_int_5_1);
        nl_if_value_1_24 = nl_binary_5;
    }
    if (nl_if_value_1_24) {
        return ((_Bool)0);
    } else {
    }
    const nl_read_span_type_6 nl_actual_29_0 = nl_local_23;
    const size_t nl_span_length_29 = nl_actual_29_0.length;
    const size_t nl_local_38 = nl_span_length_29;
    (void)nl_local_38;
    const size_t nl_int_37_0 = nl_local_38;
    const nl_write_span_type_6 nl_actual_34_0 = nl_local_36;
    const size_t nl_span_length_34 = nl_actual_34_0.length;
    const size_t nl_int_36_0 = nl_span_length_34;
    const size_t nl_int_36_1 = nl_local_37;
    const size_t nl_binary_36 = (size_t)((uintmax_t)nl_int_36_0 - (uintmax_t)nl_int_36_1);
    const size_t nl_int_37_1 = nl_binary_36;
    const _Bool nl_binary_37 = (_Bool)((uintmax_t)nl_int_37_0 > (uintmax_t)nl_int_37_1);
    if (nl_binary_37) {
        return ((_Bool)0);
    } else {
    }
    const size_t nl_int_43_0 = nl_local_37;
    const size_t nl_int_43_1 = nl_local_22;
    const size_t nl_binary_43 = (size_t)((uintmax_t)nl_int_43_0 - (uintmax_t)nl_int_43_1);
    const size_t nl_local_39 = nl_binary_43;
    (void)nl_local_39;
    const nl_write_span_type_6 nl_actual_51_0 = nl_local_36;
    const size_t nl_int_49_0 = nl_local_22;
    const size_t nl_int_49_1 = nl_local_38;
    const size_t nl_binary_49 = (size_t)((uintmax_t)nl_int_49_0 + (uintmax_t)nl_int_49_1);
    const size_t nl_actual_51_1 = nl_binary_49;
    const size_t nl_actual_51_2 = nl_local_39;
    const nl_write_span_type_6 nl_span_51 = { nl_actual_51_2 ? nl_actual_51_0.data + nl_actual_51_1 : NULL, nl_actual_51_2 };
    (void)nl_span_51;
    const nl_write_span_type_6 nl_actual_56_0 = nl_span_51;
    const nl_write_span_type_6 nl_actual_55_0 = nl_local_36;
    const size_t nl_actual_55_1 = nl_local_22;
    const size_t nl_actual_55_2 = nl_local_39;
    const nl_write_span_type_6 nl_span_55 = { nl_actual_55_2 ? nl_actual_55_0.data + nl_actual_55_1 : NULL, nl_actual_55_2 };
    (void)nl_span_55;
    const nl_write_span_type_6 nl_actual_56_1 = nl_span_55;
    if (nl_actual_56_0.length)
        memmove(nl_actual_56_0.data, nl_actual_56_1.data, nl_actual_56_0.length * sizeof(*nl_actual_56_0.data));
    const nl_write_span_type_6 nl_actual_61_0 = nl_local_36;
    const size_t nl_actual_61_1 = nl_local_22;
    const size_t nl_actual_61_2 = nl_local_38;
    const nl_write_span_type_6 nl_span_61 = { nl_actual_61_2 ? nl_actual_61_0.data + nl_actual_61_1 : NULL, nl_actual_61_2 };
    (void)nl_span_61;
    const nl_write_span_type_6 nl_actual_63_0 = nl_span_61;
    const nl_read_span_type_6 nl_actual_63_1 = nl_local_23;
    if (nl_actual_63_0.length)
        memmove(nl_actual_63_0.data, nl_actual_63_1.data, nl_actual_63_0.length * sizeof(*nl_actual_63_0.data));
    size_t *const nl_field_ref_67 = &(nl_local_21->f1);
    const size_t nl_int_70_0 = nl_local_37;
    const size_t nl_int_70_1 = nl_local_38;
    const size_t nl_binary_70 = (size_t)((uintmax_t)nl_int_70_0 + (uintmax_t)nl_int_70_1);
    const size_t nl_incoming_65 = nl_binary_70;
    *nl_field_ref_67 = nl_incoming_65;
    nl_type_32 *const nl_actual_72_0 = nl_local_21;
    nl_fn_31(nl_actual_72_0);
    return ((_Bool)1);
}

static nl_type_12 nl_fn_36(nl_type_32 *const nl_local_16, const size_t nl_local_17, const nl_read_span_type_6 nl_local_18)
{
    (void)nl_local_16;
    (void)nl_local_17;
    (void)nl_local_18;
    const size_t nl_int_6_0 = nl_local_17;
    size_t *const nl_field_ref_4 = &(nl_local_16->f1);
    const size_t nl_read_5 = *nl_field_ref_4;
    const size_t nl_int_6_1 = nl_read_5;
    const _Bool nl_binary_6 = (_Bool)((uintmax_t)nl_int_6_0 > (uintmax_t)nl_int_6_1);
    if (nl_binary_6) {
        nl_type_11 nl_result_2 = {.tag = 1};
        nl_type_12 nl_result_3 = {.tag = 2, .variant_2 = nl_result_2};
        return nl_result_3;
    } else {
    }
    nl_type_32 *const nl_actual_10_0 = nl_local_16;
    const size_t nl_call_10 = nl_fn_33(nl_actual_10_0);
    const size_t nl_int_13_0 = nl_call_10;
    const size_t nl_int_13_1 = ((size_t)UINTMAX_C(0));
    const _Bool nl_binary_13 = (_Bool)((uintmax_t)nl_int_13_0 == (uintmax_t)nl_int_13_1);
    if (nl_binary_13) {
        nl_type_11 nl_result_2 = {.tag = 2};
        nl_type_12 nl_result_3 = {.tag = 2, .variant_2 = nl_result_2};
        return nl_result_3;
    } else {
    }
    nl_type_32 *const nl_actual_17_0 = nl_local_16;
    const size_t nl_actual_17_1 = nl_local_17;
    const nl_read_span_type_6 nl_actual_17_2 = nl_local_18;
    const _Bool nl_call_17 = nl_fn_35(nl_actual_17_0, nl_actual_17_1, nl_actual_17_2);
    const _Bool nl_binary_21 = !nl_call_17;
    if (nl_binary_21) {
        nl_type_11 nl_result_2 = {.tag = 3};
        nl_type_12 nl_result_3 = {.tag = 2, .variant_2 = nl_result_2};
        return nl_result_3;
    } else {
    }
    const uint8_t nl_call_26 = nl_fn_38();
    const uint8_t nl_member_27 = nl_call_26;
    const size_t nl_member_29 = nl_local_17;
    const nl_read_span_type_6 nl_actual_31_0 = nl_local_18;
    const size_t nl_span_length_31 = nl_actual_31_0.length;
    const size_t nl_member_32 = nl_span_length_31;
    const size_t nl_member_34 = ((size_t)UINTMAX_C(0));
    uint32_t *const nl_field_ref_36 = &(nl_local_16->f8);
    const uint32_t nl_read_37 = *nl_field_ref_36;
    const uint32_t nl_member_38 = nl_read_37;
    const nl_type_25 nl_product_25 = { .f0 = nl_member_27, .f1 = nl_member_29, .f2 = nl_member_32, .f3 = nl_member_34, .f4 = nl_member_38, };
    const nl_type_25 nl_local_42 = nl_product_25;
    (void)nl_local_42;
    nl_type_32 *const nl_actual_41_0 = nl_local_16;
    const nl_type_25 nl_actual_41_1 = nl_local_42;
    const _Bool nl_call_41 = nl_fn_49(nl_actual_41_0, nl_actual_41_1);
    nl_type_12 nl_if_value_1_44;
    if (nl_call_41) {
        const nl_read_span_type_6 nl_actual_3_0 = nl_local_18;
        const size_t nl_span_length_3 = nl_actual_3_0.length;
        nl_type_12 nl_result_4 = {.tag = 1, .variant_1 = nl_span_length_3};
        nl_if_value_1_44 = nl_result_4;
    } else {
        nl_type_11 nl_result_2 = {.tag = 2};
        nl_type_12 nl_result_3 = {.tag = 2, .variant_2 = nl_result_2};
        nl_if_value_1_44 = nl_result_3;
    }
    return nl_if_value_1_44;
}

static nl_type_12 nl_fn_37(nl_type_32 *const nl_local_9, const size_t nl_local_10, const nl_read_span_type_6 nl_local_11)
{
    (void)nl_local_9;
    (void)nl_local_10;
    (void)nl_local_11;
    nl_type_32 *const nl_actual_2_0 = nl_local_9;
    const size_t nl_actual_2_1 = ((size_t)UINTMAX_C(1));
    const _Bool nl_call_2 = nl_fn_44(nl_actual_2_0, nl_actual_2_1);
    const _Bool nl_binary_5 = !nl_call_2;
    if (nl_binary_5) {
        nl_type_11 nl_result_2 = {.tag = 2};
        nl_type_12 nl_result_3 = {.tag = 2, .variant_2 = nl_result_2};
        return nl_result_3;
    } else {
    }
    nl_type_32 *const nl_actual_9_0 = nl_local_9;
    nl_fn_10(nl_actual_9_0);
    nl_type_32 *const nl_actual_12_0 = nl_local_9;
    const size_t nl_actual_12_1 = nl_local_10;
    const nl_read_span_type_6 nl_actual_12_2 = nl_local_11;
    const nl_type_12 nl_call_12 = nl_fn_36(nl_actual_12_0, nl_actual_12_1, nl_actual_12_2);
    return nl_call_12;
}

static nl_type_12 nl_fn_34(nl_type_32 *const nl_local_57, const size_t nl_local_58, const nl_read_span_type_6 nl_local_59)
{
    (void)nl_local_57;
    (void)nl_local_58;
    (void)nl_local_59;
    nl_type_32 *const nl_actual_2_0 = nl_local_57;
    const size_t nl_actual_2_1 = nl_local_58;
    const nl_type_23 nl_call_2 = nl_fn_42(nl_actual_2_0, nl_actual_2_1);
    const nl_type_23 nl_matched_1_5 = nl_call_2;
    size_t nl_match_value_1_5;
    switch (nl_matched_1_5.tag) {
    case 1: {
        nl_type_11 nl_result_2 = {.tag = 1};
        nl_type_12 nl_result_3 = {.tag = 2, .variant_2 = nl_result_2};
        return nl_result_3;
    }
    case 2: {
        const nl_type_22 nl_local_63 = nl_matched_1_5.some;
        (void)nl_local_63;
        nl_match_value_1_5 = nl_local_63.f0;
        break;
    }
    default: abort();
    }
    const size_t nl_local_64 = nl_match_value_1_5;
    (void)nl_local_64;
    nl_type_32 *const nl_actual_10_0 = nl_local_57;
    const size_t nl_actual_10_1 = ((size_t)UINTMAX_C(2));
    const _Bool nl_call_10 = nl_fn_44(nl_actual_10_0, nl_actual_10_1);
    const _Bool nl_binary_13 = !nl_call_10;
    if (nl_binary_13) {
        nl_type_11 nl_result_2 = {.tag = 2};
        nl_type_12 nl_result_3 = {.tag = 2, .variant_2 = nl_result_2};
        return nl_result_3;
    } else {
    }
    nl_type_32 *const nl_actual_17_0 = nl_local_57;
    nl_fn_10(nl_actual_17_0);
    const uint8_t nl_element_21 = 10;
    const nl_type_13 nl_array_20 = { .elements = { nl_element_21, } };
    const nl_type_13 nl_local_69 = nl_array_20;
    (void)nl_local_69;
    nl_type_12 nl_loan_result_24;
    {
        const nl_type_13 *const nl_local_70 = &nl_local_69;
        (void)nl_local_70;
        nl_type_32 *const nl_actual_26_0 = nl_local_57;
        const size_t nl_actual_26_1 = nl_local_64;
        const nl_type_13 *const nl_actual_30_0 = nl_local_70;
        const nl_read_span_type_6 nl_span_30 = { nl_actual_30_0->elements, 1 };
        (void)nl_span_30;
        const nl_read_span_type_6 nl_actual_26_2 = nl_span_30;
        const nl_type_12 nl_call_26 = nl_fn_36(nl_actual_26_0, nl_actual_26_1, nl_actual_26_2);
        nl_loan_result_24 = nl_call_26;
    }
    const nl_type_12 nl_local_101 = nl_loan_result_24;
    (void)nl_local_101;
    const nl_type_12 nl_matched_1_34 = nl_local_101;
    nl_type_12 nl_match_value_1_34;
    switch (nl_matched_1_34.tag) {
    case 2: {
        const nl_type_11 nl_local_102 = nl_matched_1_34.variant_2;
        (void)nl_local_102;
        nl_type_12 nl_result_3 = {.tag = 2, .variant_2 = nl_local_102};
        nl_match_value_1_34 = nl_result_3;
        break;
    }
    case 1: {
        nl_type_32 *const nl_actual_2_0 = nl_local_57;
        const size_t nl_actual_2_1 = nl_local_64;
        const nl_read_span_type_6 nl_actual_2_2 = nl_local_59;
        const nl_type_12 nl_call_2 = nl_fn_36(nl_actual_2_0, nl_actual_2_1, nl_actual_2_2);
        nl_match_value_1_34 = nl_call_2;
        break;
    }
    default: abort();
    }
    return nl_match_value_1_34;
}

static _Bool nl_fn_53(nl_type_32 *const nl_local_134, const size_t nl_local_135)
{
    (void)nl_local_134;
    (void)nl_local_135;
    size_t *const nl_field_ref_3 = &(nl_local_134->f7);
    const size_t nl_read_4 = *nl_field_ref_3;
    const size_t nl_local_136 = nl_read_4;
    (void)nl_local_136;
    const size_t nl_int_9_0 = nl_local_136;
    const size_t nl_call_8 = nl_fn_40();
    const size_t nl_int_9_1 = nl_call_8;
    const _Bool nl_binary_9 = (_Bool)((uintmax_t)nl_int_9_0 > (uintmax_t)nl_int_9_1);
    _Bool nl_if_value_1_10;
    if (nl_binary_9) {
        nl_if_value_1_10 = 1;
    } else {
        const size_t nl_int_4_0 = nl_local_135;
        const size_t nl_call_3 = nl_fn_40();
        const size_t nl_int_4_1 = nl_call_3;
        const _Bool nl_binary_4 = (_Bool)((uintmax_t)nl_int_4_0 > (uintmax_t)nl_int_4_1);
        nl_if_value_1_10 = nl_binary_4;
    }
    if (nl_if_value_1_10) {
        return ((_Bool)0);
    } else {
    }
    const size_t nl_int_16_0 = nl_local_136;
    const size_t nl_int_16_1 = nl_local_135;
    const size_t nl_binary_16 = (size_t)((uintmax_t)nl_int_16_0 + (uintmax_t)nl_int_16_1);
    const size_t nl_local_138 = nl_binary_16;
    (void)nl_local_138;
    nl_heap_array *const nl_field_ref_20 = &(nl_local_134->f6);
    nl_heap_array *const nl_actual_21_0 = nl_field_ref_20;
    const nl_write_span_type_6 nl_span_21 = { (uint8_t *)nl_actual_21_0->data, nl_actual_21_0->length };
    (void)nl_span_21;
    const nl_write_span_type_6 nl_actual_22_0 = nl_span_21;
    const size_t nl_span_length_22 = nl_actual_22_0.length;
    const size_t nl_local_139 = nl_span_length_22;
    (void)nl_local_139;
    const _Bool nl_binary_27 = nl_local_138 <= nl_local_139;
    if (nl_binary_27) {
        return ((_Bool)1);
    } else {
    }
    nl_heap_array *const nl_field_ref_33 = &(nl_local_134->f6);
    nl_heap_array *const nl_actual_34_0 = nl_field_ref_33;
    const nl_write_span_type_6 nl_span_34 = { (uint8_t *)nl_actual_34_0->data, nl_actual_34_0->length };
    (void)nl_span_34;
    const nl_write_span_type_6 nl_actual_31_0 = nl_span_34;
    const size_t nl_actual_35_0 = nl_local_139;
    const size_t nl_actual_35_1 = nl_local_138;
    const size_t nl_call_35 = nl_fn_39(nl_actual_35_0, nl_actual_35_1);
    const size_t nl_actual_31_1 = nl_call_35;
    const nl_type_28 nl_call_31 = nl_fn_28((nl_read_span_type_6){ nl_actual_31_0.data, nl_actual_31_0.length }, nl_actual_31_1);
    const nl_type_28 nl_matched_1_38 = nl_call_31;
    _Bool nl_match_value_1_38;
    switch (nl_matched_1_38.tag) {
    case 1: {
        nl_match_value_1_38 = ((_Bool)0);
        break;
    }
    case 2: {
        const nl_heap_array nl_local_146 = nl_matched_1_38.some;
        (void)nl_local_146;
        nl_heap_array *const nl_field_ref_4 = &(nl_local_134->f6);
        const nl_heap_array nl_incoming_2 = nl_local_146;
        const nl_heap_array nl_replace_old_2 = *nl_field_ref_4;
        *nl_field_ref_4 = nl_incoming_2;
        nl_release_heap(nl_replace_old_2);
        nl_match_value_1_38 = ((_Bool)1);
        break;
    }
    default: abort();
    }
    return nl_match_value_1_38;
}

static nl_type_24 nl_fn_56(nl_type_32 *const nl_local_131, const size_t nl_local_132, const size_t nl_local_133)
{
    (void)nl_local_131;
    (void)nl_local_132;
    (void)nl_local_133;
    nl_type_32 *const nl_actual_2_0 = nl_local_131;
    const size_t nl_actual_2_1 = nl_local_133;
    const _Bool nl_call_2 = nl_fn_53(nl_actual_2_0, nl_actual_2_1);
    const _Bool nl_binary_5 = !nl_call_2;
    if (nl_binary_5) {
        nl_type_24 nl_result_2 = {.tag = 1};
        return nl_result_2;
    } else {
    }
    nl_heap_array *const nl_field_ref_10 = &(nl_local_131->f0);
    nl_heap_array *const nl_actual_11_0 = nl_field_ref_10;
    const nl_write_span_type_6 nl_span_11 = { (uint8_t *)nl_actual_11_0->data, nl_actual_11_0->length };
    (void)nl_span_11;
    const nl_write_span_type_6 nl_local_146 = nl_span_11;
    (void)nl_local_146;
    nl_heap_array *const nl_field_ref_15 = &(nl_local_131->f6);
    nl_heap_array *const nl_actual_16_0 = nl_field_ref_15;
    const nl_write_span_type_6 nl_span_16 = { (uint8_t *)nl_actual_16_0->data, nl_actual_16_0->length };
    (void)nl_span_16;
    const nl_write_span_type_6 nl_local_147 = nl_span_16;
    (void)nl_local_147;
    size_t *const nl_field_ref_20 = &(nl_local_131->f7);
    const size_t nl_read_21 = *nl_field_ref_20;
    const size_t nl_local_148 = nl_read_21;
    (void)nl_local_148;
    const size_t nl_int_27_0 = nl_local_132;
    const nl_write_span_type_6 nl_actual_26_0 = nl_local_146;
    const size_t nl_span_length_26 = nl_actual_26_0.length;
    const size_t nl_int_27_1 = nl_span_length_26;
    const _Bool nl_binary_27 = (_Bool)((uintmax_t)nl_int_27_0 > (uintmax_t)nl_int_27_1);
    _Bool nl_if_value_1_28;
    if (nl_binary_27) {
        nl_if_value_1_28 = 1;
    } else {
        const size_t nl_int_5_0 = nl_local_148;
        const nl_write_span_type_6 nl_actual_4_0 = nl_local_147;
        const size_t nl_span_length_4 = nl_actual_4_0.length;
        const size_t nl_int_5_1 = nl_span_length_4;
        const _Bool nl_binary_5 = (_Bool)((uintmax_t)nl_int_5_0 > (uintmax_t)nl_int_5_1);
        nl_if_value_1_28 = nl_binary_5;
    }
    if (nl_if_value_1_28) {
        nl_type_24 nl_result_2 = {.tag = 1};
        return nl_result_2;
    } else {
    }
    const size_t nl_int_37_0 = nl_local_133;
    const nl_write_span_type_6 nl_actual_34_0 = nl_local_146;
    const size_t nl_span_length_34 = nl_actual_34_0.length;
    const size_t nl_int_36_0 = nl_span_length_34;
    const size_t nl_int_36_1 = nl_local_132;
    const size_t nl_binary_36 = (size_t)((uintmax_t)nl_int_36_0 - (uintmax_t)nl_int_36_1);
    const size_t nl_int_37_1 = nl_binary_36;
    const _Bool nl_binary_37 = (_Bool)((uintmax_t)nl_int_37_0 > (uintmax_t)nl_int_37_1);
    _Bool nl_if_value_1_38;
    if (nl_binary_37) {
        nl_if_value_1_38 = 1;
    } else {
        const size_t nl_int_7_0 = nl_local_133;
        const nl_write_span_type_6 nl_actual_4_0 = nl_local_147;
        const size_t nl_span_length_4 = nl_actual_4_0.length;
        const size_t nl_int_6_0 = nl_span_length_4;
        const size_t nl_int_6_1 = nl_local_148;
        const size_t nl_binary_6 = (size_t)((uintmax_t)nl_int_6_0 - (uintmax_t)nl_int_6_1);
        const size_t nl_int_7_1 = nl_binary_6;
        const _Bool nl_binary_7 = (_Bool)((uintmax_t)nl_int_7_0 > (uintmax_t)nl_int_7_1);
        nl_if_value_1_38 = nl_binary_7;
    }
    if (nl_if_value_1_38) {
        nl_type_24 nl_result_2 = {.tag = 1};
        return nl_result_2;
    } else {
    }
    const nl_write_span_type_6 nl_actual_45_0 = nl_local_147;
    const size_t nl_actual_45_1 = nl_local_148;
    const size_t nl_actual_45_2 = nl_local_133;
    const nl_write_span_type_6 nl_span_45 = { nl_actual_45_2 ? nl_actual_45_0.data + nl_actual_45_1 : NULL, nl_actual_45_2 };
    (void)nl_span_45;
    const nl_write_span_type_6 nl_actual_50_0 = nl_span_45;
    const nl_write_span_type_6 nl_actual_49_0 = nl_local_146;
    const size_t nl_actual_49_1 = nl_local_132;
    const size_t nl_actual_49_2 = nl_local_133;
    const nl_write_span_type_6 nl_span_49 = { nl_actual_49_2 ? nl_actual_49_0.data + nl_actual_49_1 : NULL, nl_actual_49_2 };
    (void)nl_span_49;
    const nl_write_span_type_6 nl_actual_50_1 = nl_span_49;
    if (nl_actual_50_0.length)
        memmove(nl_actual_50_0.data, nl_actual_50_1.data, nl_actual_50_0.length * sizeof(*nl_actual_50_0.data));
    size_t *const nl_field_ref_54 = &(nl_local_131->f7);
    const size_t nl_int_57_0 = nl_local_148;
    const size_t nl_int_57_1 = nl_local_133;
    const size_t nl_binary_57 = (size_t)((uintmax_t)nl_int_57_0 + (uintmax_t)nl_int_57_1);
    const size_t nl_incoming_52 = nl_binary_57;
    *nl_field_ref_54 = nl_incoming_52;
    nl_type_24 nl_result_60 = {.tag = 2, .some = nl_local_148};
    return nl_result_60;
}

static nl_type_12 nl_fn_22(nl_type_32 *const nl_local_125, const size_t nl_local_126, const size_t nl_local_127)
{
    (void)nl_local_125;
    (void)nl_local_126;
    (void)nl_local_127;
    size_t *const nl_field_ref_3 = &(nl_local_125->f1);
    const size_t nl_read_4 = *nl_field_ref_3;
    const size_t nl_local_128 = nl_read_4;
    (void)nl_local_128;
    const _Bool nl_binary_9 = nl_local_126 > nl_local_128;
    if (nl_binary_9) {
        nl_type_11 nl_result_2 = {.tag = 1};
        nl_type_12 nl_result_3 = {.tag = 2, .variant_2 = nl_result_2};
        return nl_result_3;
    } else {
    }
    const size_t nl_int_17_0 = nl_local_127;
    const size_t nl_int_16_0 = nl_local_128;
    const size_t nl_int_16_1 = nl_local_126;
    const size_t nl_binary_16 = (size_t)((uintmax_t)nl_int_16_0 - (uintmax_t)nl_int_16_1);
    const size_t nl_int_17_1 = nl_binary_16;
    const _Bool nl_binary_17 = (_Bool)((uintmax_t)nl_int_17_0 > (uintmax_t)nl_int_17_1);
    if (nl_binary_17) {
        nl_type_11 nl_result_2 = {.tag = 1};
        nl_type_12 nl_result_3 = {.tag = 2, .variant_2 = nl_result_2};
        return nl_result_3;
    } else {
    }
    nl_type_32 *const nl_actual_21_0 = nl_local_125;
    const size_t nl_call_21 = nl_fn_33(nl_actual_21_0);
    const size_t nl_int_24_0 = nl_call_21;
    const size_t nl_int_24_1 = ((size_t)UINTMAX_C(0));
    const _Bool nl_binary_24 = (_Bool)((uintmax_t)nl_int_24_0 == (uintmax_t)nl_int_24_1);
    if (nl_binary_24) {
        nl_type_11 nl_result_2 = {.tag = 2};
        nl_type_12 nl_result_3 = {.tag = 2, .variant_2 = nl_result_2};
        return nl_result_3;
    } else {
    }
    nl_type_32 *const nl_actual_28_0 = nl_local_125;
    const size_t nl_actual_28_1 = nl_local_126;
    const size_t nl_actual_28_2 = nl_local_127;
    const nl_type_24 nl_call_28 = nl_fn_56(nl_actual_28_0, nl_actual_28_1, nl_actual_28_2);
    const nl_type_24 nl_matched_1_32 = nl_call_28;
    size_t nl_match_value_1_32;
    switch (nl_matched_1_32.tag) {
    case 1: {
        nl_type_11 nl_result_2 = {.tag = 3};
        nl_type_12 nl_result_3 = {.tag = 2, .variant_2 = nl_result_2};
        return nl_result_3;
    }
    case 2: {
        const size_t nl_local_149 = nl_matched_1_32.some;
        (void)nl_local_149;
        nl_match_value_1_32 = nl_local_149;
        break;
    }
    default: abort();
    }
    const size_t nl_local_150 = nl_match_value_1_32;
    (void)nl_local_150;
    nl_type_32 *const nl_actual_37_0 = nl_local_125;
    const size_t nl_actual_37_1 = nl_local_126;
    const size_t nl_actual_37_2 = nl_local_127;
    const _Bool nl_call_37 = nl_fn_21(nl_actual_37_0, nl_actual_37_1, nl_actual_37_2);
    const _Bool nl_binary_41 = !nl_call_37;
    if (nl_binary_41) {
        nl_type_11 nl_result_2 = {.tag = 1};
        nl_type_12 nl_result_3 = {.tag = 2, .variant_2 = nl_result_2};
        return nl_result_3;
    } else {
    }
    const uint8_t nl_call_46 = nl_fn_24();
    const uint8_t nl_member_47 = nl_call_46;
    const size_t nl_member_49 = nl_local_126;
    const size_t nl_member_51 = nl_local_127;
    const size_t nl_member_53 = nl_local_150;
    uint32_t *const nl_field_ref_55 = &(nl_local_125->f8);
    const uint32_t nl_read_56 = *nl_field_ref_55;
    const uint32_t nl_member_57 = nl_read_56;
    const nl_type_25 nl_product_45 = { .f0 = nl_member_47, .f1 = nl_member_49, .f2 = nl_member_51, .f3 = nl_member_53, .f4 = nl_member_57, };
    const nl_type_25 nl_local_156 = nl_product_45;
    (void)nl_local_156;
    nl_type_32 *const nl_actual_60_0 = nl_local_125;
    const nl_type_25 nl_actual_60_1 = nl_local_156;
    const _Bool nl_call_60 = nl_fn_49(nl_actual_60_0, nl_actual_60_1);
    nl_type_12 nl_if_value_1_63;
    if (nl_call_60) {
        nl_type_12 nl_result_3 = {.tag = 1, .variant_1 = nl_local_127};
        nl_if_value_1_63 = nl_result_3;
    } else {
        nl_type_11 nl_result_2 = {.tag = 2};
        nl_type_12 nl_result_3 = {.tag = 2, .variant_2 = nl_result_2};
        nl_if_value_1_63 = nl_result_3;
    }
    return nl_if_value_1_63;
}

static nl_type_12 nl_fn_23(nl_type_32 *const nl_local_118, const size_t nl_local_119, const size_t nl_local_120)
{
    (void)nl_local_118;
    (void)nl_local_119;
    (void)nl_local_120;
    nl_type_32 *const nl_actual_2_0 = nl_local_118;
    const size_t nl_actual_2_1 = ((size_t)UINTMAX_C(1));
    const _Bool nl_call_2 = nl_fn_44(nl_actual_2_0, nl_actual_2_1);
    const _Bool nl_binary_5 = !nl_call_2;
    if (nl_binary_5) {
        nl_type_11 nl_result_2 = {.tag = 2};
        nl_type_12 nl_result_3 = {.tag = 2, .variant_2 = nl_result_2};
        return nl_result_3;
    } else {
    }
    nl_type_32 *const nl_actual_9_0 = nl_local_118;
    nl_fn_10(nl_actual_9_0);
    nl_type_32 *const nl_actual_12_0 = nl_local_118;
    const size_t nl_actual_12_1 = nl_local_119;
    const size_t nl_actual_12_2 = nl_local_120;
    const nl_type_12 nl_call_12 = nl_fn_22(nl_actual_12_0, nl_actual_12_1, nl_actual_12_2);
    return nl_call_12;
}

static nl_type_12 nl_fn_20(nl_type_32 *const nl_local_112, const size_t nl_local_113)
{
    (void)nl_local_112;
    (void)nl_local_113;
    nl_type_32 *const nl_actual_2_0 = nl_local_112;
    const size_t nl_actual_2_1 = nl_local_113;
    const nl_type_23 nl_call_2 = nl_fn_42(nl_actual_2_0, nl_actual_2_1);
    const nl_type_23 nl_matched_1_5 = nl_call_2;
    nl_type_12 nl_match_value_1_5;
    switch (nl_matched_1_5.tag) {
    case 1: {
        nl_type_11 nl_result_2 = {.tag = 1};
        nl_type_12 nl_result_3 = {.tag = 2, .variant_2 = nl_result_2};
        nl_match_value_1_5 = nl_result_3;
        break;
    }
    case 2: {
        const nl_type_22 nl_local_117 = nl_matched_1_5.some;
        (void)nl_local_117;
        nl_type_32 *const nl_actual_2_0 = nl_local_112;
        const size_t nl_actual_2_1 = nl_local_117.f0;
        const size_t nl_actual_2_2 = nl_local_117.f1;
        const nl_type_12 nl_call_2 = nl_fn_23(nl_actual_2_0, nl_actual_2_1, nl_actual_2_2);
        nl_match_value_1_5 = nl_call_2;
        break;
    }
    default: abort();
    }
    return nl_match_value_1_5;
}

static void nl_fn_13(nl_type_32 *const nl_local_5)
{
    (void)nl_local_5;
    const nl_type_19 nl_call_2 = nl_fn_58();
    const nl_type_19 nl_local_7 = nl_call_2;
    (void)nl_local_7;
    nl_type_12 nl_loan_result_5;
    {
        const nl_type_19 *const nl_local_8 = &nl_local_7;
        (void)nl_local_8;
        nl_type_32 *const nl_actual_7_0 = nl_local_5;
        const size_t nl_actual_7_1 = ((size_t)UINTMAX_C(0));
        const nl_type_19 *const nl_actual_11_0 = nl_local_8;
        const nl_read_span_type_6 nl_span_11 = { nl_actual_11_0->elements, 17 };
        (void)nl_span_11;
        const nl_read_span_type_6 nl_actual_7_2 = nl_span_11;
        const nl_type_12 nl_call_7 = nl_fn_37(nl_actual_7_0, nl_actual_7_1, nl_actual_7_2);
        nl_loan_result_5 = nl_call_7;
    }
    const nl_type_12 nl_local_46 = nl_loan_result_5;
    (void)nl_local_46;
    const nl_type_12 nl_actual_14_0 = nl_local_46;
    const size_t nl_call_14 = nl_fn_11(nl_actual_14_0);
    const size_t nl_local_49 = nl_call_14;
    (void)nl_local_49;
    const _Bool nl_binary_20 = nl_local_49 == ((size_t)UINTMAX_C(17));
    if (!(nl_binary_20)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    {
        const nl_type_19 *const nl_local_50 = &nl_local_7;
        (void)nl_local_50;
        nl_type_32 *const nl_actual_25_0 = nl_local_5;
        const nl_type_19 *const nl_actual_28_0 = nl_local_50;
        const nl_read_span_type_6 nl_span_28 = { nl_actual_28_0->elements, 17 };
        (void)nl_span_28;
        const nl_read_span_type_6 nl_actual_25_1 = nl_span_28;
        const size_t nl_actual_25_2 = ((size_t)UINTMAX_C(4));
        nl_fn_29(nl_actual_25_0, nl_actual_25_1, nl_actual_25_2);
    }
    const nl_type_18 nl_call_31 = nl_fn_57();
    const nl_type_18 nl_local_55 = nl_call_31;
    (void)nl_local_55;
    nl_type_12 nl_loan_result_34;
    {
        const nl_type_18 *const nl_local_56 = &nl_local_55;
        (void)nl_local_56;
        nl_type_32 *const nl_actual_36_0 = nl_local_5;
        const size_t nl_actual_36_1 = ((size_t)UINTMAX_C(1));
        const nl_type_18 *const nl_actual_40_0 = nl_local_56;
        const nl_read_span_type_6 nl_span_40 = { nl_actual_40_0->elements, 5 };
        (void)nl_span_40;
        const nl_read_span_type_6 nl_actual_36_2 = nl_span_40;
        const nl_type_12 nl_call_36 = nl_fn_34(nl_actual_36_0, nl_actual_36_1, nl_actual_36_2);
        nl_loan_result_34 = nl_call_36;
    }
    const nl_type_12 nl_local_102 = nl_loan_result_34;
    (void)nl_local_102;
    const nl_type_12 nl_actual_43_0 = nl_local_102;
    const size_t nl_call_43 = nl_fn_11(nl_actual_43_0);
    const size_t nl_local_105 = nl_call_43;
    (void)nl_local_105;
    const _Bool nl_binary_49 = nl_local_105 == ((size_t)UINTMAX_C(5));
    if (!(nl_binary_49)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const nl_type_16 nl_call_52 = nl_fn_61();
    const nl_type_16 nl_local_107 = nl_call_52;
    (void)nl_local_107;
    {
        const nl_type_16 *const nl_local_108 = &nl_local_107;
        (void)nl_local_108;
        nl_type_32 *const nl_actual_57_0 = nl_local_5;
        const nl_type_16 *const nl_actual_60_0 = nl_local_108;
        const nl_read_span_type_6 nl_span_60 = { nl_actual_60_0->elements, 23 };
        (void)nl_span_60;
        const nl_read_span_type_6 nl_actual_57_1 = nl_span_60;
        const size_t nl_actual_57_2 = ((size_t)UINTMAX_C(5));
        nl_fn_29(nl_actual_57_0, nl_actual_57_1, nl_actual_57_2);
    }
    nl_type_32 *const nl_actual_64_0 = nl_local_5;
    const size_t nl_actual_64_1 = ((size_t)UINTMAX_C(2));
    const nl_type_12 nl_call_64 = nl_fn_20(nl_actual_64_0, nl_actual_64_1);
    const nl_type_12 nl_actual_63_0 = nl_call_64;
    const size_t nl_call_63 = nl_fn_11(nl_actual_63_0);
    const size_t nl_local_119 = nl_call_63;
    (void)nl_local_119;
    const _Bool nl_binary_71 = nl_local_119 == ((size_t)UINTMAX_C(5));
    if (!(nl_binary_71)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const nl_type_17 nl_call_74 = nl_fn_62();
    const nl_type_17 nl_local_121 = nl_call_74;
    (void)nl_local_121;
    {
        const nl_type_17 *const nl_local_122 = &nl_local_121;
        (void)nl_local_122;
        nl_type_32 *const nl_actual_79_0 = nl_local_5;
        const nl_type_17 *const nl_actual_82_0 = nl_local_122;
        const nl_read_span_type_6 nl_span_82 = { nl_actual_82_0->elements, 18 };
        (void)nl_span_82;
        const nl_read_span_type_6 nl_actual_79_1 = nl_span_82;
        const size_t nl_actual_79_2 = ((size_t)UINTMAX_C(4));
        nl_fn_29(nl_actual_79_0, nl_actual_79_1, nl_actual_79_2);
    }
    nl_type_32 *const nl_actual_86_0 = nl_local_5;
    const size_t nl_actual_86_1 = ((size_t)UINTMAX_C(15));
    const size_t nl_actual_86_2 = ((size_t)UINTMAX_C(4));
    const nl_type_12 nl_call_86 = nl_fn_23(nl_actual_86_0, nl_actual_86_1, nl_actual_86_2);
    const nl_type_12 nl_actual_85_0 = nl_call_86;
    const uint8_t nl_call_85 = nl_fn_50(nl_actual_85_0);
    const uint8_t nl_local_170 = nl_call_85;
    (void)nl_local_170;
    const uint8_t nl_int_94_0 = nl_local_170;
    const uint8_t nl_int_94_1 = 1;
    const _Bool nl_binary_94 = (_Bool)((uintmax_t)nl_int_94_0 == (uintmax_t)nl_int_94_1);
    if (!(nl_binary_94)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    return;
}

static nl_type_12 nl_fn_51(nl_type_32 *const nl_local_181, const nl_read_span_type_6 nl_local_182, const nl_read_span_type_6 nl_local_183)
{
    (void)nl_local_181;
    (void)nl_local_182;
    (void)nl_local_183;
    nl_type_32 *const nl_actual_2_0 = nl_local_181;
    const nl_read_span_type_6 nl_actual_2_1 = nl_local_182;
    const size_t nl_call_2 = nl_fn_19(nl_actual_2_0, nl_actual_2_1);
    const size_t nl_local_187 = nl_call_2;
    (void)nl_local_187;
    const _Bool nl_binary_9 = nl_local_187 > ((size_t)UINTMAX_C(32));
    _Bool nl_if_value_1_10;
    if (nl_binary_9) {
        nl_if_value_1_10 = 1;
    } else {
        nl_type_32 *const nl_actual_2_0 = nl_local_181;
        const size_t nl_int_6_0 = nl_local_187;
        const size_t nl_int_6_1 = ((size_t)UINTMAX_C(2));
        const size_t nl_binary_6 = (size_t)((uintmax_t)nl_int_6_0 * (uintmax_t)nl_int_6_1);
        const size_t nl_actual_2_1 = nl_binary_6;
        const _Bool nl_call_2 = nl_fn_44(nl_actual_2_0, nl_actual_2_1);
        const _Bool nl_binary_7 = !nl_call_2;
        nl_if_value_1_10 = nl_binary_7;
    }
    if (nl_if_value_1_10) {
        nl_type_11 nl_result_2 = {.tag = 2};
        nl_type_12 nl_result_3 = {.tag = 2, .variant_2 = nl_result_2};
        return nl_result_3;
    } else {
    }
    nl_type_32 *const nl_actual_14_0 = nl_local_181;
    nl_fn_10(nl_actual_14_0);
    size_t nl_loop_carry_19 = ((size_t)UINTMAX_C(0));
    size_t nl_loop_carry_19_1 = ((size_t)UINTMAX_C(0));
    for (;;) {
        const size_t nl_local_189 = nl_loop_carry_19;
        (void)nl_local_189;
        const size_t nl_local_190 = nl_loop_carry_19_1;
        (void)nl_local_190;
        nl_type_32 *const nl_actual_2_0 = nl_local_181;
        const nl_read_span_type_6 nl_actual_2_1 = nl_local_182;
        const size_t nl_actual_2_2 = nl_local_189;
        const nl_type_24 nl_call_2 = nl_fn_30(nl_actual_2_0, nl_actual_2_1, nl_actual_2_2);
        const nl_type_24 nl_matched_2_6 = nl_call_2;
        size_t nl_match_value_2_6;
        if (nl_matched_2_6.tag == 1) {
            nl_type_12 nl_result_3 = {.tag = 1, .variant_1 = nl_local_190};
            return nl_result_3;
        }
        else if (nl_matched_2_6.tag == 2) {
            const size_t nl_local_195 = nl_matched_2_6.some;
            (void)nl_local_195;
            nl_match_value_2_6 = nl_local_195;
        }
        else { abort(); }
        const size_t nl_local_196 = nl_match_value_2_6;
        (void)nl_local_196;
        nl_type_32 *const nl_actual_11_0 = nl_local_181;
        const size_t nl_actual_11_1 = nl_local_196;
        const nl_read_span_type_6 nl_actual_15_0 = nl_local_182;
        const size_t nl_span_length_15 = nl_actual_15_0.length;
        const size_t nl_actual_11_2 = nl_span_length_15;
        const nl_type_12 nl_call_11 = nl_fn_22(nl_actual_11_0, nl_actual_11_1, nl_actual_11_2);
        const nl_type_12 nl_matched_2_16 = nl_call_11;
        if (nl_matched_2_16.tag == 2) {
            const nl_type_11 nl_local_232 = nl_matched_2_16.variant_2;
            (void)nl_local_232;
            nl_type_12 nl_result_3 = {.tag = 2, .variant_2 = nl_local_232};
            return nl_result_3;
        }
        else if (nl_matched_2_16.tag == 1) {
        }
        else { abort(); }
        nl_type_32 *const nl_actual_20_0 = nl_local_181;
        const size_t nl_actual_20_1 = nl_local_196;
        const nl_read_span_type_6 nl_actual_20_2 = nl_local_183;
        const nl_type_12 nl_call_20 = nl_fn_36(nl_actual_20_0, nl_actual_20_1, nl_actual_20_2);
        const nl_type_12 nl_matched_2_24 = nl_call_20;
        if (nl_matched_2_24.tag == 2) {
            const nl_type_11 nl_local_262 = nl_matched_2_24.variant_2;
            (void)nl_local_262;
            nl_type_12 nl_result_3 = {.tag = 2, .variant_2 = nl_local_262};
            return nl_result_3;
        }
        else if (nl_matched_2_24.tag == 1) {
        }
        else { abort(); }
        const size_t nl_int_30_0 = nl_local_196;
        const size_t nl_call_29 = nl_fn_40();
        const size_t nl_int_30_1 = nl_call_29;
        const _Bool nl_binary_30 = (_Bool)((uintmax_t)nl_int_30_0 <= (uintmax_t)nl_int_30_1);
        _Bool nl_if_value_2_31;
        if (nl_binary_30) {
            const nl_read_span_type_6 nl_actual_3_0 = nl_local_183;
            const size_t nl_span_length_3 = nl_actual_3_0.length;
            const size_t nl_int_5_0 = nl_span_length_3;
            const size_t nl_call_4 = nl_fn_40();
            const size_t nl_int_5_1 = nl_call_4;
            const _Bool nl_binary_5 = (_Bool)((uintmax_t)nl_int_5_0 <= (uintmax_t)nl_int_5_1);
            _Bool nl_if_value_3_6;
            if (nl_binary_5) {
                const size_t nl_int_4_0 = nl_local_190;
                const size_t nl_call_3 = nl_fn_40();
                const size_t nl_int_4_1 = nl_call_3;
                const _Bool nl_binary_4 = (_Bool)((uintmax_t)nl_int_4_0 <= (uintmax_t)nl_int_4_1);
                nl_if_value_3_6 = nl_binary_4;
            } else {
                nl_if_value_3_6 = 0;
            }
            nl_if_value_2_31 = nl_if_value_3_6;
        } else {
            nl_if_value_2_31 = 0;
        }
        if (nl_if_value_2_31) {
            const size_t nl_int_5_0 = nl_local_196;
            const nl_read_span_type_6 nl_actual_4_0 = nl_local_183;
            const size_t nl_span_length_4 = nl_actual_4_0.length;
            const size_t nl_int_5_1 = nl_span_length_4;
            const size_t nl_binary_5 = (size_t)((uintmax_t)nl_int_5_0 + (uintmax_t)nl_int_5_1);
            const size_t nl_loop_next_9_0 = nl_binary_5;
            const size_t nl_int_8_0 = nl_local_190;
            const size_t nl_int_8_1 = ((size_t)UINTMAX_C(1));
            const size_t nl_binary_8 = (size_t)((uintmax_t)nl_int_8_0 + (uintmax_t)nl_int_8_1);
            const size_t nl_loop_next_9_1 = nl_binary_8;
            nl_loop_carry_19 = nl_loop_next_9_0;
            nl_loop_carry_19_1 = nl_loop_next_9_1;
            continue;
        } else {
            nl_type_12 nl_result_3 = {.tag = 1, .variant_1 = nl_local_190};
            return nl_result_3;
        }
    }
}

static _Bool nl_fn_55(nl_type_32 *const nl_local_209, const nl_type_25 nl_local_210)
{
    (void)nl_local_209;
    (void)nl_local_210;
    nl_type_28 nl_result_3 = {.tag = 1};
    if (nl_try_heap_array(&nl_result_3.some, nl_local_210.f2, sizeof(uint8_t)))
        nl_result_3.tag = 2;
    const nl_type_28 nl_matched_1_4 = nl_result_3;
    _Bool nl_match_value_1_4;
    switch (nl_matched_1_4.tag) {
    case 1: {
        nl_match_value_1_4 = ((_Bool)0);
        break;
    }
    case 2: {
        nl_heap_array nl_local_211 = nl_matched_1_4.some;
        (void)nl_local_211;
        _Bool nl_loan_result_2;
        {
            nl_heap_array *const nl_local_212 = &nl_local_211;
            (void)nl_local_212;
            nl_heap_array *const nl_actual_5_0 = nl_local_212;
            const nl_write_span_type_6 nl_span_5 = { (uint8_t *)nl_actual_5_0->data, nl_actual_5_0->length };
            (void)nl_span_5;
            const nl_write_span_type_6 nl_local_213 = nl_span_5;
            (void)nl_local_213;
            nl_heap_array *const nl_field_ref_9 = &(nl_local_209->f6);
            nl_heap_array *const nl_actual_10_0 = nl_field_ref_9;
            const nl_write_span_type_6 nl_span_10 = { (uint8_t *)nl_actual_10_0->data, nl_actual_10_0->length };
            (void)nl_span_10;
            const nl_write_span_type_6 nl_local_214 = nl_span_10;
            (void)nl_local_214;
            const size_t nl_int_16_0 = nl_local_210.f3;
            const nl_write_span_type_6 nl_actual_15_0 = nl_local_214;
            const size_t nl_span_length_15 = nl_actual_15_0.length;
            const size_t nl_int_16_1 = nl_span_length_15;
            const _Bool nl_binary_16 = (_Bool)((uintmax_t)nl_int_16_0 <= (uintmax_t)nl_int_16_1);
            _Bool nl_if_value_3_17;
            if (nl_binary_16) {
                const nl_write_span_type_6 nl_actual_3_0 = nl_local_213;
                const size_t nl_span_length_3 = nl_actual_3_0.length;
                const size_t nl_int_8_0 = nl_span_length_3;
                const nl_write_span_type_6 nl_actual_5_0 = nl_local_214;
                const size_t nl_span_length_5 = nl_actual_5_0.length;
                const size_t nl_int_7_0 = nl_span_length_5;
                const size_t nl_int_7_1 = nl_local_210.f3;
                const size_t nl_binary_7 = (size_t)((uintmax_t)nl_int_7_0 - (uintmax_t)nl_int_7_1);
                const size_t nl_int_8_1 = nl_binary_7;
                const _Bool nl_binary_8 = (_Bool)((uintmax_t)nl_int_8_0 <= (uintmax_t)nl_int_8_1);
                nl_if_value_3_17 = nl_binary_8;
            } else {
                nl_if_value_3_17 = 0;
            }
            _Bool nl_if_value_3_18;
            if (nl_if_value_3_17) {
                const nl_write_span_type_6 nl_actual_8_0 = nl_local_213;
                const nl_write_span_type_6 nl_actual_7_0 = nl_local_214;
                const size_t nl_actual_7_1 = nl_local_210.f3;
                const nl_write_span_type_6 nl_actual_6_0 = nl_local_213;
                const size_t nl_span_length_6 = nl_actual_6_0.length;
                const size_t nl_actual_7_2 = nl_span_length_6;
                const nl_write_span_type_6 nl_span_7 = { nl_actual_7_2 ? nl_actual_7_0.data + nl_actual_7_1 : NULL, nl_actual_7_2 };
                (void)nl_span_7;
                const nl_write_span_type_6 nl_actual_8_1 = nl_span_7;
                if (nl_actual_8_0.length)
                    memmove(nl_actual_8_0.data, nl_actual_8_1.data, nl_actual_8_0.length * sizeof(*nl_actual_8_0.data));
                nl_if_value_3_18 = ((_Bool)1);
            } else {
                nl_if_value_3_18 = ((_Bool)0);
            }
            nl_loan_result_2 = nl_if_value_3_18;
        }
        const _Bool nl_local_215 = nl_loan_result_2;
        (void)nl_local_215;
        _Bool nl_if_value_2_22;
        if (nl_local_215) {
            _Bool nl_loan_result_2;
            {
                const nl_heap_array *const nl_local_216 = &nl_local_211;
                (void)nl_local_216;
                nl_type_32 *const nl_actual_4_0 = nl_local_209;
                const size_t nl_actual_4_1 = nl_local_210.f1;
                const nl_heap_array *const nl_actual_8_0 = nl_local_216;
                const nl_read_span_type_6 nl_span_8 = { (uint8_t *)nl_actual_8_0->data, nl_actual_8_0->length };
                (void)nl_span_8;
                const nl_read_span_type_6 nl_actual_4_2 = nl_span_8;
                const _Bool nl_call_4 = nl_fn_35(nl_actual_4_0, nl_actual_4_1, nl_actual_4_2);
                nl_loan_result_2 = nl_call_4;
            }
            nl_if_value_2_22 = nl_loan_result_2;
        } else {
            nl_if_value_2_22 = ((_Bool)0);
        }
        const _Bool nl_local_216 = nl_if_value_2_22;
        (void)nl_local_216;
        nl_release_heap(nl_local_211);
        if (nl_local_216) {
            size_t *const nl_field_ref_4 = &(nl_local_209->f7);
            const size_t nl_incoming_2 = nl_local_210.f3;
            *nl_field_ref_4 = nl_incoming_2;
        } else {
        }
        nl_match_value_1_4 = nl_local_216;
        break;
    }
    default: abort();
    }
    return nl_match_value_1_4;
}

static _Bool nl_fn_64(nl_type_32 *const nl_local_199)
{
    (void)nl_local_199;
    nl_type_32 *const nl_actual_2_0 = nl_local_199;
    const nl_type_26 nl_call_2 = nl_fn_41(nl_actual_2_0);
    const nl_type_26 nl_matched_1_4 = nl_call_2;
    uint32_t nl_match_value_1_4;
    switch (nl_matched_1_4.tag) {
    case 1: {
        return ((_Bool)0);
    }
    case 2: {
        const nl_type_25 nl_local_202 = nl_matched_1_4.some;
        (void)nl_local_202;
        nl_match_value_1_4 = nl_local_202.f4;
        break;
    }
    default: abort();
    }
    const uint32_t nl_local_203 = nl_match_value_1_4;
    (void)nl_local_203;
    for (;;) {
        nl_type_32 *const nl_actual_2_0 = nl_local_199;
        const nl_type_26 nl_call_2 = nl_fn_41(nl_actual_2_0);
        const nl_type_26 nl_matched_2_4 = nl_call_2;
        nl_type_25 nl_match_value_2_4;
        if (nl_matched_2_4.tag == 1) {
            return ((_Bool)1);
        }
        else if (nl_matched_2_4.tag == 2) {
            const nl_type_25 nl_local_206 = nl_matched_2_4.some;
            (void)nl_local_206;
            nl_match_value_2_4 = nl_local_206;
        }
        else { abort(); }
        const nl_type_25 nl_local_207 = nl_match_value_2_4;
        (void)nl_local_207;
        const uint32_t nl_int_11_0 = nl_local_207.f4;
        const uint32_t nl_int_11_1 = nl_local_203;
        const _Bool nl_binary_11 = (_Bool)((uintmax_t)nl_int_11_0 != (uintmax_t)nl_int_11_1);
        if (nl_binary_11) {
            return ((_Bool)1);
        } else {
        }
        const uint8_t nl_int_17_0 = nl_local_207.f0;
        const uint8_t nl_call_16 = nl_fn_38();
        const uint8_t nl_int_17_1 = nl_call_16;
        const _Bool nl_binary_17 = (_Bool)((uintmax_t)nl_int_17_0 == (uintmax_t)nl_int_17_1);
        _Bool nl_if_value_2_18;
        if (nl_binary_17) {
            nl_type_32 *const nl_actual_2_0 = nl_local_199;
            const size_t nl_actual_2_1 = nl_local_207.f1;
            const size_t nl_actual_2_2 = nl_local_207.f2;
            const _Bool nl_call_2 = nl_fn_21(nl_actual_2_0, nl_actual_2_1, nl_actual_2_2);
            nl_if_value_2_18 = nl_call_2;
        } else {
            nl_type_32 *const nl_actual_2_0 = nl_local_199;
            const nl_type_25 nl_actual_2_1 = nl_local_207;
            const _Bool nl_call_2 = nl_fn_55(nl_actual_2_0, nl_actual_2_1);
            nl_if_value_2_18 = nl_call_2;
        }
        const _Bool nl_local_209 = nl_if_value_2_18;
        (void)nl_local_209;
        const _Bool nl_binary_22 = !nl_local_209;
        if (nl_binary_22) {
            return ((_Bool)0);
        } else {
        }
        size_t *const nl_field_ref_27 = &(nl_local_199->f5);
        const size_t nl_read_28 = *nl_field_ref_27;
        const size_t nl_local_210 = nl_read_28;
        (void)nl_local_210;
        const size_t nl_right_33 = ((size_t)UINTMAX_C(0));
        const _Bool nl_binary_33 = nl_local_210 > nl_right_33;
        if (nl_binary_33) {
            size_t *const nl_field_ref_4 = &(nl_local_199->f5);
            const size_t nl_int_7_0 = nl_local_210;
            const size_t nl_int_7_1 = ((size_t)UINTMAX_C(1));
            const size_t nl_binary_7 = (size_t)((uintmax_t)nl_int_7_0 - (uintmax_t)nl_int_7_1);
            const size_t nl_incoming_2 = nl_binary_7;
            *nl_field_ref_4 = nl_incoming_2;
            continue;
        } else {
            return ((_Bool)1);
        }
    }
}

static void nl_fn_15(nl_type_32 *const nl_local_174)
{
    (void)nl_local_174;
    const nl_type_13 nl_call_2 = nl_fn_66();
    const nl_type_13 nl_local_176 = nl_call_2;
    (void)nl_local_176;
    const nl_type_15 nl_call_5 = nl_fn_67();
    const nl_type_15 nl_local_178 = nl_call_5;
    (void)nl_local_178;
    nl_type_12 nl_loan_result_8;
    {
        const nl_type_13 *const nl_local_179 = &nl_local_176;
        (void)nl_local_179;
        nl_type_12 nl_loan_result_10;
        {
            const nl_type_15 *const nl_local_180 = &nl_local_178;
            (void)nl_local_180;
            nl_type_32 *const nl_actual_12_0 = nl_local_174;
            const nl_type_13 *const nl_actual_15_0 = nl_local_179;
            const nl_read_span_type_6 nl_span_15 = { nl_actual_15_0->elements, 1 };
            (void)nl_span_15;
            const nl_read_span_type_6 nl_actual_12_1 = nl_span_15;
            const nl_type_15 *const nl_actual_17_0 = nl_local_180;
            const nl_read_span_type_6 nl_span_17 = { nl_actual_17_0->elements, 2 };
            (void)nl_span_17;
            const nl_read_span_type_6 nl_actual_12_2 = nl_span_17;
            const nl_type_12 nl_call_12 = nl_fn_51(nl_actual_12_0, nl_actual_12_1, nl_actual_12_2);
            nl_loan_result_10 = nl_call_12;
        }
        nl_loan_result_8 = nl_loan_result_10;
    }
    const nl_type_12 nl_local_189 = nl_loan_result_8;
    (void)nl_local_189;
    const nl_type_12 nl_actual_20_0 = nl_local_189;
    const size_t nl_call_20 = nl_fn_11(nl_actual_20_0);
    const size_t nl_local_192 = nl_call_20;
    (void)nl_local_192;
    const _Bool nl_binary_26 = nl_local_192 == ((size_t)UINTMAX_C(5));
    if (!(nl_binary_26)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const nl_type_16 nl_call_29 = nl_fn_60();
    const nl_type_16 nl_local_194 = nl_call_29;
    (void)nl_local_194;
    {
        const nl_type_16 *const nl_local_195 = &nl_local_194;
        (void)nl_local_195;
        nl_type_32 *const nl_actual_34_0 = nl_local_174;
        const nl_type_16 *const nl_actual_37_0 = nl_local_195;
        const nl_read_span_type_6 nl_span_37 = { nl_actual_37_0->elements, 23 };
        (void)nl_span_37;
        const nl_read_span_type_6 nl_actual_34_1 = nl_span_37;
        const size_t nl_actual_34_2 = ((size_t)UINTMAX_C(4));
        nl_fn_29(nl_actual_34_0, nl_actual_34_1, nl_actual_34_2);
    }
    nl_type_32 *const nl_actual_40_0 = nl_local_174;
    const _Bool nl_call_40 = nl_fn_64(nl_actual_40_0);
    const _Bool nl_local_204 = nl_call_40;
    (void)nl_local_204;
    if (!(nl_local_204)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const nl_type_17 nl_call_47 = nl_fn_62();
    const nl_type_17 nl_local_206 = nl_call_47;
    (void)nl_local_206;
    {
        const nl_type_17 *const nl_local_207 = &nl_local_206;
        (void)nl_local_207;
        nl_type_32 *const nl_actual_52_0 = nl_local_174;
        const nl_type_17 *const nl_actual_55_0 = nl_local_207;
        const nl_read_span_type_6 nl_span_55 = { nl_actual_55_0->elements, 18 };
        (void)nl_span_55;
        const nl_read_span_type_6 nl_actual_52_1 = nl_span_55;
        const size_t nl_actual_52_2 = ((size_t)UINTMAX_C(4));
        nl_fn_29(nl_actual_52_0, nl_actual_52_1, nl_actual_52_2);
    }
    nl_type_32 *const nl_actual_58_0 = nl_local_174;
    const _Bool nl_call_58 = nl_fn_64(nl_actual_58_0);
    const _Bool nl_local_216 = nl_call_58;
    (void)nl_local_216;
    if (!(nl_local_216)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const nl_type_16 nl_call_65 = nl_fn_61();
    const nl_type_16 nl_local_218 = nl_call_65;
    (void)nl_local_218;
    {
        const nl_type_16 *const nl_local_219 = &nl_local_218;
        (void)nl_local_219;
        nl_type_32 *const nl_actual_70_0 = nl_local_174;
        const nl_type_16 *const nl_actual_73_0 = nl_local_219;
        const nl_read_span_type_6 nl_span_73 = { nl_actual_73_0->elements, 23 };
        (void)nl_span_73;
        const nl_read_span_type_6 nl_actual_70_1 = nl_span_73;
        const size_t nl_actual_70_2 = ((size_t)UINTMAX_C(5));
        nl_fn_29(nl_actual_70_0, nl_actual_70_1, nl_actual_70_2);
    }
    nl_type_32 *const nl_actual_76_0 = nl_local_174;
    const _Bool nl_call_76 = nl_fn_64(nl_actual_76_0);
    const _Bool nl_local_228 = nl_call_76;
    (void)nl_local_228;
    if (!(nl_local_228)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const nl_type_19 nl_call_83 = nl_fn_58();
    const nl_type_19 nl_local_230 = nl_call_83;
    (void)nl_local_230;
    {
        const nl_type_19 *const nl_local_231 = &nl_local_230;
        (void)nl_local_231;
        nl_type_32 *const nl_actual_88_0 = nl_local_174;
        const nl_type_19 *const nl_actual_91_0 = nl_local_231;
        const nl_read_span_type_6 nl_span_91 = { nl_actual_91_0->elements, 17 };
        (void)nl_span_91;
        const nl_read_span_type_6 nl_actual_88_1 = nl_span_91;
        const size_t nl_actual_88_2 = ((size_t)UINTMAX_C(4));
        nl_fn_29(nl_actual_88_0, nl_actual_88_1, nl_actual_88_2);
    }
    nl_type_32 *const nl_actual_94_0 = nl_local_174;
    const _Bool nl_call_94 = nl_fn_64(nl_actual_94_0);
    const _Bool nl_local_240 = nl_call_94;
    (void)nl_local_240;
    if (!(nl_local_240)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    size_t *const nl_field_ref_102 = &(nl_local_174->f1);
    const size_t nl_read_103 = *nl_field_ref_102;
    const size_t nl_local_241 = nl_read_103;
    (void)nl_local_241;
    const _Bool nl_binary_108 = nl_local_241 == ((size_t)UINTMAX_C(0));
    if (!(nl_binary_108)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    nl_type_32 *const nl_actual_111_0 = nl_local_174;
    const _Bool nl_call_111 = nl_fn_64(nl_actual_111_0);
    const _Bool nl_local_247 = nl_call_111;
    (void)nl_local_247;
    const _Bool nl_binary_116 = !nl_local_247;
    if (!(nl_binary_116)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    return;
}

static size_t nl_fn_63(nl_type_32 *const nl_local_250, const size_t nl_local_251)
{
    (void)nl_local_250;
    (void)nl_local_251;
    const uint8_t nl_element_3 = 120;
    const nl_type_13 nl_array_2 = { .elements = { nl_element_3, } };
    const nl_type_13 nl_local_252 = nl_array_2;
    (void)nl_local_252;
    size_t nl_loop_carry_7 = ((size_t)UINTMAX_C(0));
    for (;;) {
        const size_t nl_local_253 = nl_loop_carry_7;
        (void)nl_local_253;
        const _Bool nl_binary_4 = nl_local_253 < nl_local_251;
        if (nl_binary_4) {
            nl_type_12 nl_loan_result_2;
            {
                const nl_type_13 *const nl_local_254 = &nl_local_252;
                (void)nl_local_254;
                nl_type_32 *const nl_actual_4_0 = nl_local_250;
                const size_t nl_actual_4_1 = ((size_t)UINTMAX_C(0));
                const nl_type_13 *const nl_actual_8_0 = nl_local_254;
                const nl_read_span_type_6 nl_span_8 = { nl_actual_8_0->elements, 1 };
                (void)nl_span_8;
                const nl_read_span_type_6 nl_actual_4_2 = nl_span_8;
                const nl_type_12 nl_call_4 = nl_fn_37(nl_actual_4_0, nl_actual_4_1, nl_actual_4_2);
                nl_loan_result_2 = nl_call_4;
            }
            const nl_type_12 nl_local_292 = nl_loan_result_2;
            (void)nl_local_292;
            const nl_type_12 nl_matched_3_12 = nl_local_292;
            if (nl_matched_3_12.tag == 2) {
                return nl_local_253;
            }
            else if (nl_matched_3_12.tag == 1) {
                const size_t nl_int_4_0 = nl_local_253;
                const size_t nl_int_4_1 = ((size_t)UINTMAX_C(1));
                const size_t nl_binary_4 = (size_t)((uintmax_t)nl_int_4_0 + (uintmax_t)nl_int_4_1);
                const size_t nl_loop_next_5_0 = nl_binary_4;
                nl_loop_carry_7 = nl_loop_next_5_0;
                continue;
            }
            else { abort(); }
        } else {
            return nl_local_253;
        }
    }
}

static size_t nl_fn_65(nl_type_32 *const nl_local_301, const size_t nl_local_302)
{
    (void)nl_local_301;
    (void)nl_local_302;
    size_t nl_loop_carry_3 = ((size_t)UINTMAX_C(0));
    for (;;) {
        const size_t nl_local_303 = nl_loop_carry_3;
        (void)nl_local_303;
        const _Bool nl_binary_4 = nl_local_303 < nl_local_302;
        if (nl_binary_4) {
            nl_type_32 *const nl_actual_2_0 = nl_local_301;
            const _Bool nl_call_2 = nl_fn_64(nl_actual_2_0);
            if (nl_call_2) {
                const size_t nl_int_4_0 = nl_local_303;
                const size_t nl_int_4_1 = ((size_t)UINTMAX_C(1));
                const size_t nl_binary_4 = (size_t)((uintmax_t)nl_int_4_0 + (uintmax_t)nl_int_4_1);
                const size_t nl_loop_next_5_0 = nl_binary_4;
                nl_loop_carry_3 = nl_loop_next_5_0;
                continue;
            } else {
                return nl_local_303;
            }
        } else {
            return nl_local_303;
        }
    }
}

static void nl_fn_14(nl_type_32 *const nl_local_249)
{
    (void)nl_local_249;
    nl_type_32 *const nl_actual_2_0 = nl_local_249;
    const size_t nl_actual_2_1 = ((size_t)UINTMAX_C(70));
    const size_t nl_call_2 = nl_fn_63(nl_actual_2_0, nl_actual_2_1);
    const size_t nl_local_253 = nl_call_2;
    (void)nl_local_253;
    const _Bool nl_binary_9 = nl_local_253 == ((size_t)UINTMAX_C(70));
    if (!(nl_binary_9)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    size_t *const nl_field_ref_13 = &(nl_local_249->f5);
    const size_t nl_read_14 = *nl_field_ref_13;
    const size_t nl_local_254 = nl_read_14;
    (void)nl_local_254;
    const _Bool nl_binary_19 = nl_local_254 == ((size_t)UINTMAX_C(64));
    if (!(nl_binary_19)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    nl_type_32 *const nl_actual_23_0 = nl_local_249;
    const size_t nl_actual_23_1 = ((size_t)UINTMAX_C(0));
    const size_t nl_actual_23_2 = ((size_t)UINTMAX_C(3));
    const nl_type_12 nl_call_23 = nl_fn_23(nl_actual_23_0, nl_actual_23_1, nl_actual_23_2);
    const nl_type_12 nl_actual_22_0 = nl_call_23;
    const size_t nl_call_22 = nl_fn_11(nl_actual_22_0);
    const size_t nl_local_299 = nl_call_22;
    (void)nl_local_299;
    const _Bool nl_binary_31 = nl_local_299 == ((size_t)UINTMAX_C(3));
    if (!(nl_binary_31)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    size_t *const nl_field_ref_35 = &(nl_local_249->f1);
    const size_t nl_read_36 = *nl_field_ref_35;
    const size_t nl_local_300 = nl_read_36;
    (void)nl_local_300;
    const _Bool nl_binary_41 = nl_local_300 == ((size_t)UINTMAX_C(67));
    if (!(nl_binary_41)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    nl_type_32 *const nl_actual_44_0 = nl_local_249;
    const size_t nl_actual_44_1 = ((size_t)UINTMAX_C(100));
    const size_t nl_call_44 = nl_fn_65(nl_actual_44_0, nl_actual_44_1);
    const size_t nl_local_303 = nl_call_44;
    (void)nl_local_303;
    const _Bool nl_binary_51 = nl_local_303 == ((size_t)UINTMAX_C(64));
    if (!(nl_binary_51)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    size_t *const nl_field_ref_55 = &(nl_local_249->f1);
    const size_t nl_read_56 = *nl_field_ref_55;
    const size_t nl_local_304 = nl_read_56;
    (void)nl_local_304;
    const _Bool nl_binary_61 = nl_local_304 == ((size_t)UINTMAX_C(7));
    if (!(nl_binary_61)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    return;
}

static void nl_fn_12(nl_type_32 *const nl_local_306)
{
    (void)nl_local_306;
    nl_type_32 *const nl_actual_3_0 = nl_local_306;
    const size_t nl_actual_3_1 = ((size_t)UINTMAX_C(0));
    const size_t nl_actual_3_2 = ((size_t)UINTMAX_C(2));
    const nl_type_12 nl_call_3 = nl_fn_23(nl_actual_3_0, nl_actual_3_1, nl_actual_3_2);
    const nl_type_12 nl_actual_2_0 = nl_call_3;
    const size_t nl_call_2 = nl_fn_11(nl_actual_2_0);
    const size_t nl_local_351 = nl_call_2;
    (void)nl_local_351;
    const _Bool nl_binary_11 = nl_local_351 == ((size_t)UINTMAX_C(2));
    if (!(nl_binary_11)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    nl_type_32 *const nl_actual_15_0 = nl_local_306;
    const size_t nl_actual_15_1 = ((size_t)UINTMAX_C(0));
    const size_t nl_actual_15_2 = ((size_t)UINTMAX_C(1));
    const nl_type_12 nl_call_15 = nl_fn_23(nl_actual_15_0, nl_actual_15_1, nl_actual_15_2);
    const nl_type_12 nl_actual_14_0 = nl_call_15;
    const size_t nl_call_14 = nl_fn_11(nl_actual_14_0);
    const size_t nl_local_396 = nl_call_14;
    (void)nl_local_396;
    const _Bool nl_binary_23 = nl_local_396 == ((size_t)UINTMAX_C(1));
    if (!(nl_binary_23)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    nl_type_32 *const nl_actual_26_0 = nl_local_306;
    const size_t nl_actual_26_1 = ((size_t)UINTMAX_C(63));
    const size_t nl_call_26 = nl_fn_63(nl_actual_26_0, nl_actual_26_1);
    const size_t nl_local_400 = nl_call_26;
    (void)nl_local_400;
    const _Bool nl_binary_33 = nl_local_400 == ((size_t)UINTMAX_C(63));
    if (!(nl_binary_33)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    size_t *const nl_field_ref_37 = &(nl_local_306->f7);
    const size_t nl_read_38 = *nl_field_ref_37;
    const size_t nl_local_401 = nl_read_38;
    (void)nl_local_401;
    const _Bool nl_binary_43 = nl_local_401 == ((size_t)UINTMAX_C(1));
    if (!(nl_binary_43)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    nl_type_32 *const nl_actual_46_0 = nl_local_306;
    const size_t nl_actual_46_1 = ((size_t)UINTMAX_C(100));
    const size_t nl_call_46 = nl_fn_65(nl_actual_46_0, nl_actual_46_1);
    const size_t nl_local_404 = nl_call_46;
    (void)nl_local_404;
    const _Bool nl_binary_53 = nl_local_404 == ((size_t)UINTMAX_C(64));
    if (!(nl_binary_53)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    size_t *const nl_field_ref_57 = &(nl_local_306->f1);
    const size_t nl_read_58 = *nl_field_ref_57;
    const size_t nl_local_405 = nl_read_58;
    (void)nl_local_405;
    const _Bool nl_binary_63 = nl_local_405 == ((size_t)UINTMAX_C(5));
    if (!(nl_binary_63)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    size_t *const nl_field_ref_67 = &(nl_local_306->f7);
    const size_t nl_read_68 = *nl_field_ref_67;
    const size_t nl_local_406 = nl_read_68;
    (void)nl_local_406;
    const _Bool nl_binary_73 = nl_local_406 == ((size_t)UINTMAX_C(0));
    if (!(nl_binary_73)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    return;
}

static void nl_fn_43(void)
{
    const size_t nl_actual_2_0 = ((size_t)UINTMAX_C(8));
    const size_t nl_actual_2_1 = ((size_t)UINTMAX_C(4));
    const nl_type_33 nl_call_2 = nl_fn_46(nl_actual_2_0, nl_actual_2_1);
    const nl_type_33 nl_matched_1_5 = nl_call_2;
    switch (nl_matched_1_5.tag) {
    case 1: {
        break;
    }
    case 2: {
        nl_type_32 nl_local_3 = nl_matched_1_5.some;
        (void)nl_local_3;
        {
            nl_type_32 *const nl_local_4 = &nl_local_3;
            (void)nl_local_4;
            nl_type_32 *const nl_actual_4_0 = nl_local_4;
            nl_fn_13(nl_actual_4_0);
        }
        {
            const nl_type_32 *const nl_local_171 = &nl_local_3;
            (void)nl_local_171;
            const nl_type_32 *const nl_actual_9_0 = nl_local_171;
            nl_fn_16(nl_actual_9_0);
        }
        {
            nl_type_32 *const nl_local_173 = &nl_local_3;
            (void)nl_local_173;
            nl_type_32 *const nl_actual_14_0 = nl_local_173;
            nl_fn_15(nl_actual_14_0);
        }
        {
            nl_type_32 *const nl_local_248 = &nl_local_3;
            (void)nl_local_248;
            nl_type_32 *const nl_actual_19_0 = nl_local_248;
            nl_fn_14(nl_actual_19_0);
        }
        {
            nl_type_32 *const nl_local_305 = &nl_local_3;
            (void)nl_local_305;
            nl_type_32 *const nl_actual_24_0 = nl_local_305;
            nl_fn_12(nl_actual_24_0);
        }
        const nl_type_32 nl_actual_27_0 = nl_local_3;
        nl_fn_17(nl_actual_27_0);
        break;
    }
    default: abort();
    }
    return;
}

static void nl_fn_10(nl_type_32 *const nl_local_2)
{
    (void)nl_local_2;
    uint32_t *const nl_field_ref_3 = &(nl_local_2->f8);
    const uint32_t nl_read_4 = *nl_field_ref_3;
    const uint32_t nl_local_3 = nl_read_4;
    (void)nl_local_3;
    const uint32_t nl_int_9_0 = nl_local_3;
    const uint32_t nl_int_9_1 = ((uint32_t)UINTMAX_C(4294967295));
    const _Bool nl_binary_9 = (_Bool)((uintmax_t)nl_int_9_0 < (uintmax_t)nl_int_9_1);
    if (nl_binary_9) {
        uint32_t *const nl_field_ref_4 = &(nl_local_2->f8);
        const uint32_t nl_int_7_0 = nl_local_3;
        const uint32_t nl_int_7_1 = ((uint32_t)UINTMAX_C(1));
        const uint32_t nl_binary_7 = (uint32_t)((uintmax_t)nl_int_7_0 + (uintmax_t)nl_int_7_1);
        const uint32_t nl_incoming_2 = nl_binary_7;
        *nl_field_ref_4 = nl_incoming_2;
    } else {
        uint32_t *const nl_field_ref_4 = &(nl_local_2->f8);
        const uint32_t nl_incoming_2 = ((uint32_t)UINTMAX_C(0));
        *nl_field_ref_4 = nl_incoming_2;
    }
    return;
}

static size_t nl_fn_11(const nl_type_12 nl_local_2)
{
    (void)nl_local_2;
    const nl_type_12 nl_matched_1_3 = nl_local_2;
    size_t nl_match_value_1_3;
    switch (nl_matched_1_3.tag) {
    case 1: {
        const size_t nl_local_3 = nl_matched_1_3.variant_1;
        (void)nl_local_3;
        nl_match_value_1_3 = nl_local_3;
        break;
    }
    case 2: {
        nl_match_value_1_3 = ((size_t)UINTMAX_C(999999));
        break;
    }
    default: abort();
    }
    return nl_match_value_1_3;
}

static void nl_fn_16(const nl_type_32 *const nl_local_2)
{
    (void)nl_local_2;
    const nl_type_14 nl_call_2 = nl_fn_68();
    const nl_type_14 nl_local_4 = nl_call_2;
    (void)nl_local_4;
    nl_type_24 nl_loan_result_5;
    {
        const nl_type_14 *const nl_local_5 = &nl_local_4;
        (void)nl_local_5;
        const nl_type_32 *const nl_actual_7_0 = nl_local_2;
        const nl_type_14 *const nl_actual_10_0 = nl_local_5;
        const nl_read_span_type_6 nl_span_10 = { nl_actual_10_0->elements, 3 };
        (void)nl_span_10;
        const nl_read_span_type_6 nl_actual_7_1 = nl_span_10;
        const size_t nl_actual_7_2 = ((size_t)UINTMAX_C(3));
        const nl_type_24 nl_call_7 = nl_fn_30(nl_actual_7_0, nl_actual_7_1, nl_actual_7_2);
        nl_loan_result_5 = nl_call_7;
    }
    const nl_type_24 nl_local_10 = nl_loan_result_5;
    (void)nl_local_10;
    const nl_type_24 nl_matched_1_15 = nl_local_10;
    size_t nl_match_value_1_15;
    switch (nl_matched_1_15.tag) {
    case 1: {
        nl_match_value_1_15 = ((size_t)UINTMAX_C(0));
        break;
    }
    case 2: {
        const size_t nl_local_11 = nl_matched_1_15.some;
        (void)nl_local_11;
        nl_match_value_1_15 = nl_local_11;
        break;
    }
    default: abort();
    }
    const size_t nl_local_11 = nl_match_value_1_15;
    (void)nl_local_11;
    const _Bool nl_binary_20 = nl_local_11 == ((size_t)UINTMAX_C(14));
    if (!(nl_binary_20)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const nl_type_32 *const nl_actual_23_0 = nl_local_2;
    const size_t nl_actual_23_1 = nl_local_11;
    const nl_type_21 nl_call_23 = nl_fn_48(nl_actual_23_0, nl_actual_23_1);
    const nl_type_21 nl_matched_1_26 = nl_call_23;
    switch (nl_matched_1_26.tag) {
    case 1: {
        if (!(((_Bool)0))) {
            fputs("NewLang: assertion failed\n", stderr);
            abort();
        }
        break;
    }
    case 2: {
        const nl_type_20 nl_local_15 = nl_matched_1_26.some;
        (void)nl_local_15;
        const size_t nl_int_4_0 = nl_local_15.f0;
        const size_t nl_int_4_1 = ((size_t)UINTMAX_C(2));
        const _Bool nl_binary_4 = (_Bool)((uintmax_t)nl_int_4_0 == (uintmax_t)nl_int_4_1);
        if (!(nl_binary_4)) {
            fputs("NewLang: assertion failed\n", stderr);
            abort();
        }
        const size_t nl_int_9_0 = nl_local_15.f1;
        const size_t nl_int_9_1 = ((size_t)UINTMAX_C(2));
        const _Bool nl_binary_9 = (_Bool)((uintmax_t)nl_int_9_0 == (uintmax_t)nl_int_9_1);
        if (!(nl_binary_9)) {
            fputs("NewLang: assertion failed\n", stderr);
            abort();
        }
        break;
    }
    default: abort();
    }
    nl_type_24 nl_loan_result_28;
    {
        const nl_type_14 *const nl_local_15 = &nl_local_4;
        (void)nl_local_15;
        const nl_type_32 *const nl_actual_30_0 = nl_local_2;
        const nl_type_14 *const nl_actual_33_0 = nl_local_15;
        const nl_read_span_type_6 nl_span_33 = { nl_actual_33_0->elements, 3 };
        (void)nl_span_33;
        const nl_read_span_type_6 nl_actual_30_1 = nl_span_33;
        const size_t nl_actual_30_2 = ((size_t)UINTMAX_C(15));
        const nl_type_24 nl_call_30 = nl_fn_30(nl_actual_30_0, nl_actual_30_1, nl_actual_30_2);
        nl_loan_result_28 = nl_call_30;
    }
    const nl_type_24 nl_local_20 = nl_loan_result_28;
    (void)nl_local_20;
    const nl_type_24 nl_matched_1_38 = nl_local_20;
    _Bool nl_match_value_1_38;
    switch (nl_matched_1_38.tag) {
    case 1: {
        nl_match_value_1_38 = ((_Bool)1);
        break;
    }
    case 2: {
        nl_match_value_1_38 = ((_Bool)0);
        break;
    }
    default: abort();
    }
    const _Bool nl_local_21 = nl_match_value_1_38;
    (void)nl_local_21;
    if (!(nl_local_21)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    return;
}

static void nl_fn_17(const nl_type_32 nl_local_2)
{
    (void)nl_local_2;
    const nl_type_32 nl_pattern_3 = nl_local_2;
    const nl_heap_array nl_local_3 = nl_pattern_3.f0;
    (void)nl_local_3;
    const size_t nl_local_4 = nl_pattern_3.f1;
    (void)nl_local_4;
    const nl_heap_array nl_local_5 = nl_pattern_3.f2;
    (void)nl_local_5;
    const size_t nl_local_6 = nl_pattern_3.f3;
    (void)nl_local_6;
    const nl_heap_array nl_local_7 = nl_pattern_3.f4;
    (void)nl_local_7;
    const size_t nl_local_8 = nl_pattern_3.f5;
    (void)nl_local_8;
    const nl_heap_array nl_local_9 = nl_pattern_3.f6;
    (void)nl_local_9;
    const size_t nl_local_10 = nl_pattern_3.f7;
    (void)nl_local_10;
    const uint32_t nl_local_11 = nl_pattern_3.f8;
    (void)nl_local_11;
    nl_release_heap(nl_local_3);
    nl_release_heap(nl_local_5);
    nl_release_heap(nl_local_7);
    nl_release_heap(nl_local_9);
    return;
}

static size_t nl_fn_18(const nl_read_span_type_6 nl_local_2)
{
    (void)nl_local_2;
    size_t nl_loop_carry_4 = ((size_t)UINTMAX_C(0));
    size_t nl_loop_carry_4_1 = ((size_t)UINTMAX_C(0));
    for (;;) {
        const size_t nl_local_3 = nl_loop_carry_4;
        (void)nl_local_3;
        const size_t nl_local_4 = nl_loop_carry_4_1;
        (void)nl_local_4;
        const size_t nl_int_5_0 = nl_local_3;
        const nl_read_span_type_6 nl_actual_4_0 = nl_local_2;
        const size_t nl_span_length_4 = nl_actual_4_0.length;
        const size_t nl_int_5_1 = nl_span_length_4;
        const _Bool nl_binary_5 = (_Bool)((uintmax_t)nl_int_5_0 < (uintmax_t)nl_int_5_1);
        _Bool nl_if_value_2_6;
        if (nl_binary_5) {
            const size_t nl_int_5_0 = nl_local_4;
            const nl_read_span_type_6 nl_actual_4_0 = nl_local_2;
            const size_t nl_span_length_4 = nl_actual_4_0.length;
            const size_t nl_int_5_1 = nl_span_length_4;
            const _Bool nl_binary_5 = (_Bool)((uintmax_t)nl_int_5_0 < (uintmax_t)nl_int_5_1);
            nl_if_value_2_6 = nl_binary_5;
        } else {
            nl_if_value_2_6 = 0;
        }
        if (nl_if_value_2_6) {
            const nl_read_span_type_6 nl_actual_4_0 = nl_local_2;
            const size_t nl_actual_4_1 = nl_local_3;
            const uint8_t *const nl_span_4 = nl_actual_4_0.data + nl_actual_4_1;
            (void)nl_span_4;
            const uint8_t nl_read_5 = *nl_span_4;
            const uint8_t nl_int_7_0 = nl_read_5;
            const uint8_t nl_int_7_1 = 10;
            const _Bool nl_binary_7 = (_Bool)((uintmax_t)nl_int_7_0 == (uintmax_t)nl_int_7_1);
            if (nl_binary_7) {
                const size_t nl_int_4_0 = nl_local_3;
                const size_t nl_int_4_1 = ((size_t)UINTMAX_C(1));
                const size_t nl_binary_4 = (size_t)((uintmax_t)nl_int_4_0 + (uintmax_t)nl_int_4_1);
                const size_t nl_loop_next_8_0 = nl_binary_4;
                const size_t nl_int_7_0 = nl_local_4;
                const size_t nl_int_7_1 = ((size_t)UINTMAX_C(1));
                const size_t nl_binary_7 = (size_t)((uintmax_t)nl_int_7_0 + (uintmax_t)nl_int_7_1);
                const size_t nl_loop_next_8_1 = nl_binary_7;
                nl_loop_carry_4 = nl_loop_next_8_0;
                nl_loop_carry_4_1 = nl_loop_next_8_1;
                continue;
            } else {
                const size_t nl_int_4_0 = nl_local_3;
                const size_t nl_int_4_1 = ((size_t)UINTMAX_C(1));
                const size_t nl_binary_4 = (size_t)((uintmax_t)nl_int_4_0 + (uintmax_t)nl_int_4_1);
                const size_t nl_loop_next_6_0 = nl_binary_4;
                const size_t nl_loop_next_6_1 = nl_local_4;
                nl_loop_carry_4 = nl_loop_next_6_0;
                nl_loop_carry_4_1 = nl_loop_next_6_1;
                continue;
            }
        } else {
            return nl_local_4;
        }
    }
}

static size_t nl_fn_19(const nl_type_32 *const nl_local_3, const nl_read_span_type_6 nl_local_4)
{
    (void)nl_local_3;
    (void)nl_local_4;
    size_t nl_loop_carry_4 = ((size_t)UINTMAX_C(0));
    size_t nl_loop_carry_4_1 = ((size_t)UINTMAX_C(0));
    for (;;) {
        const size_t nl_local_5 = nl_loop_carry_4;
        (void)nl_local_5;
        const size_t nl_local_6 = nl_loop_carry_4_1;
        (void)nl_local_6;
        const nl_type_32 *const nl_actual_2_0 = nl_local_3;
        const nl_read_span_type_6 nl_actual_2_1 = nl_local_4;
        const size_t nl_actual_2_2 = nl_local_5;
        const nl_type_24 nl_call_2 = nl_fn_30(nl_actual_2_0, nl_actual_2_1, nl_actual_2_2);
        const nl_type_24 nl_matched_2_6 = nl_call_2;
        if (nl_matched_2_6.tag == 1) {
            return nl_local_6;
        }
        else if (nl_matched_2_6.tag == 2) {
            const size_t nl_local_11 = nl_matched_2_6.some;
            (void)nl_local_11;
            const size_t nl_int_4_0 = nl_local_11;
            const size_t nl_call_3 = nl_fn_40();
            const size_t nl_int_4_1 = nl_call_3;
            const _Bool nl_binary_4 = (_Bool)((uintmax_t)nl_int_4_0 <= (uintmax_t)nl_int_4_1);
            _Bool nl_if_value_3_5;
            if (nl_binary_4) {
                const nl_read_span_type_6 nl_actual_3_0 = nl_local_4;
                const size_t nl_span_length_3 = nl_actual_3_0.length;
                const size_t nl_int_5_0 = nl_span_length_3;
                const size_t nl_call_4 = nl_fn_40();
                const size_t nl_int_5_1 = nl_call_4;
                const _Bool nl_binary_5 = (_Bool)((uintmax_t)nl_int_5_0 <= (uintmax_t)nl_int_5_1);
                _Bool nl_if_value_4_6;
                if (nl_binary_5) {
                    const size_t nl_int_4_0 = nl_local_6;
                    const size_t nl_call_3 = nl_fn_40();
                    const size_t nl_int_4_1 = nl_call_3;
                    const _Bool nl_binary_4 = (_Bool)((uintmax_t)nl_int_4_0 <= (uintmax_t)nl_int_4_1);
                    nl_if_value_4_6 = nl_binary_4;
                } else {
                    nl_if_value_4_6 = 0;
                }
                nl_if_value_3_5 = nl_if_value_4_6;
            } else {
                nl_if_value_3_5 = 0;
            }
            if (nl_if_value_3_5) {
                const size_t nl_int_5_0 = nl_local_11;
                const nl_read_span_type_6 nl_actual_4_0 = nl_local_4;
                const size_t nl_span_length_4 = nl_actual_4_0.length;
                const size_t nl_int_5_1 = nl_span_length_4;
                const size_t nl_binary_5 = (size_t)((uintmax_t)nl_int_5_0 + (uintmax_t)nl_int_5_1);
                const size_t nl_loop_next_9_0 = nl_binary_5;
                const size_t nl_int_8_0 = nl_local_6;
                const size_t nl_int_8_1 = ((size_t)UINTMAX_C(1));
                const size_t nl_binary_8 = (size_t)((uintmax_t)nl_int_8_0 + (uintmax_t)nl_int_8_1);
                const size_t nl_loop_next_9_1 = nl_binary_8;
                nl_loop_carry_4 = nl_loop_next_9_0;
                nl_loop_carry_4_1 = nl_loop_next_9_1;
                continue;
            } else {
                return nl_local_6;
            }
        }
        else { abort(); }
    }
}

static _Bool nl_fn_21(nl_type_32 *const nl_local_4, const size_t nl_local_5, const size_t nl_local_6)
{
    (void)nl_local_4;
    (void)nl_local_5;
    (void)nl_local_6;
    nl_heap_array *const nl_field_ref_3 = &(nl_local_4->f0);
    nl_heap_array *const nl_actual_4_0 = nl_field_ref_3;
    const nl_write_span_type_6 nl_span_4 = { (uint8_t *)nl_actual_4_0->data, nl_actual_4_0->length };
    (void)nl_span_4;
    const nl_write_span_type_6 nl_local_7 = nl_span_4;
    (void)nl_local_7;
    size_t *const nl_field_ref_8 = &(nl_local_4->f1);
    const size_t nl_read_9 = *nl_field_ref_8;
    const size_t nl_local_8 = nl_read_9;
    (void)nl_local_8;
    const _Bool nl_binary_14 = nl_local_5 > nl_local_8;
    _Bool nl_if_value_1_15;
    if (nl_binary_14) {
        nl_if_value_1_15 = 1;
    } else {
        const size_t nl_int_5_0 = nl_local_8;
        const nl_write_span_type_6 nl_actual_4_0 = nl_local_7;
        const size_t nl_span_length_4 = nl_actual_4_0.length;
        const size_t nl_int_5_1 = nl_span_length_4;
        const _Bool nl_binary_5 = (_Bool)((uintmax_t)nl_int_5_0 > (uintmax_t)nl_int_5_1);
        nl_if_value_1_15 = nl_binary_5;
    }
    if (nl_if_value_1_15) {
        return ((_Bool)0);
    } else {
    }
    const size_t nl_int_23_0 = nl_local_6;
    const size_t nl_int_22_0 = nl_local_8;
    const size_t nl_int_22_1 = nl_local_5;
    const size_t nl_binary_22 = (size_t)((uintmax_t)nl_int_22_0 - (uintmax_t)nl_int_22_1);
    const size_t nl_int_23_1 = nl_binary_22;
    const _Bool nl_binary_23 = (_Bool)((uintmax_t)nl_int_23_0 > (uintmax_t)nl_int_23_1);
    if (nl_binary_23) {
        return ((_Bool)0);
    } else {
    }
    const size_t nl_int_29_0 = nl_local_8;
    const size_t nl_int_29_1 = nl_local_5;
    const size_t nl_binary_29 = (size_t)((uintmax_t)nl_int_29_0 - (uintmax_t)nl_int_29_1);
    const size_t nl_int_31_0 = nl_binary_29;
    const size_t nl_int_31_1 = nl_local_6;
    const size_t nl_binary_31 = (size_t)((uintmax_t)nl_int_31_0 - (uintmax_t)nl_int_31_1);
    const size_t nl_local_9 = nl_binary_31;
    (void)nl_local_9;
    const nl_write_span_type_6 nl_actual_37_0 = nl_local_7;
    const size_t nl_actual_37_1 = nl_local_5;
    const size_t nl_actual_37_2 = nl_local_9;
    const nl_write_span_type_6 nl_span_37 = { nl_actual_37_2 ? nl_actual_37_0.data + nl_actual_37_1 : NULL, nl_actual_37_2 };
    (void)nl_span_37;
    const nl_write_span_type_6 nl_actual_44_0 = nl_span_37;
    const nl_write_span_type_6 nl_actual_43_0 = nl_local_7;
    const size_t nl_int_41_0 = nl_local_5;
    const size_t nl_int_41_1 = nl_local_6;
    const size_t nl_binary_41 = (size_t)((uintmax_t)nl_int_41_0 + (uintmax_t)nl_int_41_1);
    const size_t nl_actual_43_1 = nl_binary_41;
    const size_t nl_actual_43_2 = nl_local_9;
    const nl_write_span_type_6 nl_span_43 = { nl_actual_43_2 ? nl_actual_43_0.data + nl_actual_43_1 : NULL, nl_actual_43_2 };
    (void)nl_span_43;
    const nl_write_span_type_6 nl_actual_44_1 = nl_span_43;
    if (nl_actual_44_0.length)
        memmove(nl_actual_44_0.data, nl_actual_44_1.data, nl_actual_44_0.length * sizeof(*nl_actual_44_0.data));
    size_t *const nl_field_ref_48 = &(nl_local_4->f1);
    const size_t nl_int_51_0 = nl_local_8;
    const size_t nl_int_51_1 = nl_local_6;
    const size_t nl_binary_51 = (size_t)((uintmax_t)nl_int_51_0 - (uintmax_t)nl_int_51_1);
    const size_t nl_incoming_46 = nl_binary_51;
    *nl_field_ref_48 = nl_incoming_46;
    nl_type_32 *const nl_actual_53_0 = nl_local_4;
    nl_fn_31(nl_actual_53_0);
    return ((_Bool)1);
}

static uint8_t nl_fn_24(void)
{
    return 2;
}

static void nl_fn_29(const nl_type_32 *const nl_local_4, const nl_read_span_type_6 nl_local_5, const size_t nl_local_6)
{
    (void)nl_local_4;
    (void)nl_local_5;
    (void)nl_local_6;
    const nl_type_32 *const nl_actual_2_0 = nl_local_4;
    const nl_read_span_type_6 nl_actual_2_1 = nl_local_5;
    const _Bool nl_call_2 = nl_fn_59(nl_actual_2_0, nl_actual_2_1);
    const _Bool nl_local_10 = nl_call_2;
    (void)nl_local_10;
    if (!(nl_local_10)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const size_t *const nl_field_ref_11 = &(nl_local_4->f3);
    const size_t nl_read_12 = *nl_field_ref_11;
    const size_t nl_local_11 = nl_read_12;
    (void)nl_local_11;
    const _Bool nl_binary_17 = nl_local_11 == nl_local_6;
    if (!(nl_binary_17)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    return;
}

static nl_type_24 nl_fn_30(const nl_type_32 *const nl_local_4, const nl_read_span_type_6 nl_local_5, const size_t nl_local_6)
{
    (void)nl_local_4;
    (void)nl_local_5;
    (void)nl_local_6;
    const nl_heap_array *const nl_field_ref_3 = &(nl_local_4->f0);
    const nl_heap_array *const nl_actual_4_0 = nl_field_ref_3;
    const nl_read_span_type_6 nl_span_4 = { (uint8_t *)nl_actual_4_0->data, nl_actual_4_0->length };
    (void)nl_span_4;
    const nl_read_span_type_6 nl_local_7 = nl_span_4;
    (void)nl_local_7;
    const size_t *const nl_field_ref_8 = &(nl_local_4->f1);
    const size_t nl_read_9 = *nl_field_ref_8;
    const size_t nl_local_8 = nl_read_9;
    (void)nl_local_8;
    const size_t nl_int_15_0 = nl_local_8;
    const nl_read_span_type_6 nl_actual_14_0 = nl_local_7;
    const size_t nl_span_length_14 = nl_actual_14_0.length;
    const size_t nl_int_15_1 = nl_span_length_14;
    const _Bool nl_binary_15 = (_Bool)((uintmax_t)nl_int_15_0 > (uintmax_t)nl_int_15_1);
    _Bool nl_if_value_1_16;
    if (nl_binary_15) {
        nl_if_value_1_16 = 1;
    } else {
        const nl_read_span_type_6 nl_actual_3_0 = nl_local_5;
        const size_t nl_span_length_3 = nl_actual_3_0.length;
        const size_t nl_int_5_0 = nl_span_length_3;
        const size_t nl_int_5_1 = ((size_t)UINTMAX_C(0));
        const _Bool nl_binary_5 = (_Bool)((uintmax_t)nl_int_5_0 == (uintmax_t)nl_int_5_1);
        nl_if_value_1_16 = nl_binary_5;
    }
    if (nl_if_value_1_16) {
        nl_type_24 nl_result_2 = {.tag = 1};
        return nl_result_2;
    } else {
    }
    const nl_read_span_type_6 nl_actual_23_0 = nl_local_7;
    const size_t nl_actual_23_1 = ((size_t)UINTMAX_C(0));
    const size_t nl_actual_23_2 = nl_local_8;
    const nl_read_span_type_6 nl_span_23 = { nl_actual_23_2 ? nl_actual_23_0.data + nl_actual_23_1 : NULL, nl_actual_23_2 };
    (void)nl_span_23;
    const nl_read_span_type_6 nl_local_9 = nl_span_23;
    (void)nl_local_9;
    size_t nl_loop_carry_27 = nl_local_6;
    for (;;) {
        const size_t nl_local_10 = nl_loop_carry_27;
        (void)nl_local_10;
        const size_t nl_int_5_0 = nl_local_10;
        const nl_read_span_type_6 nl_actual_4_0 = nl_local_9;
        const size_t nl_span_length_4 = nl_actual_4_0.length;
        const size_t nl_int_5_1 = nl_span_length_4;
        const _Bool nl_binary_5 = (_Bool)((uintmax_t)nl_int_5_0 < (uintmax_t)nl_int_5_1);
        if (nl_binary_5) {
            const nl_read_span_type_6 nl_actual_2_0 = nl_local_9;
            const size_t nl_actual_2_1 = nl_local_10;
            const nl_read_span_type_6 nl_actual_2_2 = nl_local_5;
            const _Bool nl_call_2 = nl_fn_45(nl_actual_2_0, nl_actual_2_1, nl_actual_2_2);
            if (nl_call_2) {
                nl_type_24 nl_result_3 = {.tag = 2, .some = nl_local_10};
                return nl_result_3;
            } else {
                const size_t nl_int_4_0 = nl_local_10;
                const size_t nl_int_4_1 = ((size_t)UINTMAX_C(1));
                const size_t nl_binary_4 = (size_t)((uintmax_t)nl_int_4_0 + (uintmax_t)nl_int_4_1);
                const size_t nl_loop_next_5_0 = nl_binary_4;
                nl_loop_carry_27 = nl_loop_next_5_0;
                continue;
            }
        } else {
            nl_type_24 nl_result_2 = {.tag = 1};
            return nl_result_2;
        }
    }
}

static void nl_fn_31(nl_type_32 *const nl_local_2)
{
    (void)nl_local_2;
    nl_heap_array *const nl_field_ref_3 = &(nl_local_2->f0);
    nl_heap_array *const nl_actual_4_0 = nl_field_ref_3;
    const nl_write_span_type_6 nl_span_4 = { (uint8_t *)nl_actual_4_0->data, nl_actual_4_0->length };
    (void)nl_span_4;
    const nl_write_span_type_6 nl_local_3 = nl_span_4;
    (void)nl_local_3;
    nl_heap_array *const nl_field_ref_8 = &(nl_local_2->f2);
    nl_heap_array *const nl_actual_9_0 = nl_field_ref_8;
    const nl_write_span_type_7 nl_span_9 = { (size_t *)nl_actual_9_0->data, nl_actual_9_0->length };
    (void)nl_span_9;
    const nl_write_span_type_7 nl_local_4 = nl_span_9;
    (void)nl_local_4;
    size_t *const nl_field_ref_13 = &(nl_local_2->f1);
    const size_t nl_read_14 = *nl_field_ref_13;
    const size_t nl_local_5 = nl_read_14;
    (void)nl_local_5;
    const nl_write_span_type_7 nl_actual_18_0 = nl_local_4;
    const size_t nl_span_length_18 = nl_actual_18_0.length;
    const size_t nl_int_20_0 = nl_span_length_18;
    const size_t nl_int_20_1 = ((size_t)UINTMAX_C(0));
    const _Bool nl_binary_20 = (_Bool)((uintmax_t)nl_int_20_0 == (uintmax_t)nl_int_20_1);
    if (nl_binary_20) {
        return;
    } else {
    }
    const nl_write_span_type_7 nl_actual_27_0 = nl_local_4;
    const size_t nl_actual_27_1 = ((size_t)UINTMAX_C(0));
    size_t *const nl_span_27 = nl_actual_27_0.data + nl_actual_27_1;
    (void)nl_span_27;
    const size_t nl_incoming_24 = ((size_t)UINTMAX_C(0));
    *nl_span_27 = nl_incoming_24;
    size_t nl_loop_value_32;
    size_t nl_loop_carry_32 = ((size_t)UINTMAX_C(0));
    size_t nl_loop_carry_32_1 = ((size_t)UINTMAX_C(1));
    for (;;) {
        const size_t nl_local_6 = nl_loop_carry_32;
        (void)nl_local_6;
        const size_t nl_local_7 = nl_loop_carry_32_1;
        (void)nl_local_7;
        const _Bool nl_binary_4 = nl_local_6 < nl_local_5;
        _Bool nl_if_value_2_5;
        if (nl_binary_4) {
            const size_t nl_int_5_0 = nl_local_6;
            const nl_write_span_type_6 nl_actual_4_0 = nl_local_3;
            const size_t nl_span_length_4 = nl_actual_4_0.length;
            const size_t nl_int_5_1 = nl_span_length_4;
            const _Bool nl_binary_5 = (_Bool)((uintmax_t)nl_int_5_0 < (uintmax_t)nl_int_5_1);
            nl_if_value_2_5 = nl_binary_5;
        } else {
            nl_if_value_2_5 = 0;
        }
        if (nl_if_value_2_5) {
            const size_t nl_int_4_0 = nl_local_6;
            const size_t nl_int_4_1 = ((size_t)UINTMAX_C(1));
            const size_t nl_binary_4 = (size_t)((uintmax_t)nl_int_4_0 + (uintmax_t)nl_int_4_1);
            const size_t nl_local_8 = nl_binary_4;
            (void)nl_local_8;
            const nl_write_span_type_6 nl_actual_9_0 = nl_local_3;
            const size_t nl_actual_9_1 = nl_local_6;
            uint8_t *const nl_span_9 = nl_actual_9_0.data + nl_actual_9_1;
            (void)nl_span_9;
            const uint8_t nl_read_10 = *nl_span_9;
            const uint8_t nl_int_12_0 = nl_read_10;
            const uint8_t nl_int_12_1 = 10;
            const _Bool nl_binary_12 = (_Bool)((uintmax_t)nl_int_12_0 == (uintmax_t)nl_int_12_1);
            _Bool nl_if_value_3_13;
            if (nl_binary_12) {
                const size_t nl_int_5_0 = nl_local_7;
                const nl_write_span_type_7 nl_actual_4_0 = nl_local_4;
                const size_t nl_span_length_4 = nl_actual_4_0.length;
                const size_t nl_int_5_1 = nl_span_length_4;
                const _Bool nl_binary_5 = (_Bool)((uintmax_t)nl_int_5_0 < (uintmax_t)nl_int_5_1);
                nl_if_value_3_13 = nl_binary_5;
            } else {
                nl_if_value_3_13 = 0;
            }
            if (nl_if_value_3_13) {
                const nl_write_span_type_7 nl_actual_5_0 = nl_local_4;
                const size_t nl_actual_5_1 = nl_local_7;
                size_t *const nl_span_5 = nl_actual_5_0.data + nl_actual_5_1;
                (void)nl_span_5;
                const size_t nl_incoming_2 = nl_local_8;
                *nl_span_5 = nl_incoming_2;
                const size_t nl_loop_next_12_0 = nl_local_8;
                const size_t nl_int_11_0 = nl_local_7;
                const size_t nl_int_11_1 = ((size_t)UINTMAX_C(1));
                const size_t nl_binary_11 = (size_t)((uintmax_t)nl_int_11_0 + (uintmax_t)nl_int_11_1);
                const size_t nl_loop_next_12_1 = nl_binary_11;
                nl_loop_carry_32 = nl_loop_next_12_0;
                nl_loop_carry_32_1 = nl_loop_next_12_1;
                continue;
            } else {
                const size_t nl_loop_next_4_0 = nl_local_8;
                const size_t nl_loop_next_4_1 = nl_local_7;
                nl_loop_carry_32 = nl_loop_next_4_0;
                nl_loop_carry_32_1 = nl_loop_next_4_1;
                continue;
            }
        } else {
            nl_loop_value_32 = nl_local_7;
            break;
        }
    }
    const size_t nl_local_6 = nl_loop_value_32;
    (void)nl_local_6;
    size_t *const nl_field_ref_37 = &(nl_local_2->f3);
    const size_t nl_incoming_35 = nl_local_6;
    *nl_field_ref_37 = nl_incoming_35;
    return;
}

static size_t nl_fn_32(void)
{
    return ((size_t)UINTMAX_C(64));
}

static size_t nl_fn_33(const nl_type_32 *const nl_local_2)
{
    (void)nl_local_2;
    const nl_heap_array *const nl_field_ref_3 = &(nl_local_2->f4);
    const nl_heap_array *const nl_actual_4_0 = nl_field_ref_3;
    const nl_read_span_type_25 nl_span_4 = { (nl_type_25 *)nl_actual_4_0->data, nl_actual_4_0->length };
    (void)nl_span_4;
    const nl_read_span_type_25 nl_local_3 = nl_span_4;
    (void)nl_local_3;
    const size_t *const nl_field_ref_8 = &(nl_local_2->f5);
    const size_t nl_read_9 = *nl_field_ref_8;
    const size_t nl_local_4 = nl_read_9;
    (void)nl_local_4;
    const size_t nl_int_15_0 = nl_local_4;
    const nl_read_span_type_25 nl_actual_14_0 = nl_local_3;
    const size_t nl_span_length_14 = nl_actual_14_0.length;
    const size_t nl_int_15_1 = nl_span_length_14;
    const _Bool nl_binary_15 = (_Bool)((uintmax_t)nl_int_15_0 <= (uintmax_t)nl_int_15_1);
    size_t nl_if_value_1_16;
    if (nl_binary_15) {
        const nl_read_span_type_25 nl_actual_3_0 = nl_local_3;
        const size_t nl_span_length_3 = nl_actual_3_0.length;
        const size_t nl_int_5_0 = nl_span_length_3;
        const size_t nl_int_5_1 = nl_local_4;
        const size_t nl_binary_5 = (size_t)((uintmax_t)nl_int_5_0 - (uintmax_t)nl_int_5_1);
        nl_if_value_1_16 = nl_binary_5;
    } else {
        nl_if_value_1_16 = ((size_t)UINTMAX_C(0));
    }
    return nl_if_value_1_16;
}

static uint8_t nl_fn_38(void)
{
    return 1;
}

static size_t nl_fn_39(const size_t nl_local_3, const size_t nl_local_4)
{
    (void)nl_local_3;
    (void)nl_local_4;
    const size_t nl_int_4_0 = nl_local_3;
    const size_t nl_call_3 = nl_fn_40();
    const size_t nl_int_4_1 = nl_call_3;
    const _Bool nl_binary_4 = (_Bool)((uintmax_t)nl_int_4_0 <= (uintmax_t)nl_int_4_1);
    _Bool nl_if_value_1_5;
    if (nl_binary_4) {
        const size_t nl_int_4_0 = nl_local_3;
        const size_t nl_int_4_1 = ((size_t)UINTMAX_C(2));
        const size_t nl_binary_4 = (size_t)((uintmax_t)nl_int_4_0 * (uintmax_t)nl_int_4_1);
        const size_t nl_int_6_0 = nl_binary_4;
        const size_t nl_int_6_1 = nl_local_4;
        const _Bool nl_binary_6 = (_Bool)((uintmax_t)nl_int_6_0 >= (uintmax_t)nl_int_6_1);
        nl_if_value_1_5 = nl_binary_6;
    } else {
        nl_if_value_1_5 = 0;
    }
    size_t nl_if_value_1_6;
    if (nl_if_value_1_5) {
        const size_t nl_int_4_0 = nl_local_3;
        const size_t nl_int_4_1 = ((size_t)UINTMAX_C(2));
        const size_t nl_binary_4 = (size_t)((uintmax_t)nl_int_4_0 * (uintmax_t)nl_int_4_1);
        nl_if_value_1_6 = nl_binary_4;
    } else {
        nl_if_value_1_6 = nl_local_4;
    }
    return nl_if_value_1_6;
}

static size_t nl_fn_40(void)
{
    return ((size_t)UINTMAX_C(1000000));
}

static nl_type_26 nl_fn_41(const nl_type_32 *const nl_local_2)
{
    (void)nl_local_2;
    const nl_heap_array *const nl_field_ref_3 = &(nl_local_2->f4);
    const nl_heap_array *const nl_actual_4_0 = nl_field_ref_3;
    const nl_read_span_type_25 nl_span_4 = { (nl_type_25 *)nl_actual_4_0->data, nl_actual_4_0->length };
    (void)nl_span_4;
    const nl_read_span_type_25 nl_local_3 = nl_span_4;
    (void)nl_local_3;
    const size_t *const nl_field_ref_8 = &(nl_local_2->f5);
    const size_t nl_read_9 = *nl_field_ref_8;
    const size_t nl_local_4 = nl_read_9;
    (void)nl_local_4;
    const size_t nl_right_14 = ((size_t)UINTMAX_C(0));
    const _Bool nl_binary_14 = nl_local_4 > nl_right_14;
    _Bool nl_if_value_1_15;
    if (nl_binary_14) {
        const size_t nl_int_5_0 = nl_local_4;
        const nl_read_span_type_25 nl_actual_4_0 = nl_local_3;
        const size_t nl_span_length_4 = nl_actual_4_0.length;
        const size_t nl_int_5_1 = nl_span_length_4;
        const _Bool nl_binary_5 = (_Bool)((uintmax_t)nl_int_5_0 <= (uintmax_t)nl_int_5_1);
        nl_if_value_1_15 = nl_binary_5;
    } else {
        nl_if_value_1_15 = 0;
    }
    nl_type_26 nl_if_value_1_16;
    if (nl_if_value_1_15) {
        const nl_read_span_type_25 nl_actual_6_0 = nl_local_3;
        const size_t nl_int_5_0 = nl_local_4;
        const size_t nl_int_5_1 = ((size_t)UINTMAX_C(1));
        const size_t nl_binary_5 = (size_t)((uintmax_t)nl_int_5_0 - (uintmax_t)nl_int_5_1);
        const size_t nl_actual_6_1 = nl_binary_5;
        const nl_type_25 *const nl_span_6 = nl_actual_6_0.data + nl_actual_6_1;
        (void)nl_span_6;
        const nl_type_25 nl_read_7 = *nl_span_6;
        nl_type_26 nl_result_8 = {.tag = 2, .some = nl_read_7};
        nl_if_value_1_16 = nl_result_8;
    } else {
        nl_type_26 nl_result_2 = {.tag = 1};
        nl_if_value_1_16 = nl_result_2;
    }
    return nl_if_value_1_16;
}

static nl_type_23 nl_fn_42(const nl_type_32 *const nl_local_3, const size_t nl_local_4)
{
    (void)nl_local_3;
    (void)nl_local_4;
    const nl_heap_array *const nl_field_ref_3 = &(nl_local_3->f2);
    const nl_heap_array *const nl_actual_4_0 = nl_field_ref_3;
    const nl_read_span_type_7 nl_span_4 = { (size_t *)nl_actual_4_0->data, nl_actual_4_0->length };
    (void)nl_span_4;
    const nl_read_span_type_7 nl_local_5 = nl_span_4;
    (void)nl_local_5;
    const size_t *const nl_field_ref_8 = &(nl_local_3->f3);
    const size_t nl_read_9 = *nl_field_ref_8;
    const size_t nl_local_6 = nl_read_9;
    (void)nl_local_6;
    const size_t *const nl_field_ref_13 = &(nl_local_3->f1);
    const size_t nl_read_14 = *nl_field_ref_13;
    const size_t nl_local_7 = nl_read_14;
    (void)nl_local_7;
    const _Bool nl_binary_19 = nl_local_4 >= nl_local_6;
    _Bool nl_if_value_1_20;
    if (nl_binary_19) {
        nl_if_value_1_20 = 1;
    } else {
        const size_t nl_int_5_0 = nl_local_4;
        const nl_read_span_type_7 nl_actual_4_0 = nl_local_5;
        const size_t nl_span_length_4 = nl_actual_4_0.length;
        const size_t nl_int_5_1 = nl_span_length_4;
        const _Bool nl_binary_5 = (_Bool)((uintmax_t)nl_int_5_0 >= (uintmax_t)nl_int_5_1);
        nl_if_value_1_20 = nl_binary_5;
    }
    if (nl_if_value_1_20) {
        nl_type_23 nl_result_2 = {.tag = 1};
        return nl_result_2;
    } else {
    }
    const nl_read_span_type_7 nl_actual_26_0 = nl_local_5;
    const size_t nl_actual_26_1 = nl_local_4;
    const size_t *const nl_span_26 = nl_actual_26_0.data + nl_actual_26_1;
    (void)nl_span_26;
    const size_t nl_read_27 = *nl_span_26;
    const size_t nl_local_8 = nl_read_27;
    (void)nl_local_8;
    const size_t nl_int_32_0 = nl_local_4;
    const size_t nl_int_32_1 = ((size_t)UINTMAX_C(1));
    const size_t nl_binary_32 = (size_t)((uintmax_t)nl_int_32_0 + (uintmax_t)nl_int_32_1);
    const size_t nl_local_9 = nl_binary_32;
    (void)nl_local_9;
    const _Bool nl_binary_37 = nl_local_9 < nl_local_6;
    _Bool nl_if_value_1_38;
    if (nl_binary_37) {
        const size_t nl_int_5_0 = nl_local_9;
        const nl_read_span_type_7 nl_actual_4_0 = nl_local_5;
        const size_t nl_span_length_4 = nl_actual_4_0.length;
        const size_t nl_int_5_1 = nl_span_length_4;
        const _Bool nl_binary_5 = (_Bool)((uintmax_t)nl_int_5_0 < (uintmax_t)nl_int_5_1);
        nl_if_value_1_38 = nl_binary_5;
    } else {
        nl_if_value_1_38 = 0;
    }
    size_t nl_if_value_1_39;
    if (nl_if_value_1_38) {
        const nl_read_span_type_7 nl_actual_4_0 = nl_local_5;
        const size_t nl_actual_4_1 = nl_local_9;
        const size_t *const nl_span_4 = nl_actual_4_0.data + nl_actual_4_1;
        (void)nl_span_4;
        const size_t nl_read_5 = *nl_span_4;
        nl_if_value_1_39 = nl_read_5;
    } else {
        nl_if_value_1_39 = nl_local_7;
    }
    const size_t nl_local_10 = nl_if_value_1_39;
    (void)nl_local_10;
    const _Bool nl_binary_44 = nl_local_8 <= nl_local_10;
    nl_type_23 nl_if_value_1_45;
    if (nl_binary_44) {
        const size_t nl_member_4 = nl_local_8;
        const size_t nl_int_7_0 = nl_local_10;
        const size_t nl_int_7_1 = nl_local_8;
        const size_t nl_binary_7 = (size_t)((uintmax_t)nl_int_7_0 - (uintmax_t)nl_int_7_1);
        const size_t nl_member_8 = nl_binary_7;
        const nl_type_22 nl_product_2 = { .f0 = nl_member_4, .f1 = nl_member_8, };
        nl_type_23 nl_result_9 = {.tag = 2, .some = nl_product_2};
        nl_if_value_1_45 = nl_result_9;
    } else {
        nl_type_23 nl_result_2 = {.tag = 1};
        nl_if_value_1_45 = nl_result_2;
    }
    return nl_if_value_1_45;
}

static _Bool nl_fn_44(nl_type_32 *const nl_local_3, const size_t nl_local_4)
{
    (void)nl_local_3;
    (void)nl_local_4;
    for (;;) {
        nl_type_32 *const nl_actual_2_0 = nl_local_3;
        const size_t nl_call_2 = nl_fn_33(nl_actual_2_0);
        const size_t nl_int_5_0 = nl_call_2;
        const size_t nl_int_5_1 = nl_local_4;
        const _Bool nl_binary_5 = (_Bool)((uintmax_t)nl_int_5_0 >= (uintmax_t)nl_int_5_1);
        if (nl_binary_5) {
            return ((_Bool)1);
        } else {
        }
        nl_type_32 *const nl_actual_9_0 = nl_local_3;
        const _Bool nl_call_9 = nl_fn_26(nl_actual_9_0);
        if (nl_call_9) {
            continue;
        } else {
            return ((_Bool)0);
        }
    }
}

static _Bool nl_fn_26(nl_type_32 *const nl_local_2)
{
    (void)nl_local_2;
    nl_heap_array *const nl_field_ref_3 = &(nl_local_2->f4);
    nl_heap_array *const nl_actual_4_0 = nl_field_ref_3;
    const nl_write_span_type_25 nl_span_4 = { (nl_type_25 *)nl_actual_4_0->data, nl_actual_4_0->length };
    (void)nl_span_4;
    const nl_write_span_type_25 nl_local_3 = nl_span_4;
    (void)nl_local_3;
    const nl_write_span_type_25 nl_actual_8_0 = nl_local_3;
    const size_t nl_span_length_8 = nl_actual_8_0.length;
    const size_t nl_int_10_0 = nl_span_length_8;
    const size_t nl_int_10_1 = ((size_t)UINTMAX_C(0));
    const _Bool nl_binary_10 = (_Bool)((uintmax_t)nl_int_10_0 == (uintmax_t)nl_int_10_1);
    _Bool nl_if_value_1_11;
    if (nl_binary_10) {
        nl_if_value_1_11 = 1;
    } else {
        size_t *const nl_field_ref_3 = &(nl_local_2->f5);
        const size_t nl_read_4 = *nl_field_ref_3;
        const size_t nl_int_6_0 = nl_read_4;
        const size_t nl_int_6_1 = ((size_t)UINTMAX_C(0));
        const _Bool nl_binary_6 = (_Bool)((uintmax_t)nl_int_6_0 == (uintmax_t)nl_int_6_1);
        nl_if_value_1_11 = nl_binary_6;
    }
    if (nl_if_value_1_11) {
        return ((_Bool)0);
    } else {
    }
    const nl_write_span_type_25 nl_actual_17_0 = nl_local_3;
    const size_t nl_actual_17_1 = ((size_t)UINTMAX_C(0));
    nl_type_25 *const nl_span_17 = nl_actual_17_0.data + nl_actual_17_1;
    (void)nl_span_17;
    const nl_type_25 nl_read_18 = *nl_span_17;
    const nl_type_25 nl_local_4 = nl_read_18;
    (void)nl_local_4;
    for (;;) {
        const nl_write_span_type_25 nl_actual_4_0 = nl_local_3;
        const size_t nl_actual_4_1 = ((size_t)UINTMAX_C(0));
        nl_type_25 *const nl_span_4 = nl_actual_4_0.data + nl_actual_4_1;
        (void)nl_span_4;
        const nl_type_25 nl_read_5 = *nl_span_4;
        const nl_type_25 nl_local_5 = nl_read_5;
        (void)nl_local_5;
        size_t *const nl_field_ref_9 = &(nl_local_2->f5);
        const size_t nl_read_10 = *nl_field_ref_9;
        const size_t nl_int_12_0 = nl_read_10;
        const size_t nl_int_12_1 = ((size_t)UINTMAX_C(0));
        const _Bool nl_binary_12 = (_Bool)((uintmax_t)nl_int_12_0 == (uintmax_t)nl_int_12_1);
        _Bool nl_if_value_2_13;
        if (nl_binary_12) {
            nl_if_value_2_13 = 1;
        } else {
            const uint32_t nl_int_4_0 = nl_local_5.f4;
            const uint32_t nl_int_4_1 = nl_local_4.f4;
            const _Bool nl_binary_4 = (_Bool)((uintmax_t)nl_int_4_0 != (uintmax_t)nl_int_4_1);
            nl_if_value_2_13 = nl_binary_4;
        }
        if (nl_if_value_2_13) {
            return ((_Bool)1);
        } else {
        }
        nl_type_32 *const nl_actual_17_0 = nl_local_2;
        const _Bool nl_call_17 = nl_fn_25(nl_actual_17_0);
        if (nl_call_17) {
            continue;
        } else {
            return ((_Bool)0);
        }
    }
}

static _Bool nl_fn_25(nl_type_32 *const nl_local_2)
{
    (void)nl_local_2;
    nl_heap_array *const nl_field_ref_3 = &(nl_local_2->f4);
    nl_heap_array *const nl_actual_4_0 = nl_field_ref_3;
    const nl_write_span_type_25 nl_span_4 = { (nl_type_25 *)nl_actual_4_0->data, nl_actual_4_0->length };
    (void)nl_span_4;
    const nl_write_span_type_25 nl_local_3 = nl_span_4;
    (void)nl_local_3;
    size_t *const nl_field_ref_8 = &(nl_local_2->f5);
    const size_t nl_read_9 = *nl_field_ref_8;
    const size_t nl_local_4 = nl_read_9;
    (void)nl_local_4;
    const _Bool nl_binary_14 = nl_local_4 == ((size_t)UINTMAX_C(0));
    _Bool nl_if_value_1_15;
    if (nl_binary_14) {
        nl_if_value_1_15 = 1;
    } else {
        const size_t nl_int_5_0 = nl_local_4;
        const nl_write_span_type_25 nl_actual_4_0 = nl_local_3;
        const size_t nl_span_length_4 = nl_actual_4_0.length;
        const size_t nl_int_5_1 = nl_span_length_4;
        const _Bool nl_binary_5 = (_Bool)((uintmax_t)nl_int_5_0 > (uintmax_t)nl_int_5_1);
        nl_if_value_1_15 = nl_binary_5;
    }
    if (nl_if_value_1_15) {
        return ((_Bool)0);
    } else {
    }
    const nl_write_span_type_25 nl_actual_21_0 = nl_local_3;
    const size_t nl_actual_21_1 = ((size_t)UINTMAX_C(0));
    nl_type_25 *const nl_span_21 = nl_actual_21_0.data + nl_actual_21_1;
    (void)nl_span_21;
    const nl_type_25 nl_read_22 = *nl_span_21;
    const nl_type_25 nl_local_5 = nl_read_22;
    (void)nl_local_5;
    const size_t nl_int_27_0 = nl_local_4;
    const size_t nl_int_27_1 = ((size_t)UINTMAX_C(1));
    const size_t nl_binary_27 = (size_t)((uintmax_t)nl_int_27_0 - (uintmax_t)nl_int_27_1);
    const size_t nl_local_6 = nl_binary_27;
    (void)nl_local_6;
    const nl_write_span_type_25 nl_actual_33_0 = nl_local_3;
    const size_t nl_actual_33_1 = ((size_t)UINTMAX_C(0));
    const size_t nl_actual_33_2 = nl_local_6;
    const nl_write_span_type_25 nl_span_33 = { nl_actual_33_2 ? nl_actual_33_0.data + nl_actual_33_1 : NULL, nl_actual_33_2 };
    (void)nl_span_33;
    const nl_write_span_type_25 nl_actual_38_0 = nl_span_33;
    const nl_write_span_type_25 nl_actual_37_0 = nl_local_3;
    const size_t nl_actual_37_1 = ((size_t)UINTMAX_C(1));
    const size_t nl_actual_37_2 = nl_local_6;
    const nl_write_span_type_25 nl_span_37 = { nl_actual_37_2 ? nl_actual_37_0.data + nl_actual_37_1 : NULL, nl_actual_37_2 };
    (void)nl_span_37;
    const nl_write_span_type_25 nl_actual_38_1 = nl_span_37;
    if (nl_actual_38_0.length)
        memmove(nl_actual_38_0.data, nl_actual_38_1.data, nl_actual_38_0.length * sizeof(*nl_actual_38_0.data));
    size_t *const nl_field_ref_42 = &(nl_local_2->f5);
    const size_t nl_incoming_40 = nl_local_6;
    *nl_field_ref_42 = nl_incoming_40;
    const uint8_t nl_int_47_0 = nl_local_5.f0;
    const uint8_t nl_call_46 = nl_fn_24();
    const uint8_t nl_int_47_1 = nl_call_46;
    const _Bool nl_binary_47 = (_Bool)((uintmax_t)nl_int_47_0 == (uintmax_t)nl_int_47_1);
    _Bool nl_if_value_1_48;
    if (nl_binary_47) {
        nl_type_32 *const nl_actual_2_0 = nl_local_2;
        const size_t nl_actual_2_1 = nl_local_5.f2;
        const _Bool nl_call_2 = nl_fn_27(nl_actual_2_0, nl_actual_2_1);
        nl_if_value_1_48 = nl_call_2;
    } else {
        nl_if_value_1_48 = ((_Bool)1);
    }
    return nl_if_value_1_48;
}

static _Bool nl_fn_27(nl_type_32 *const nl_local_3, const size_t nl_local_4)
{
    (void)nl_local_3;
    (void)nl_local_4;
    nl_heap_array *const nl_field_ref_3 = &(nl_local_3->f6);
    nl_heap_array *const nl_actual_4_0 = nl_field_ref_3;
    const nl_write_span_type_6 nl_span_4 = { (uint8_t *)nl_actual_4_0->data, nl_actual_4_0->length };
    (void)nl_span_4;
    const nl_write_span_type_6 nl_local_5 = nl_span_4;
    (void)nl_local_5;
    size_t *const nl_field_ref_8 = &(nl_local_3->f7);
    const size_t nl_read_9 = *nl_field_ref_8;
    const size_t nl_local_6 = nl_read_9;
    (void)nl_local_6;
    const _Bool nl_binary_14 = nl_local_4 > nl_local_6;
    _Bool nl_if_value_1_15;
    if (nl_binary_14) {
        nl_if_value_1_15 = 1;
    } else {
        const size_t nl_int_5_0 = nl_local_6;
        const nl_write_span_type_6 nl_actual_4_0 = nl_local_5;
        const size_t nl_span_length_4 = nl_actual_4_0.length;
        const size_t nl_int_5_1 = nl_span_length_4;
        const _Bool nl_binary_5 = (_Bool)((uintmax_t)nl_int_5_0 > (uintmax_t)nl_int_5_1);
        nl_if_value_1_15 = nl_binary_5;
    }
    if (nl_if_value_1_15) {
        return ((_Bool)0);
    } else {
    }
    const size_t nl_int_21_0 = nl_local_6;
    const size_t nl_int_21_1 = nl_local_4;
    const size_t nl_binary_21 = (size_t)((uintmax_t)nl_int_21_0 - (uintmax_t)nl_int_21_1);
    const size_t nl_local_7 = nl_binary_21;
    (void)nl_local_7;
    const nl_write_span_type_6 nl_actual_27_0 = nl_local_5;
    const size_t nl_actual_27_1 = ((size_t)UINTMAX_C(0));
    const size_t nl_actual_27_2 = nl_local_7;
    const nl_write_span_type_6 nl_span_27 = { nl_actual_27_2 ? nl_actual_27_0.data + nl_actual_27_1 : NULL, nl_actual_27_2 };
    (void)nl_span_27;
    const nl_write_span_type_6 nl_actual_32_0 = nl_span_27;
    const nl_write_span_type_6 nl_actual_31_0 = nl_local_5;
    const size_t nl_actual_31_1 = nl_local_4;
    const size_t nl_actual_31_2 = nl_local_7;
    const nl_write_span_type_6 nl_span_31 = { nl_actual_31_2 ? nl_actual_31_0.data + nl_actual_31_1 : NULL, nl_actual_31_2 };
    (void)nl_span_31;
    const nl_write_span_type_6 nl_actual_32_1 = nl_span_31;
    if (nl_actual_32_0.length)
        memmove(nl_actual_32_0.data, nl_actual_32_1.data, nl_actual_32_0.length * sizeof(*nl_actual_32_0.data));
    size_t *const nl_field_ref_36 = &(nl_local_3->f7);
    const size_t nl_incoming_34 = nl_local_7;
    *nl_field_ref_36 = nl_incoming_34;
    nl_heap_array *const nl_field_ref_40 = &(nl_local_3->f4);
    nl_heap_array *const nl_actual_41_0 = nl_field_ref_40;
    const nl_write_span_type_25 nl_span_41 = { (nl_type_25 *)nl_actual_41_0->data, nl_actual_41_0->length };
    (void)nl_span_41;
    const nl_write_span_type_25 nl_local_8 = nl_span_41;
    (void)nl_local_8;
    size_t *const nl_field_ref_45 = &(nl_local_3->f5);
    const size_t nl_read_46 = *nl_field_ref_45;
    const size_t nl_local_9 = nl_read_46;
    (void)nl_local_9;
    size_t nl_loop_carry_50 = ((size_t)UINTMAX_C(0));
    for (;;) {
        const size_t nl_local_10 = nl_loop_carry_50;
        (void)nl_local_10;
        const _Bool nl_binary_4 = nl_local_10 < nl_local_9;
        _Bool nl_if_value_2_5;
        if (nl_binary_4) {
            const size_t nl_int_5_0 = nl_local_10;
            const nl_write_span_type_25 nl_actual_4_0 = nl_local_8;
            const size_t nl_span_length_4 = nl_actual_4_0.length;
            const size_t nl_int_5_1 = nl_span_length_4;
            const _Bool nl_binary_5 = (_Bool)((uintmax_t)nl_int_5_0 < (uintmax_t)nl_int_5_1);
            nl_if_value_2_5 = nl_binary_5;
        } else {
            nl_if_value_2_5 = 0;
        }
        if (nl_if_value_2_5) {
            const nl_write_span_type_25 nl_actual_4_0 = nl_local_8;
            const size_t nl_actual_4_1 = nl_local_10;
            nl_type_25 *const nl_span_4 = nl_actual_4_0.data + nl_actual_4_1;
            (void)nl_span_4;
            nl_type_25 *const nl_local_11 = nl_span_4;
            (void)nl_local_11;
            size_t *const nl_field_ref_8 = &(nl_local_11->f3);
            const size_t nl_read_9 = *nl_field_ref_8;
            const size_t nl_local_12 = nl_read_9;
            (void)nl_local_12;
            uint8_t *const nl_field_ref_13 = &(nl_local_11->f0);
            const uint8_t nl_read_14 = *nl_field_ref_13;
            const uint8_t nl_int_16_0 = nl_read_14;
            const uint8_t nl_call_15 = nl_fn_24();
            const uint8_t nl_int_16_1 = nl_call_15;
            const _Bool nl_binary_16 = (_Bool)((uintmax_t)nl_int_16_0 == (uintmax_t)nl_int_16_1);
            _Bool nl_if_value_3_17;
            if (nl_binary_16) {
                const _Bool nl_binary_4 = nl_local_12 >= nl_local_4;
                nl_if_value_3_17 = nl_binary_4;
            } else {
                nl_if_value_3_17 = 0;
            }
            if (nl_if_value_3_17) {
                size_t *const nl_field_ref_4 = &(nl_local_11->f3);
                const size_t nl_int_7_0 = nl_local_12;
                const size_t nl_int_7_1 = nl_local_4;
                const size_t nl_binary_7 = (size_t)((uintmax_t)nl_int_7_0 - (uintmax_t)nl_int_7_1);
                const size_t nl_incoming_2 = nl_binary_7;
                *nl_field_ref_4 = nl_incoming_2;
            } else {
            }
            const size_t nl_int_22_0 = nl_local_10;
            const size_t nl_int_22_1 = ((size_t)UINTMAX_C(1));
            const size_t nl_binary_22 = (size_t)((uintmax_t)nl_int_22_0 + (uintmax_t)nl_int_22_1);
            const size_t nl_loop_next_23_0 = nl_binary_22;
            nl_loop_carry_50 = nl_loop_next_23_0;
            continue;
        } else {
            return ((_Bool)1);
        }
    }
}

static _Bool nl_fn_45(const nl_read_span_type_6 nl_local_4, const size_t nl_local_5, const nl_read_span_type_6 nl_local_6)
{
    (void)nl_local_4;
    (void)nl_local_5;
    (void)nl_local_6;
    const size_t nl_int_5_0 = nl_local_5;
    const nl_read_span_type_6 nl_actual_4_0 = nl_local_4;
    const size_t nl_span_length_4 = nl_actual_4_0.length;
    const size_t nl_int_5_1 = nl_span_length_4;
    const _Bool nl_binary_5 = (_Bool)((uintmax_t)nl_int_5_0 > (uintmax_t)nl_int_5_1);
    if (nl_binary_5) {
        return ((_Bool)0);
    } else {
    }
    const nl_read_span_type_6 nl_actual_10_0 = nl_local_6;
    const size_t nl_span_length_10 = nl_actual_10_0.length;
    const size_t nl_int_15_0 = nl_span_length_10;
    const nl_read_span_type_6 nl_actual_12_0 = nl_local_4;
    const size_t nl_span_length_12 = nl_actual_12_0.length;
    const size_t nl_int_14_0 = nl_span_length_12;
    const size_t nl_int_14_1 = nl_local_5;
    const size_t nl_binary_14 = (size_t)((uintmax_t)nl_int_14_0 - (uintmax_t)nl_int_14_1);
    const size_t nl_int_15_1 = nl_binary_14;
    const _Bool nl_binary_15 = (_Bool)((uintmax_t)nl_int_15_0 > (uintmax_t)nl_int_15_1);
    if (nl_binary_15) {
        return ((_Bool)0);
    } else {
    }
    const nl_read_span_type_6 nl_actual_23_0 = nl_local_4;
    const size_t nl_actual_23_1 = nl_local_5;
    const nl_read_span_type_6 nl_actual_22_0 = nl_local_6;
    const size_t nl_span_length_22 = nl_actual_22_0.length;
    const size_t nl_actual_23_2 = nl_span_length_22;
    const nl_read_span_type_6 nl_span_23 = { nl_actual_23_2 ? nl_actual_23_0.data + nl_actual_23_1 : NULL, nl_actual_23_2 };
    (void)nl_span_23;
    const nl_read_span_type_6 nl_local_7 = nl_span_23;
    (void)nl_local_7;
    size_t nl_loop_carry_27 = ((size_t)UINTMAX_C(0));
    for (;;) {
        const size_t nl_local_8 = nl_loop_carry_27;
        (void)nl_local_8;
        const size_t nl_int_5_0 = nl_local_8;
        const nl_read_span_type_6 nl_actual_4_0 = nl_local_6;
        const size_t nl_span_length_4 = nl_actual_4_0.length;
        const size_t nl_int_5_1 = nl_span_length_4;
        const _Bool nl_binary_5 = (_Bool)((uintmax_t)nl_int_5_0 < (uintmax_t)nl_int_5_1);
        if (nl_binary_5) {
            const nl_read_span_type_6 nl_actual_4_0 = nl_local_7;
            const size_t nl_actual_4_1 = nl_local_8;
            const uint8_t *const nl_span_4 = nl_actual_4_0.data + nl_actual_4_1;
            (void)nl_span_4;
            const uint8_t nl_read_5 = *nl_span_4;
            const uint8_t nl_int_10_0 = nl_read_5;
            const nl_read_span_type_6 nl_actual_8_0 = nl_local_6;
            const size_t nl_actual_8_1 = nl_local_8;
            const uint8_t *const nl_span_8 = nl_actual_8_0.data + nl_actual_8_1;
            (void)nl_span_8;
            const uint8_t nl_read_9 = *nl_span_8;
            const uint8_t nl_int_10_1 = nl_read_9;
            const _Bool nl_binary_10 = (_Bool)((uintmax_t)nl_int_10_0 == (uintmax_t)nl_int_10_1);
            if (nl_binary_10) {
                const size_t nl_int_4_0 = nl_local_8;
                const size_t nl_int_4_1 = ((size_t)UINTMAX_C(1));
                const size_t nl_binary_4 = (size_t)((uintmax_t)nl_int_4_0 + (uintmax_t)nl_int_4_1);
                const size_t nl_loop_next_5_0 = nl_binary_4;
                nl_loop_carry_27 = nl_loop_next_5_0;
                continue;
            } else {
                return ((_Bool)0);
            }
        } else {
            return ((_Bool)1);
        }
    }
}

static nl_type_21 nl_fn_48(const nl_type_32 *const nl_local_3, const size_t nl_local_4)
{
    (void)nl_local_3;
    (void)nl_local_4;
    const size_t nl_int_6_0 = nl_local_4;
    const size_t *const nl_field_ref_4 = &(nl_local_3->f1);
    const size_t nl_read_5 = *nl_field_ref_4;
    const size_t nl_int_6_1 = nl_read_5;
    const _Bool nl_binary_6 = (_Bool)((uintmax_t)nl_int_6_0 > (uintmax_t)nl_int_6_1);
    if (nl_binary_6) {
        nl_type_21 nl_result_2 = {.tag = 1};
        return nl_result_2;
    } else {
    }
    const nl_heap_array *const nl_field_ref_11 = &(nl_local_3->f2);
    const nl_heap_array *const nl_actual_12_0 = nl_field_ref_11;
    const nl_read_span_type_7 nl_span_12 = { (size_t *)nl_actual_12_0->data, nl_actual_12_0->length };
    (void)nl_span_12;
    const nl_read_span_type_7 nl_local_5 = nl_span_12;
    (void)nl_local_5;
    const size_t *const nl_field_ref_16 = &(nl_local_3->f3);
    const size_t nl_read_17 = *nl_field_ref_16;
    const size_t nl_local_6 = nl_read_17;
    (void)nl_local_6;
    size_t nl_loop_carry_22 = ((size_t)UINTMAX_C(0));
    size_t nl_loop_carry_22_1 = ((size_t)UINTMAX_C(0));
    for (;;) {
        const size_t nl_local_7 = nl_loop_carry_22;
        (void)nl_local_7;
        const size_t nl_local_8 = nl_loop_carry_22_1;
        (void)nl_local_8;
        const size_t nl_int_4_0 = nl_local_7;
        const size_t nl_int_4_1 = ((size_t)UINTMAX_C(1));
        const size_t nl_binary_4 = (size_t)((uintmax_t)nl_int_4_0 + (uintmax_t)nl_int_4_1);
        const size_t nl_local_9 = nl_binary_4;
        (void)nl_local_9;
        const _Bool nl_binary_9 = nl_local_9 < nl_local_6;
        _Bool nl_if_value_2_10;
        if (nl_binary_9) {
            const size_t nl_int_5_0 = nl_local_9;
            const nl_read_span_type_7 nl_actual_4_0 = nl_local_5;
            const size_t nl_span_length_4 = nl_actual_4_0.length;
            const size_t nl_int_5_1 = nl_span_length_4;
            const _Bool nl_binary_5 = (_Bool)((uintmax_t)nl_int_5_0 < (uintmax_t)nl_int_5_1);
            nl_if_value_2_10 = nl_binary_5;
        } else {
            nl_if_value_2_10 = 0;
        }
        if (nl_if_value_2_10) {
            const nl_read_span_type_7 nl_actual_4_0 = nl_local_5;
            const size_t nl_actual_4_1 = nl_local_9;
            const size_t *const nl_span_4 = nl_actual_4_0.data + nl_actual_4_1;
            (void)nl_span_4;
            const size_t nl_read_5 = *nl_span_4;
            const size_t nl_local_10 = nl_read_5;
            (void)nl_local_10;
            const _Bool nl_binary_10 = nl_local_10 <= nl_local_4;
            if (nl_binary_10) {
                const size_t nl_loop_next_4_0 = nl_local_9;
                const size_t nl_loop_next_4_1 = nl_local_10;
                nl_loop_carry_22 = nl_loop_next_4_0;
                nl_loop_carry_22_1 = nl_loop_next_4_1;
                continue;
            } else {
            }
        } else {
        }
        const _Bool nl_binary_15 = nl_local_8 <= nl_local_4;
        if (nl_binary_15) {
            const size_t nl_member_4 = nl_local_7;
            const size_t nl_int_7_0 = nl_local_4;
            const size_t nl_int_7_1 = nl_local_8;
            const size_t nl_binary_7 = (size_t)((uintmax_t)nl_int_7_0 - (uintmax_t)nl_int_7_1);
            const size_t nl_member_8 = nl_binary_7;
            const nl_type_20 nl_product_2 = { .f0 = nl_member_4, .f1 = nl_member_8, };
            nl_type_21 nl_result_9 = {.tag = 2, .some = nl_product_2};
            return nl_result_9;
        } else {
            nl_type_21 nl_result_2 = {.tag = 1};
            return nl_result_2;
        }
    }
}

static _Bool nl_fn_49(nl_type_32 *const nl_local_3, const nl_type_25 nl_local_4)
{
    (void)nl_local_3;
    (void)nl_local_4;
    nl_heap_array *const nl_field_ref_3 = &(nl_local_3->f4);
    nl_heap_array *const nl_actual_4_0 = nl_field_ref_3;
    const nl_write_span_type_25 nl_span_4 = { (nl_type_25 *)nl_actual_4_0->data, nl_actual_4_0->length };
    (void)nl_span_4;
    const nl_write_span_type_25 nl_local_5 = nl_span_4;
    (void)nl_local_5;
    size_t *const nl_field_ref_8 = &(nl_local_3->f5);
    const size_t nl_read_9 = *nl_field_ref_8;
    const size_t nl_local_6 = nl_read_9;
    (void)nl_local_6;
    const size_t nl_int_15_0 = nl_local_6;
    const nl_write_span_type_25 nl_actual_14_0 = nl_local_5;
    const size_t nl_span_length_14 = nl_actual_14_0.length;
    const size_t nl_int_15_1 = nl_span_length_14;
    const _Bool nl_binary_15 = (_Bool)((uintmax_t)nl_int_15_0 < (uintmax_t)nl_int_15_1);
    _Bool nl_if_value_1_16;
    if (nl_binary_15) {
        const nl_write_span_type_25 nl_actual_5_0 = nl_local_5;
        const size_t nl_actual_5_1 = nl_local_6;
        nl_type_25 *const nl_span_5 = nl_actual_5_0.data + nl_actual_5_1;
        (void)nl_span_5;
        const nl_type_25 nl_incoming_2 = nl_local_4;
        *nl_span_5 = nl_incoming_2;
        size_t *const nl_field_ref_10 = &(nl_local_3->f5);
        const size_t nl_int_13_0 = nl_local_6;
        const size_t nl_int_13_1 = ((size_t)UINTMAX_C(1));
        const size_t nl_binary_13 = (size_t)((uintmax_t)nl_int_13_0 + (uintmax_t)nl_int_13_1);
        const size_t nl_incoming_8 = nl_binary_13;
        *nl_field_ref_10 = nl_incoming_8;
        nl_if_value_1_16 = ((_Bool)1);
    } else {
        nl_if_value_1_16 = ((_Bool)0);
    }
    return nl_if_value_1_16;
}

static uint8_t nl_fn_50(const nl_type_12 nl_local_2)
{
    (void)nl_local_2;
    const nl_type_12 nl_matched_1_3 = nl_local_2;
    uint8_t nl_match_value_1_3;
    switch (nl_matched_1_3.tag) {
    case 1: {
        nl_match_value_1_3 = 0;
        break;
    }
    case 2: {
        const nl_type_11 nl_local_3 = nl_matched_1_3.variant_2;
        (void)nl_local_3;
        const nl_type_11 nl_matched_2_3 = nl_local_3;
        uint8_t nl_match_value_2_3;
        switch (nl_matched_2_3.tag) {
        case 1: {
            nl_match_value_2_3 = 1;
            break;
        }
        case 2: {
            nl_match_value_2_3 = 2;
            break;
        }
        case 3: {
            nl_match_value_2_3 = 3;
            break;
        }
        default: abort();
        }
        nl_match_value_1_3 = nl_match_value_2_3;
        break;
    }
    default: abort();
    }
    return nl_match_value_1_3;
}

static nl_type_18 nl_fn_57(void)
{
    const uint8_t nl_element_3 = 100;
    const uint8_t nl_element_4 = 101;
    const uint8_t nl_element_5 = 108;
    const uint8_t nl_element_6 = 116;
    const uint8_t nl_element_7 = 97;
    const nl_type_18 nl_array_2 = { .elements = { nl_element_3, nl_element_4, nl_element_5, nl_element_6, nl_element_7, } };
    return nl_array_2;
}

static nl_type_19 nl_fn_58(void)
{
    const uint8_t nl_element_3 = 97;
    const uint8_t nl_element_4 = 108;
    const uint8_t nl_element_5 = 112;
    const uint8_t nl_element_6 = 104;
    const uint8_t nl_element_7 = 97;
    const uint8_t nl_element_8 = 10;
    const uint8_t nl_element_9 = 98;
    const uint8_t nl_element_10 = 101;
    const uint8_t nl_element_11 = 116;
    const uint8_t nl_element_12 = 97;
    const uint8_t nl_element_13 = 10;
    const uint8_t nl_element_14 = 103;
    const uint8_t nl_element_15 = 97;
    const uint8_t nl_element_16 = 109;
    const uint8_t nl_element_17 = 109;
    const uint8_t nl_element_18 = 97;
    const uint8_t nl_element_19 = 10;
    const nl_type_19 nl_array_2 = { .elements = { nl_element_3, nl_element_4, nl_element_5, nl_element_6, nl_element_7, nl_element_8, nl_element_9, nl_element_10, nl_element_11, nl_element_12, nl_element_13, nl_element_14, nl_element_15, nl_element_16, nl_element_17, nl_element_18, nl_element_19, } };
    return nl_array_2;
}

static _Bool nl_fn_59(const nl_type_32 *const nl_local_3, const nl_read_span_type_6 nl_local_4)
{
    (void)nl_local_3;
    (void)nl_local_4;
    const nl_heap_array *const nl_field_ref_3 = &(nl_local_3->f0);
    const nl_heap_array *const nl_actual_4_0 = nl_field_ref_3;
    const nl_read_span_type_6 nl_span_4 = { (uint8_t *)nl_actual_4_0->data, nl_actual_4_0->length };
    (void)nl_span_4;
    const nl_read_span_type_6 nl_local_5 = nl_span_4;
    (void)nl_local_5;
    const size_t *const nl_field_ref_8 = &(nl_local_3->f1);
    const size_t nl_read_9 = *nl_field_ref_8;
    const size_t nl_int_12_0 = nl_read_9;
    const nl_read_span_type_6 nl_actual_11_0 = nl_local_4;
    const size_t nl_span_length_11 = nl_actual_11_0.length;
    const size_t nl_int_12_1 = nl_span_length_11;
    const _Bool nl_binary_12 = (_Bool)((uintmax_t)nl_int_12_0 == (uintmax_t)nl_int_12_1);
    _Bool nl_if_value_1_13;
    if (nl_binary_12) {
        const nl_read_span_type_6 nl_actual_2_0 = nl_local_5;
        const size_t nl_actual_2_1 = ((size_t)UINTMAX_C(0));
        const nl_read_span_type_6 nl_actual_2_2 = nl_local_4;
        const _Bool nl_call_2 = nl_fn_45(nl_actual_2_0, nl_actual_2_1, nl_actual_2_2);
        nl_if_value_1_13 = nl_call_2;
    } else {
        nl_if_value_1_13 = ((_Bool)0);
    }
    return nl_if_value_1_13;
}

static nl_type_16 nl_fn_60(void)
{
    const uint8_t nl_element_3 = 65;
    const uint8_t nl_element_4 = 65;
    const uint8_t nl_element_5 = 108;
    const uint8_t nl_element_6 = 112;
    const uint8_t nl_element_7 = 104;
    const uint8_t nl_element_8 = 65;
    const uint8_t nl_element_9 = 65;
    const uint8_t nl_element_10 = 10;
    const uint8_t nl_element_11 = 100;
    const uint8_t nl_element_12 = 101;
    const uint8_t nl_element_13 = 108;
    const uint8_t nl_element_14 = 116;
    const uint8_t nl_element_15 = 65;
    const uint8_t nl_element_16 = 65;
    const uint8_t nl_element_17 = 10;
    const uint8_t nl_element_18 = 103;
    const uint8_t nl_element_19 = 65;
    const uint8_t nl_element_20 = 65;
    const uint8_t nl_element_21 = 109;
    const uint8_t nl_element_22 = 109;
    const uint8_t nl_element_23 = 65;
    const uint8_t nl_element_24 = 65;
    const uint8_t nl_element_25 = 10;
    const nl_type_16 nl_array_2 = { .elements = { nl_element_3, nl_element_4, nl_element_5, nl_element_6, nl_element_7, nl_element_8, nl_element_9, nl_element_10, nl_element_11, nl_element_12, nl_element_13, nl_element_14, nl_element_15, nl_element_16, nl_element_17, nl_element_18, nl_element_19, nl_element_20, nl_element_21, nl_element_22, nl_element_23, nl_element_24, nl_element_25, } };
    return nl_array_2;
}

static nl_type_16 nl_fn_61(void)
{
    const uint8_t nl_element_3 = 97;
    const uint8_t nl_element_4 = 108;
    const uint8_t nl_element_5 = 112;
    const uint8_t nl_element_6 = 104;
    const uint8_t nl_element_7 = 97;
    const uint8_t nl_element_8 = 10;
    const uint8_t nl_element_9 = 100;
    const uint8_t nl_element_10 = 101;
    const uint8_t nl_element_11 = 108;
    const uint8_t nl_element_12 = 116;
    const uint8_t nl_element_13 = 97;
    const uint8_t nl_element_14 = 10;
    const uint8_t nl_element_15 = 98;
    const uint8_t nl_element_16 = 101;
    const uint8_t nl_element_17 = 116;
    const uint8_t nl_element_18 = 97;
    const uint8_t nl_element_19 = 10;
    const uint8_t nl_element_20 = 103;
    const uint8_t nl_element_21 = 97;
    const uint8_t nl_element_22 = 109;
    const uint8_t nl_element_23 = 109;
    const uint8_t nl_element_24 = 97;
    const uint8_t nl_element_25 = 10;
    const nl_type_16 nl_array_2 = { .elements = { nl_element_3, nl_element_4, nl_element_5, nl_element_6, nl_element_7, nl_element_8, nl_element_9, nl_element_10, nl_element_11, nl_element_12, nl_element_13, nl_element_14, nl_element_15, nl_element_16, nl_element_17, nl_element_18, nl_element_19, nl_element_20, nl_element_21, nl_element_22, nl_element_23, nl_element_24, nl_element_25, } };
    return nl_array_2;
}

static nl_type_17 nl_fn_62(void)
{
    const uint8_t nl_element_3 = 97;
    const uint8_t nl_element_4 = 108;
    const uint8_t nl_element_5 = 112;
    const uint8_t nl_element_6 = 104;
    const uint8_t nl_element_7 = 97;
    const uint8_t nl_element_8 = 10;
    const uint8_t nl_element_9 = 100;
    const uint8_t nl_element_10 = 101;
    const uint8_t nl_element_11 = 108;
    const uint8_t nl_element_12 = 116;
    const uint8_t nl_element_13 = 97;
    const uint8_t nl_element_14 = 10;
    const uint8_t nl_element_15 = 103;
    const uint8_t nl_element_16 = 97;
    const uint8_t nl_element_17 = 109;
    const uint8_t nl_element_18 = 109;
    const uint8_t nl_element_19 = 97;
    const uint8_t nl_element_20 = 10;
    const nl_type_17 nl_array_2 = { .elements = { nl_element_3, nl_element_4, nl_element_5, nl_element_6, nl_element_7, nl_element_8, nl_element_9, nl_element_10, nl_element_11, nl_element_12, nl_element_13, nl_element_14, nl_element_15, nl_element_16, nl_element_17, nl_element_18, nl_element_19, nl_element_20, } };
    return nl_array_2;
}

static nl_type_13 nl_fn_66(void)
{
    const uint8_t nl_element_3 = 97;
    const nl_type_13 nl_array_2 = { .elements = { nl_element_3, } };
    return nl_array_2;
}

static nl_type_15 nl_fn_67(void)
{
    const uint8_t nl_element_3 = 65;
    const uint8_t nl_element_4 = 65;
    const nl_type_15 nl_array_2 = { .elements = { nl_element_3, nl_element_4, } };
    return nl_array_2;
}

static nl_type_14 nl_fn_68(void)
{
    const uint8_t nl_element_3 = 109;
    const uint8_t nl_element_4 = 109;
    const uint8_t nl_element_5 = 97;
    const nl_type_14 nl_array_2 = { .elements = { nl_element_3, nl_element_4, nl_element_5, } };
    return nl_array_2;
}

int main(void)
{
    nl_fn_43();
    return 0;
}
