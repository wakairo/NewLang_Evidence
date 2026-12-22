/* 測定用の最小shim。musl 7813e911 の定義を写し、glibc と衝突する名前だけを変える。
 * 出典: include/alltypes.h.in, include/limits.h, src/internal/pthread_impl.h (MIT) */
#ifndef V2417_PTHREAD_IMPL_H
#define V2417_PTHREAD_IMPL_H
#include <errno.h>
#include <stddef.h>
#include <stdint.h>
typedef struct { union { int __i[14]; volatile int __vi[14]; unsigned long __s[7]; } __u; } musl_attr_t;
#define pthread_attr_t musl_attr_t
#define pthread_attr_setstacksize musl_attr_setstacksize
#define _a_stacksize __u.__s[0]
#define _a_guardsize __u.__s[1]
#define _a_stackaddr __u.__s[2]
#undef PTHREAD_STACK_MIN
#define PTHREAD_STACK_MIN 2048
int musl_attr_setstacksize(musl_attr_t *, size_t);
#endif
