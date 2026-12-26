#include "tu.h"
#include <stdlib.h>
int main(void) { tok_t *t = calloc(4, sizeof *t); if (!t) return 1; close_token(t, 4, 3, 7); int r = t[3].end; free(t); return r != 7; }
