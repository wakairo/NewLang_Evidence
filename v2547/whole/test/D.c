#include <stdlib.h>
#include <string.h>
#include "unit.h"
#include "port.h"
char *quote(const char *s) { static uint8_t b[2048]; size_t n = 0; if(!t_quote(s, b, 2047, &n)) return NULL; b[n] = 0; char *p = malloc(n + 1); if(p) memcpy(p, b, n + 1); return p; }
