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

_Static_assert(UINT16_MAX == 65535 && sizeof(uint16_t) == 2 && _Alignof(uint16_t) == 2, "NewLang requires the checked u16 target layout");
#include <stddef.h>
_Static_assert(sizeof(_Bool) == 1 && _Alignof(_Bool) == 1, "NewLang bool target layout");
typedef struct { uint16_t f0; _Bool f1; } nl_type_12;
_Static_assert(sizeof(nl_type_12) == 4 && _Alignof(nl_type_12) == 2, "NewLang nominal target layout");
_Static_assert(offsetof(nl_type_12, f0) == 0, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_12, f1) == 2, "NewLang nominal field layout");
typedef struct { uint8_t tag; union { nl_type_12 variant_1; }; } nl_type_11;
_Static_assert(sizeof(nl_type_11) == 6 && _Alignof(nl_type_11) == 2 && offsetof(nl_type_11, tag) == 0, "NewLang closed sum target layout");
_Static_assert(offsetof(nl_type_11, variant_1) == 2 && sizeof(nl_type_12) == 4 && _Alignof(nl_type_12) == 2, "NewLang payload target layout");
static nl_type_11 nl_fn_11(const uint16_t b1);
static void nl_fn_10(void);

static nl_type_11 nl_fn_11(const uint16_t b1)
{
    (void)b1;
void *heap[3]={0}; (void)heap;
nl_type_11 grant_result_3;
_Static_assert(sizeof(uint16_t)==2 && _Alignof(uint16_t)==2 && _Alignof(max_align_t)>=2, "scalar grant layout");
void *trial3=malloc(sizeof(uint16_t));
if(!trial3){
nl_type_11 t3={.tag=2}; (void)t3;
nl_type_11 t2=t3; (void)t2;
grant_result_3=t2;
}
else {
heap[1]=trial3; size_t b2=1; (void)b2;
size_t t3=b2; (void)t3;
size_t b3=t3; (void)b3;
size_t b4=t3; (void)b4;
size_t t8=b4; (void)t8;
size_t t7=t8; (void)t7;
size_t b5=t7; (void)b5;
size_t t11=0; (void)t11;
size_t b6=t11; (void)b6;
size_t t17=b5; (void)t17;
uint16_t t18=b1; (void)t18;
size_t t16=t17; *(uint16_t *)heap[t17]=t18; (void)t16;
size_t t15=t16; (void)t15;
size_t t14=t15; (void)t14;
size_t b8=t14; (void)b8;
size_t t24=b8; (void)t24;
size_t t26=t24; (void)t26;
uint16_t t27=*(uint16_t *)heap[t26]; (void)t27;
uint16_t t23=t27; (void)t23;
uint16_t t22=t23; (void)t22;
uint16_t b10=t22; (void)b10;
size_t t33=b8; (void)t33;
size_t t32=t33; (void)t32;
size_t t31=t32; (void)t31;
size_t t30=t31; (void)t30;
size_t b12=t30; (void)b12;
size_t t38=b12; (void)t38;
size_t t37=t38; (void)t37;
size_t b13=t37; (void)b13;
size_t t45=b3; (void)t45;
size_t t46=b13; (void)t46;
free(heap[t45]);
uint16_t t48=b10; (void)t48;
uint16_t t49=(uint16_t)UINTMAX_C(65535); (void)t49;
_Bool t50=t48 < t49; (void)t50;
if(!t50){fputs("NewLang: assertion failed\n",stderr);abort();}
uint16_t t54=b10; (void)t54;
uint16_t t55=(uint16_t)UINTMAX_C(1); (void)t55;
uint16_t t56=(uint16_t)((uintmax_t)t54 + (uintmax_t)t55); (void)t56;
_Bool t58=(_Bool)UINTMAX_C(1); (void)t58;
nl_type_12 t53=(nl_type_12){.f0=t56,.f1=t58,}; (void)t53;
nl_type_11 t60={.tag=1, .variant_1=t53}; (void)t60;
nl_type_11 t2=t60; (void)t2;
grant_result_3=t2;
}
nl_type_11 t3=grant_result_3; (void)t3;
nl_type_11 b2=t3; (void)b2;
nl_type_11 t6=b2; (void)t6;
nl_type_11 t1=t6; (void)t1;
return t1;
}

static void nl_fn_10(void)
{
    const uint16_t nl_actual_2_0 = ((uint16_t)UINT16_C(513));
    const nl_type_11 nl_call_2 = nl_fn_11(nl_actual_2_0);
    const nl_type_11 nl_local_3 = nl_call_2;
    (void)nl_local_3;
    const nl_type_11 nl_matched_1_7 = nl_local_3;
    uint8_t nl_match_value_1_7;
    switch (nl_matched_1_7.tag) {
    case 2: {
        nl_match_value_1_7 = 0;
        break;
    }
    case 1: {
        const nl_type_12 nl_local_4 = nl_matched_1_7.variant_1;
        (void)nl_local_4;
        const _Bool nl_local_5 = nl_local_4.f1;
        (void)nl_local_5;
        const uint16_t nl_local_6 = nl_local_4.f0;
        (void)nl_local_6;
        if (!(nl_local_5)) {
            fputs("NewLang: assertion failed\n", stderr);
            abort();
        }
        const uint16_t nl_int_13_0 = nl_local_6;
        const uint16_t nl_int_13_1 = ((uint16_t)UINT16_C(514));
        const _Bool nl_binary_13 = (_Bool)((uintmax_t)nl_int_13_0 == (uintmax_t)nl_int_13_1);
        if (!(nl_binary_13)) {
            fputs("NewLang: assertion failed\n", stderr);
            abort();
        }
        nl_match_value_1_7 = 153;
        break;
    }
    default: abort();
    }
    const uint8_t nl_local_4 = nl_match_value_1_7;
    (void)nl_local_4;
    const uint8_t nl_int_12_0 = nl_local_4;
    const uint8_t nl_int_12_1 = 153;
    const _Bool nl_binary_12 = (_Bool)((uintmax_t)nl_int_12_0 == (uintmax_t)nl_int_12_1);
    if (!(nl_binary_12)) {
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
