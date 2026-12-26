#include <inttypes.h>
#include "unit.h"
/* no buffer of its own */
int write_table(FILE *out, const uint32_t *table, int k)
{
  for(int i = 0; i < k; i++)
    if(fprintf(out, "%s0x%08" PRIx32, !i ? "" : i % 5 ? ", " : ",\n    ", table[i]) < 0) return -1;
  return 0;
}
