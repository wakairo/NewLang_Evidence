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
typedef struct { uint8_t f0; } nl_type_11;
_Static_assert(sizeof(nl_type_11) == 1 && _Alignof(nl_type_11) == 1, "NewLang nominal target layout");
_Static_assert(offsetof(nl_type_11, f0) == 0, "NewLang nominal field layout");
typedef struct { uint8_t tag; union { nl_type_11 variant_2; nl_type_11 variant_3; }; } nl_type_10;
_Static_assert(sizeof(nl_type_10) == 2 && _Alignof(nl_type_10) == 1 && offsetof(nl_type_10, tag) == 0, "NewLang closed sum target layout");
_Static_assert(offsetof(nl_type_10, variant_2) == 1 && sizeof(nl_type_11) == 1 && _Alignof(nl_type_11) == 1, "NewLang payload target layout");
_Static_assert(offsetof(nl_type_10, variant_3) == 1 && sizeof(nl_type_11) == 1 && _Alignof(nl_type_11) == 1, "NewLang payload target layout");
static nl_type_10 nl_fn_11(void);
static void nl_fn_10(void);

static nl_type_10 nl_fn_11(void)
{
void *heap[3]={0}; (void)heap;
nl_type_10 grant_result_3;
_Static_assert(sizeof(nl_type_11)==1 && _Alignof(nl_type_11)==1 && _Alignof(max_align_t)>=1, "scalar grant layout");
void *trial3=malloc(sizeof(nl_type_11));
if(!trial3){
nl_type_10 t3={.tag=1}; (void)t3;
nl_type_10 t2=t3; (void)t2;
grant_result_3=t2;
}
else {
heap[1]=trial3; size_t b1=1; (void)b1;
size_t t3=b1; (void)t3;
size_t b2=t3; (void)b2;
size_t b3=t3; (void)b3;
size_t t8=b3; (void)t8;
size_t t7=t8; (void)t7;
size_t b4=t7; (void)b4;
size_t t11=0; (void)t11;
size_t b5=t11; (void)b5;
size_t t17=b4; (void)t17;
uint8_t t19=(uint8_t)UINTMAX_C(41); (void)t19;
nl_type_11 t18=(nl_type_11){.f0=t19,}; (void)t18;
size_t t16=t17; *(nl_type_11 *)heap[t17]=t18; (void)t16;
size_t t15=t16; (void)t15;
size_t t14=t15; (void)t14;
size_t b7=t14; (void)b7;
size_t t26=b7; (void)t26;
size_t t28=t26; (void)t28;
size_t b9=t28; (void)b9;
size_t t31=b9; (void)t31;
nl_type_11 t32=*(nl_type_11 *)heap[t31]; (void)t32;
nl_type_11 t25=t32; (void)t25;
nl_type_11 t24=t25; (void)t24;
nl_type_11 b10=t24; (void)b10;
size_t t38=b7; (void)t38;
size_t t37=t38; (void)t37;
size_t t36=t37; (void)t36;
size_t t35=t36; (void)t35;
size_t b12=t35; (void)b12;
size_t t43=b12; (void)t43;
size_t t42=t43; (void)t42;
size_t b13=t42; (void)b13;
size_t t50=b2; (void)t50;
size_t t51=b13; (void)t51;
free(heap[t50]);
nl_type_11 t53=b10; (void)t53;
nl_type_10 t54={.tag=3, .variant_3=t53}; (void)t54;
nl_type_10 t2=t54; (void)t2;
grant_result_3=t2;
}
nl_type_10 t3=grant_result_3; (void)t3;
nl_type_10 t1=t3; (void)t1;
return t1;
}

static void nl_fn_10(void)
{
    const nl_type_10 nl_call_2 = nl_fn_11();
    const nl_type_10 nl_local_1 = nl_call_2;
    (void)nl_local_1;
    const nl_type_10 nl_matched_1_6 = nl_local_1;
    uint8_t nl_match_value_1_6;
    switch (nl_matched_1_6.tag) {
    case 1: {
        nl_match_value_1_6 = 0;
        break;
    }
    case 2: {
        const nl_type_11 nl_local_2 = nl_matched_1_6.variant_2;
        (void)nl_local_2;
        nl_match_value_1_6 = nl_local_2.f0;
        break;
    }
    case 3: {
        const nl_type_11 nl_local_2 = nl_matched_1_6.variant_3;
        (void)nl_local_2;
        nl_match_value_1_6 = nl_local_2.f0;
        break;
    }
    default: abort();
    }
    const uint8_t nl_local_2 = nl_match_value_1_6;
    (void)nl_local_2;
    const uint8_t nl_int_11_0 = nl_local_2;
    const uint8_t nl_int_11_1 = 41;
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
