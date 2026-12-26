#include <stdint.h>
struct s { char *p; };
_Static_assert(_Generic(((struct s*)0)->p, char:1, signed char:1, unsigned char:1, short:1, unsigned short:1, int:1, unsigned:1, long:1, unsigned long:1, long long:1, unsigned long long:1, _Bool:1, default:0),"integer field");
