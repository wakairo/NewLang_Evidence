#if defined(__GNUC__) && !defined(__clang__) && (__GNUC__ < 14 || (__GNUC__ == 14 && __GNUC_MINOR__ < 2))
#error "NewLang C17 requires GCC 14.2 or later, or Clang; older GCC can miscompile valid C (PR114207)"
#endif
#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stddef.h>
_Static_assert(SIZE_MAX == UINTMAX_C(18446744073709551615), "NewLang usize target mismatch");

_Static_assert(sizeof(size_t) == 8, "NewLang usize target size");
_Static_assert(_Alignof(size_t) == 8, "NewLang usize target alignment");

#include <stddef.h>
typedef struct { uint8_t elements[2]; } nl_type_11;
_Static_assert(sizeof(nl_type_11) == 2 && _Alignof(nl_type_11) == 1, "NewLang Array target layout");
typedef struct { uint32_t elements[2]; } nl_type_12;
_Static_assert(sizeof(nl_type_12) == 8 && _Alignof(nl_type_12) == 4, "NewLang Array target layout");
typedef struct { const uint8_t *data; size_t length; } nl_read_span_type_6;
typedef struct { uint8_t *data; size_t length; } nl_write_span_type_6;
typedef struct { const uint32_t *data; size_t length; } nl_read_span_type_10;
typedef struct { uint32_t *data; size_t length; } nl_write_span_type_10;
static uint32_t nl_fn_13(const nl_read_span_type_10 nl_local_4);
static size_t nl_fn_11(const nl_read_span_type_6 nl_local_7, const uint8_t nl_local_8);
static size_t nl_fn_10(const nl_write_span_type_6 nl_local_13, const nl_read_span_type_6 nl_local_14);
static void nl_fn_12(void);

static uint32_t nl_fn_13(const nl_read_span_type_10 nl_local_4)
{
    (void)nl_local_4;
    size_t nl_loop_carry_4 = ((size_t)UINTMAX_C(0));
    uint32_t nl_loop_carry_4_1 = ((uint32_t)UINTMAX_C(0));
    for (;;) {
        const size_t nl_local_5 = nl_loop_carry_4;
        (void)nl_local_5;
        const uint32_t nl_local_6 = nl_loop_carry_4_1;
        (void)nl_local_6;
        const size_t nl_int_5_0 = nl_local_5;
        const nl_read_span_type_10 nl_actual_4_0 = nl_local_4;
        const size_t nl_span_length_4 = nl_actual_4_0.length;
        const size_t nl_int_5_1 = nl_span_length_4;
        const _Bool nl_binary_5 = (_Bool)((uintmax_t)nl_int_5_0 < (uintmax_t)nl_int_5_1);
        if (nl_binary_5) {
            const nl_read_span_type_10 nl_actual_4_0 = nl_local_4;
            const size_t nl_actual_4_1 = nl_local_5;
            const uint32_t *const nl_span_4 = nl_actual_4_0.data + nl_actual_4_1;
            (void)nl_span_4;
            const uint32_t nl_read_5 = *nl_span_4;
            const uint32_t nl_local_7 = nl_read_5;
            (void)nl_local_7;
            const uint32_t nl_int_10_0 = nl_local_7;
            const uint32_t nl_int_10_1 = nl_local_6;
            const _Bool nl_binary_10 = (_Bool)((uintmax_t)nl_int_10_0 > (uintmax_t)nl_int_10_1);
            uint32_t nl_if_value_3_11;
            if (nl_binary_10) {
                nl_if_value_3_11 = nl_local_7;
            } else {
                nl_if_value_3_11 = nl_local_6;
            }
            const uint32_t nl_local_8 = nl_if_value_3_11;
            (void)nl_local_8;
            const size_t nl_int_16_0 = nl_local_5;
            const size_t nl_int_16_1 = ((size_t)UINTMAX_C(1));
            const size_t nl_binary_16 = (size_t)((uintmax_t)nl_int_16_0 + (uintmax_t)nl_int_16_1);
            const size_t nl_loop_next_18_0 = nl_binary_16;
            const uint32_t nl_loop_next_18_1 = nl_local_8;
            nl_loop_carry_4 = nl_loop_next_18_0;
            nl_loop_carry_4_1 = nl_loop_next_18_1;
            continue;
        } else {
            return nl_local_6;
        }
    }
}

static size_t nl_fn_11(const nl_read_span_type_6 nl_local_7, const uint8_t nl_local_8)
{
    (void)nl_local_7;
    (void)nl_local_8;
    size_t nl_loop_carry_3 = ((size_t)UINTMAX_C(0));
    for (;;) {
        const size_t nl_local_9 = nl_loop_carry_3;
        (void)nl_local_9;
        const size_t nl_int_5_0 = nl_local_9;
        const nl_read_span_type_6 nl_actual_4_0 = nl_local_7;
        const size_t nl_span_length_4 = nl_actual_4_0.length;
        const size_t nl_int_5_1 = nl_span_length_4;
        const _Bool nl_binary_5 = (_Bool)((uintmax_t)nl_int_5_0 < (uintmax_t)nl_int_5_1);
        if (nl_binary_5) {
            const nl_read_span_type_6 nl_actual_4_0 = nl_local_7;
            const size_t nl_actual_4_1 = nl_local_9;
            const uint8_t *const nl_span_4 = nl_actual_4_0.data + nl_actual_4_1;
            (void)nl_span_4;
            const uint8_t nl_read_5 = *nl_span_4;
            const uint8_t nl_int_7_0 = nl_read_5;
            const uint8_t nl_int_7_1 = nl_local_8;
            const _Bool nl_binary_7 = (_Bool)((uintmax_t)nl_int_7_0 == (uintmax_t)nl_int_7_1);
            if (nl_binary_7) {
                return nl_local_9;
            } else {
                const size_t nl_int_4_0 = nl_local_9;
                const size_t nl_int_4_1 = ((size_t)UINTMAX_C(1));
                const size_t nl_binary_4 = (size_t)((uintmax_t)nl_int_4_0 + (uintmax_t)nl_int_4_1);
                const size_t nl_loop_next_5_0 = nl_binary_4;
                nl_loop_carry_3 = nl_loop_next_5_0;
                continue;
            }
        } else {
            const nl_read_span_type_6 nl_actual_3_0 = nl_local_7;
            const size_t nl_span_length_3 = nl_actual_3_0.length;
            return nl_span_length_3;
        }
    }
}

static size_t nl_fn_10(const nl_write_span_type_6 nl_local_13, const nl_read_span_type_6 nl_local_14)
{
    (void)nl_local_13;
    (void)nl_local_14;
    size_t nl_loop_carry_3 = ((size_t)UINTMAX_C(0));
    for (;;) {
        const size_t nl_local_15 = nl_loop_carry_3;
        (void)nl_local_15;
        const size_t nl_int_5_0 = nl_local_15;
        const nl_read_span_type_6 nl_actual_4_0 = nl_local_14;
        const size_t nl_span_length_4 = nl_actual_4_0.length;
        const size_t nl_int_5_1 = nl_span_length_4;
        const _Bool nl_binary_5 = (_Bool)((uintmax_t)nl_int_5_0 < (uintmax_t)nl_int_5_1);
        if (nl_binary_5) {
            const size_t nl_int_5_0 = nl_local_15;
            const nl_write_span_type_6 nl_actual_4_0 = nl_local_13;
            const size_t nl_span_length_4 = nl_actual_4_0.length;
            const size_t nl_int_5_1 = nl_span_length_4;
            const _Bool nl_binary_5 = (_Bool)((uintmax_t)nl_int_5_0 < (uintmax_t)nl_int_5_1);
            if (nl_binary_5) {
                const nl_read_span_type_6 nl_actual_4_0 = nl_local_14;
                const size_t nl_actual_4_1 = nl_local_15;
                const uint8_t *const nl_span_4 = nl_actual_4_0.data + nl_actual_4_1;
                (void)nl_span_4;
                const uint8_t nl_read_5 = *nl_span_4;
                const uint8_t nl_local_16 = nl_read_5;
                (void)nl_local_16;
                const nl_write_span_type_6 nl_actual_11_0 = nl_local_13;
                const size_t nl_actual_11_1 = nl_local_15;
                uint8_t *const nl_span_11 = nl_actual_11_0.data + nl_actual_11_1;
                (void)nl_span_11;
                const uint8_t nl_incoming_8 = nl_local_16;
                *nl_span_11 = nl_incoming_8;
                const size_t nl_int_16_0 = nl_local_15;
                const size_t nl_int_16_1 = ((size_t)UINTMAX_C(1));
                const size_t nl_binary_16 = (size_t)((uintmax_t)nl_int_16_0 + (uintmax_t)nl_int_16_1);
                const size_t nl_loop_next_17_0 = nl_binary_16;
                nl_loop_carry_3 = nl_loop_next_17_0;
                continue;
            } else {
                return nl_local_15;
            }
        } else {
            return nl_local_15;
        }
    }
}

static void nl_fn_12(void)
{
    const uint32_t nl_element_3 = ((uint32_t)UINTMAX_C(1));
    const uint32_t nl_element_4 = ((uint32_t)UINTMAX_C(2));
    const nl_type_12 nl_array_2 = { .elements = { nl_element_3, nl_element_4, } };
    const nl_type_12 nl_local_1 = nl_array_2;
    (void)nl_local_1;
    const uint8_t nl_element_8 = 1;
    const uint8_t nl_element_9 = 2;
    const nl_type_11 nl_array_7 = { .elements = { nl_element_8, nl_element_9, } };
    const nl_type_11 nl_local_2 = nl_array_7;
    (void)nl_local_2;
    uint32_t nl_loan_result_12;
    {
        const nl_type_12 *const nl_local_3 = &nl_local_1;
        (void)nl_local_3;
        const nl_type_12 *const nl_actual_16_0 = nl_local_3;
        const nl_read_span_type_10 nl_span_16 = { nl_actual_16_0->elements, 2 };
        (void)nl_span_16;
        const nl_read_span_type_10 nl_actual_14_0 = nl_span_16;
        const uint32_t nl_call_14 = nl_fn_13(nl_actual_14_0);
        nl_loan_result_12 = nl_call_14;
    }
    const uint32_t nl_local_5 = nl_loan_result_12;
    (void)nl_local_5;
    size_t nl_loan_result_19;
    {
        const nl_type_11 *const nl_local_6 = &nl_local_2;
        (void)nl_local_6;
        const nl_type_11 *const nl_actual_23_0 = nl_local_6;
        const nl_read_span_type_6 nl_span_23 = { nl_actual_23_0->elements, 2 };
        (void)nl_span_23;
        const nl_read_span_type_6 nl_actual_21_0 = nl_span_23;
        const uint8_t nl_actual_21_1 = 3;
        const size_t nl_call_21 = nl_fn_11(nl_actual_21_0, nl_actual_21_1);
        nl_loan_result_19 = nl_call_21;
    }
    const size_t nl_local_9 = nl_loan_result_19;
    (void)nl_local_9;
    const uint8_t nl_element_28 = 1;
    const uint8_t nl_element_29 = 2;
    const nl_type_11 nl_array_27 = { .elements = { nl_element_28, nl_element_29, } };
    nl_type_11 nl_local_10 = nl_array_27;
    (void)nl_local_10;
    size_t nl_loan_result_32;
    {
        nl_type_11 *const nl_local_11 = &nl_local_10;
        (void)nl_local_11;
        size_t nl_loan_result_34;
        {
            const nl_type_11 *const nl_local_12 = &nl_local_2;
            (void)nl_local_12;
            nl_type_11 *const nl_actual_38_0 = nl_local_11;
            const nl_write_span_type_6 nl_span_38 = { nl_actual_38_0->elements, 2 };
            (void)nl_span_38;
            const nl_write_span_type_6 nl_actual_36_0 = nl_span_38;
            const nl_type_11 *const nl_actual_40_0 = nl_local_12;
            const nl_read_span_type_6 nl_span_40 = { nl_actual_40_0->elements, 2 };
            (void)nl_span_40;
            const nl_read_span_type_6 nl_actual_36_1 = nl_span_40;
            const size_t nl_call_36 = nl_fn_10(nl_actual_36_0, nl_actual_36_1);
            nl_loan_result_34 = nl_call_36;
        }
        nl_loan_result_32 = nl_loan_result_34;
    }
    const size_t nl_local_15 = nl_loan_result_32;
    (void)nl_local_15;
    return;
}

int pank_main(void)
{
    nl_fn_12();
    return 0;
}
__attribute__((noinline)) uint32_t p_max(const uint32_t*p,size_t n) { return nl_fn_13((nl_read_span_type_10){p,n}); }
__attribute__((noinline)) size_t p_find(const uint8_t*p,size_t n,uint8_t x) { return nl_fn_11((nl_read_span_type_6){p,n},x); }
__attribute__((noinline)) size_t p_copy(uint8_t*d,size_t m,const uint8_t*p,size_t n) { return nl_fn_10((nl_write_span_type_6){d,m},(nl_read_span_type_6){p,n}); }

__attribute__((noinline)) uint32_t c_max(const uint32_t*p,size_t n){uint32_t t=0;for(size_t i=0;i<n;++i)if(p[i]>t)t=p[i];return t;}
__attribute__((noinline)) size_t c_find(const uint8_t*p,size_t n,uint8_t x){size_t i=0;for(;;){if(i<n){if(p[i]==x)return i;i++;}else return n;}}
__attribute__((noinline)) size_t c_copy(uint8_t*d,size_t m,const uint8_t*p,size_t n){size_t i=0;for(;;){if(i<n){if(i<m){d[i]=p[i];i++;}else return i;}else return i;}}
__attribute__((noinline)) uint32_t d_max(const uint32_t*p,size_t n){uint32_t t=0;for(size_t i=0;i<n;++i)if(p[i]>t)t=p[i];return t;}
__attribute__((noinline)) size_t d_find(const uint8_t*p,size_t n,uint8_t x){size_t i=0;for(;;){if(i<n){if(p[i]==x)return i;i++;}else return n;}}
__attribute__((noinline)) size_t d_copy(uint8_t*d,size_t m,const uint8_t*p,size_t n){size_t i=0;for(;;){if(i<n){if(i<m){d[i]=p[i];i++;}else return i;}else return i;}}
#include <stdio.h>
#include <time.h>
#include <stdlib.h>
static double now(void){struct timespec t;clock_gettime(CLOCK_MONOTONIC,&t);return t.tv_sec*1e9+t.tv_nsec;}
static int cmp(const void*a,const void*b){double x=*(double*)a,y=*(double*)b;return x<y?-1:x>y;}
static size_t x;
#define ONE(e) ({double t=now();for(int k=0;k<reps;++k){x+=(e);__asm__ volatile("":::"memory");}now()-t;})
#define R(p,c,d) ({double q[301],z[301];for(int r=0;r<301;++r){double a=ONE(p),b=ONE(c),w=ONE(d);q[r]=a/b;z[r]=w/b;}qsort(q,301,8,cmp);qsort(z,301,8,cmp);printf("  %.2f (%.2f)",q[150],z[150]);})
static uint32_t U[4096];static uint8_t D[4096],S[4096];
int main(void){for(int i=0;i<4096;++i){U[i]=i*7919u;S[i]=i%200;}
size_t L[]={8,64,4096};for(int j=0;j<3;++j){size_t n=L[j];int reps=200000/(int)(n+20);printf("n=%4zu",n);
R(p_max(U,n),c_max(U,n),d_max(U,n));R(p_find(S,n,255),c_find(S,n,255),d_find(S,n,255));R(p_copy(D,n,S,n),c_copy(D,n,S,n),d_copy(D,n,S,n));puts("");}return x==1;}
