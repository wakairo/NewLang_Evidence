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
typedef struct { uint64_t f0; uint64_t f1; uint64_t f2; int64_t f3; size_t f4; int64_t f5; uint64_t f6; int32_t f7; } pank_Color;
_Static_assert(sizeof(pank_Color) == 64 && _Alignof(pank_Color) == 8, "NewLang nominal target layout");
_Static_assert(offsetof(pank_Color, f0) == 0, "NewLang nominal field layout");
_Static_assert(offsetof(pank_Color, f1) == 8, "NewLang nominal field layout");
_Static_assert(offsetof(pank_Color, f2) == 16, "NewLang nominal field layout");
_Static_assert(offsetof(pank_Color, f3) == 24, "NewLang nominal field layout");
_Static_assert(offsetof(pank_Color, f4) == 32, "NewLang nominal field layout");
_Static_assert(offsetof(pank_Color, f5) == 40, "NewLang nominal field layout");
_Static_assert(offsetof(pank_Color, f6) == 48, "NewLang nominal field layout");
_Static_assert(offsetof(pank_Color, f7) == 56, "NewLang nominal field layout");
typedef struct { nl_heap_array f0; } pank_Node;
_Static_assert(sizeof(pank_Node) == 16 && _Alignof(pank_Node) == 8, "NewLang nominal target layout");
_Static_assert(offsetof(pank_Node, f0) == 0, "NewLang nominal field layout");
typedef struct { uint64_t f0; uint64_t f1; } pank_List;
_Static_assert(sizeof(pank_List) == 16 && _Alignof(pank_List) == 8, "NewLang nominal target layout");
_Static_assert(offsetof(pank_List, f0) == 0, "NewLang nominal field layout");
_Static_assert(offsetof(pank_List, f1) == 8, "NewLang nominal field layout");
typedef struct { uint8_t tag; union { nl_heap_array some; }; } pank_MaybeOwner;
_Static_assert(sizeof(pank_MaybeOwner) == 24 && _Alignof(pank_MaybeOwner) == 8 && offsetof(pank_MaybeOwner, tag) == 0, "NewLang closed sum target layout");
_Static_assert(offsetof(pank_MaybeOwner, some) == 8 && sizeof(nl_heap_array) == 16 && _Alignof(nl_heap_array) == 8, "NewLang payload target layout");
typedef struct { const uint8_t *data; size_t length; } pk_a_ok_named_read_span_type_6;
typedef struct { uint8_t *data; size_t length; } pk_a_ok_named_write_span_type_6;
static _Bool pank_c_has_text(const pank_Color *const nl_local_10);
static pank_MaybeOwner pank_c_node_new(void);
static pank_MaybeOwner pank_c_text_dup(const pank_Color *const nl_local_14);
static void pank_end_node(const pank_Node nl_local_15);
static void pank_c_link_text(pank_List *const nl_local_16, const pank_Node nl_local_17, const pank_Color *const nl_local_18, const size_t nl_local_19, const nl_heap_array nl_local_20);
static void pank_c_link(pank_List *const nl_local_14, const pank_Node nl_local_15, const pank_Color *const nl_local_16, const size_t nl_local_17);
static uint8_t pank_split_color(pank_Color *const nl_local_5, const uint32_t nl_local_6, pank_List *const nl_local_7);




static void pank_end_node(const pank_Node nl_local_15)
{
    (void)nl_local_15;
    const pank_Node nl_pattern_3 = nl_local_15;
    const nl_heap_array nl_local_16 = nl_pattern_3.f0;
    (void)nl_local_16;
    nl_release_heap(nl_local_16);
    return;
}



static uint8_t pank_split_color(pank_Color *const nl_local_5, const uint32_t nl_local_6, pank_List *const nl_local_7)
{
    (void)nl_local_5;
    (void)nl_local_6;
    (void)nl_local_7;
    int64_t *const nl_field_ref_3 = &(nl_local_5->f3);
    const int64_t nl_read_4 = *nl_field_ref_3;
    const int64_t nl_local_8 = nl_read_4;
    (void)nl_local_8;
    size_t *const nl_field_ref_8 = &(nl_local_5->f4);
    const size_t nl_read_9 = *nl_field_ref_8;
    const size_t nl_local_9 = nl_read_9;
    (void)nl_local_9;
    const size_t nl_int_15_0 = nl_local_9;
    const size_t nl_int_15_1 = (size_t)nl_local_6;
    const _Bool nl_binary_15 = (_Bool)((uintmax_t)nl_int_15_0 <= (uintmax_t)nl_int_15_1);
    if (nl_binary_15) {
        return 2;
    } else {
    }
    const int64_t nl_int_22_0 = nl_local_8;
    const int64_t nl_int_22_1 = ((int64_t)UINTMAX_C(9223372032559808512));
    const _Bool nl_binary_22 = (_Bool)((intmax_t)nl_int_22_0 > (intmax_t)nl_int_22_1);
    if (nl_binary_22) {
        return 2;
    } else {
    }
    pank_Color *const nl_actual_27_0 = nl_local_5;
    const _Bool nl_call_27 = pank_c_has_text(nl_actual_27_0);
    const _Bool nl_local_11 = nl_call_27;
    (void)nl_local_11;
    const pank_MaybeOwner nl_call_31 = pank_c_node_new();
    const pank_MaybeOwner nl_matched_1_32 = nl_call_31;
    switch (nl_matched_1_32.tag) {
    case 1: {
        return 1;
    }
    case 2: {
        const nl_heap_array nl_local_12 = nl_matched_1_32.some;
        (void)nl_local_12;
        const nl_heap_array nl_member_4 = nl_local_12;
        const pank_Node nl_product_2 = { .f0 = nl_member_4, };
        const pank_Node nl_local_13 = nl_product_2;
        (void)nl_local_13;
        if (nl_local_11) {
            pank_Color *const nl_actual_2_0 = nl_local_5;
            const pank_MaybeOwner nl_call_2 = pank_c_text_dup(nl_actual_2_0);
            const pank_MaybeOwner nl_matched_3_4 = nl_call_2;
            switch (nl_matched_3_4.tag) {
            case 1: {
                const pank_Node nl_actual_2_0 = nl_local_13;
                pank_end_node(nl_actual_2_0);
                return 1;
            }
            case 2: {
                const nl_heap_array nl_local_15 = nl_matched_3_4.some;
                (void)nl_local_15;
                pank_List *const nl_actual_2_0 = nl_local_7;
                const pank_Node nl_actual_2_1 = nl_local_13;
                pank_Color *const nl_actual_2_2 = nl_local_5;
                const size_t nl_actual_2_3 = (size_t)nl_local_6;
                const nl_heap_array nl_actual_2_4 = nl_local_15;
                pank_c_link_text(nl_actual_2_0, nl_actual_2_1, nl_actual_2_2, nl_actual_2_3, nl_actual_2_4);
                break;
            }
            default: abort();
            }
        } else {
            pank_List *const nl_actual_2_0 = nl_local_7;
            const pank_Node nl_actual_2_1 = nl_local_13;
            pank_Color *const nl_actual_2_2 = nl_local_5;
            const size_t nl_actual_2_3 = (size_t)nl_local_6;
            pank_c_link(nl_actual_2_0, nl_actual_2_1, nl_actual_2_2, nl_actual_2_3);
        }
        break;
    }
    default: abort();
    }
    int64_t *const nl_field_ref_45 = &(nl_local_5->f3);
    const int64_t nl_int_49_0 = nl_local_8;
    const int64_t nl_int_49_1 = (int64_t)nl_local_6;
    const int64_t nl_binary_49 = (int64_t)((intmax_t)nl_int_49_0 + (intmax_t)nl_int_49_1);
    const int64_t nl_incoming_43 = nl_binary_49;
    *nl_field_ref_45 = nl_incoming_43;
    size_t *const nl_field_ref_53 = &(nl_local_5->f4);
    const size_t nl_int_57_0 = nl_local_9;
    const size_t nl_int_57_1 = (size_t)nl_local_6;
    const size_t nl_binary_57 = (size_t)((uintmax_t)nl_int_57_0 - (uintmax_t)nl_int_57_1);
    const size_t nl_incoming_51 = nl_binary_57;
    *nl_field_ref_53 = nl_incoming_51;
    return 0;
}


