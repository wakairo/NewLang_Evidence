/* 上流の本文をそのまま取り込む */
#include "../upstream/pthread_attr_setstacksize.c"
#define ATTR musl_attr_t
#define INIT(a, s, g, d) ((a) = (ATTR){0}, (a)._a_stacksize = (s), (a)._a_guardsize = (g), (a)._a_stackaddr = (d))
#define SET musl_attr_setstacksize
#define STACKSIZE(a) (a)._a_stacksize
#define STACKADDR(a) (a)._a_stackaddr
#define GUARD(a) (a)._a_guardsize
#include "t1_check.h"
