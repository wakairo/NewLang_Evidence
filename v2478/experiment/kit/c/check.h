#ifndef CHECK_H
#define CHECK_H
/* CHECK は通常は停止する。CHECK_CONTINUE では評価だけして続け、サニタイザ自身の検出を見る。 */
#include <stdio.h>
#include <stdlib.h>
#ifdef CHECK_CONTINUE
#define CHECK(x) ((x) ? (void)0 : (void)fputs("CHECK-FAILED\n", stderr))
#else
#define CHECK(x) ((x) ? (void)0 : (fputs("CHECK-FAILED\n", stderr), _Exit(99)))
#endif
#endif
