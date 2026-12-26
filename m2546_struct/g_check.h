#include <stddef.h>
#include <stdint.h>
#include <stdbool.h>
#include "j.h"
typedef tk T;
_Static_assert(offsetof(T,start)==0,"offset start");
_Static_assert(_Generic(&((T*)0)->start, int32_t*:1, default:0),"type start");
_Static_assert(offsetof(T,end)==4,"offset end");
_Static_assert(_Generic(&((T*)0)->end, int32_t*:1, default:0),"type end");
_Static_assert(sizeof(T)==8,"size");
_Static_assert(_Alignof(T)==4,"align");
#pragma GCC diagnostic push
#pragma GCC diagnostic error "-Wmissing-field-initializers"
#pragma GCC diagnostic error "-Wmissing-braces"
static inline __attribute__((unused)) T nl_all(void) { return (T){1,1}; }
#pragma GCC diagnostic pop
#pragma GCC diagnostic push
#pragma GCC diagnostic error "-Wpedantic"
extern T nl_two[2];
#pragma GCC diagnostic pop
