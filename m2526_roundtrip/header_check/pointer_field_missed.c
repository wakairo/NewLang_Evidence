#include <stdint.h>
struct s { char *p; };
_Static_assert(sizeof(((struct s*)0)->p)==8 && ((__typeof__(((struct s*)0)->p))-1 < 0)==0,"field type");
