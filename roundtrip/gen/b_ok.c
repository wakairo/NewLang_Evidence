#if defined(__GNUC__) && !defined(__clang__) && (__GNUC__ < 14 || (__GNUC__ == 14 && __GNUC_MINOR__ < 2))
#error "NewLang C17 requires GCC 14.2 or later, or Clang; older GCC can miscompile valid C (PR114207)"
#endif
#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stdlib.h>
#include <stddef.h>
_Static_assert(SIZE_MAX == UINTMAX_C(18446744073709551615), "NewLang usize target mismatch");

_Static_assert(sizeof(size_t) == 8, "NewLang usize target size");
_Static_assert(_Alignof(size_t) == 8, "NewLang usize target alignment");

#include <stddef.h>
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
typedef struct { nl_heap_array f0; int64_t f1; size_t f2; int64_t f3; uint64_t f4; int32_t f5; } pank_Color;
_Static_assert(sizeof(pank_Color) == 56 && _Alignof(pank_Color) == 8, "NewLang nominal target layout");
_Static_assert(offsetof(pank_Color, f0) == 0, "NewLang nominal field layout");
_Static_assert(offsetof(pank_Color, f1) == 16, "NewLang nominal field layout");
_Static_assert(offsetof(pank_Color, f2) == 24, "NewLang nominal field layout");
_Static_assert(offsetof(pank_Color, f3) == 32, "NewLang nominal field layout");
_Static_assert(offsetof(pank_Color, f4) == 40, "NewLang nominal field layout");
_Static_assert(offsetof(pank_Color, f5) == 48, "NewLang nominal field layout");
typedef struct { uint64_t f0; uint64_t f1; } pank_List;
_Static_assert(sizeof(pank_List) == 16 && _Alignof(pank_List) == 8, "NewLang nominal target layout");
_Static_assert(offsetof(pank_List, f0) == 0, "NewLang nominal field layout");
_Static_assert(offsetof(pank_List, f1) == 8, "NewLang nominal field layout");
typedef struct { uint8_t tag; union { nl_heap_array some; }; } pank_MaybeOwner;
_Static_assert(sizeof(pank_MaybeOwner) == 24 && _Alignof(pank_MaybeOwner) == 8 && offsetof(pank_MaybeOwner, tag) == 0, "NewLang closed sum target layout");
_Static_assert(offsetof(pank_MaybeOwner, some) == 8 && sizeof(nl_heap_array) == 16 && _Alignof(nl_heap_array) == 8, "NewLang payload target layout");
typedef struct { const uint8_t *data; size_t length; } pk_b_ok_read_span_type_6;
typedef struct { uint8_t *data; size_t length; } pk_b_ok_write_span_type_6;
static pank_MaybeOwner pank_c_node_new(void);
static pank_MaybeOwner pank_c_text_dup(const pk_b_ok_read_span_type_6 nl_local_12);
static void pank_c_link(pank_List *const nl_local_14, const nl_heap_array nl_local_15, const pank_Color nl_local_16);
static uint8_t pank_split_color(pank_Color *const nl_local_6, const uint32_t nl_local_7, pank_List *const nl_local_8);




static uint8_t pank_split_color(pank_Color *const nl_local_6, const uint32_t nl_local_7, pank_List *const nl_local_8)
{
    (void)nl_local_6;
    (void)nl_local_7;
    (void)nl_local_8;
    int64_t *const nl_field_ref_3 = &(nl_local_6->f1);
    const int64_t nl_read_4 = *nl_field_ref_3;
    const int64_t nl_local_9 = nl_read_4;
    (void)nl_local_9;
    size_t *const nl_field_ref_8 = &(nl_local_6->f2);
    const size_t nl_read_9 = *nl_field_ref_8;
    const size_t nl_local_10 = nl_read_9;
    (void)nl_local_10;
    const size_t nl_int_15_0 = nl_local_10;
    const size_t nl_int_15_1 = (size_t)nl_local_7;
    const _Bool nl_binary_15 = (_Bool)((uintmax_t)nl_int_15_0 <= (uintmax_t)nl_int_15_1);
    if (nl_binary_15) {
        return 2;
    } else {
    }
    const int64_t nl_int_22_0 = nl_local_9;
    const int64_t nl_int_22_1 = ((int64_t)UINTMAX_C(9223372032559808512));
    const _Bool nl_binary_22 = (_Bool)((intmax_t)nl_int_22_0 > (intmax_t)nl_int_22_1);
    if (nl_binary_22) {
        return 2;
    } else {
    }
    const pank_MaybeOwner nl_call_27 = pank_c_node_new();
    const pank_MaybeOwner nl_matched_1_28 = nl_call_27;
    switch (nl_matched_1_28.tag) {
    case 1: {
        return 1;
    }
    case 2: {
        const nl_heap_array nl_local_11 = nl_matched_1_28.some;
        (void)nl_local_11;
        nl_heap_array *const nl_field_ref_4 = &(nl_local_6->f0);
        nl_heap_array *const nl_actual_5_0 = nl_field_ref_4;
        const pk_b_ok_write_span_type_6 nl_span_5 = { (uint8_t *)nl_actual_5_0->data, nl_actual_5_0->length };
        (void)nl_span_5;
        const pk_b_ok_write_span_type_6 nl_actual_2_0 = nl_span_5;
        const pank_MaybeOwner nl_call_2 = pank_c_text_dup((pk_b_ok_read_span_type_6){ nl_actual_2_0.data, nl_actual_2_0.length });
        const pank_MaybeOwner nl_matched_2_6 = nl_call_2;
        switch (nl_matched_2_6.tag) {
        case 1: {
            nl_release_heap(nl_local_11);
            return 1;
        }
        case 2: {
            const nl_heap_array nl_local_13 = nl_matched_2_6.some;
            (void)nl_local_13;
            pank_List *const nl_actual_2_0 = nl_local_8;
            const nl_heap_array nl_actual_2_1 = nl_local_11;
            const nl_heap_array nl_member_7 = nl_local_13;
            const int64_t nl_member_9 = nl_local_9;
            const size_t nl_member_12 = (size_t)nl_local_7;
            int64_t *const nl_field_ref_14 = &(nl_local_6->f3);
            const int64_t nl_read_15 = *nl_field_ref_14;
            const int64_t nl_member_16 = nl_read_15;
            uint64_t *const nl_field_ref_18 = &(nl_local_6->f4);
            const uint64_t nl_read_19 = *nl_field_ref_18;
            const uint64_t nl_member_20 = nl_read_19;
            int32_t *const nl_field_ref_22 = &(nl_local_6->f5);
            const int32_t nl_read_23 = *nl_field_ref_22;
            const int32_t nl_member_24 = nl_read_23;
            const pank_Color nl_product_5 = { .f0 = nl_member_7, .f1 = nl_member_9, .f2 = nl_member_12, .f3 = nl_member_16, .f4 = nl_member_20, .f5 = nl_member_24, };
            const pank_Color nl_actual_2_2 = nl_product_5;
            pank_c_link(nl_actual_2_0, nl_actual_2_1, nl_actual_2_2);
            break;
        }
        default: abort();
        }
        break;
    }
    default: abort();
    }
    int64_t *const nl_field_ref_62 = &(nl_local_6->f1);
    const int64_t nl_int_66_0 = nl_local_9;
    const int64_t nl_int_66_1 = (int64_t)nl_local_7;
    const int64_t nl_binary_66 = (int64_t)((intmax_t)nl_int_66_0 + (intmax_t)nl_int_66_1);
    const int64_t nl_incoming_60 = nl_binary_66;
    *nl_field_ref_62 = nl_incoming_60;
    size_t *const nl_field_ref_70 = &(nl_local_6->f2);
    const size_t nl_int_74_0 = nl_local_10;
    const size_t nl_int_74_1 = (size_t)nl_local_7;
    const size_t nl_binary_74 = (size_t)((uintmax_t)nl_int_74_0 - (uintmax_t)nl_int_74_1);
    const size_t nl_incoming_68 = nl_binary_74;
    *nl_field_ref_70 = nl_incoming_68;
    return 0;
}


