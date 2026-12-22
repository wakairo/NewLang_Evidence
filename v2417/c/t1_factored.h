#include <errno.h>
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
typedef struct { size_t stacksize, guardsize, stackaddr; } StackAttr;
enum { STACK_MIN = 2048 };
#define ATTR StackAttr
#define INIT(a, s, g, d) ((a) = (ATTR){(s), (g), (d)})
#define SET attr_set_stacksize
#define STACKSIZE(a) (a).stacksize
#define STACKADDR(a) (a).stackaddr
#define GUARD(a) (a).guardsize
