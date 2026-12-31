#include <stdint.h>
#include <stdlib.h>

extern void pilot_alloc_role(uint64_t role);

uint32_t pilot_probe(uint32_t old, uint32_t new_value, uint64_t n)
{
    if (n < 1 || n > 4096)
        return old;
    pilot_alloc_role(1);
    uint32_t *bounds = calloc(n, sizeof(*bounds));
    if (bounds == NULL)
        return old;
    pilot_alloc_role(2);
    uint32_t *values = calloc(n, sizeof(*values));
    if (values == NULL) {
        free(bounds);
        return old;
    }
    bounds[0] = old;
    values[n - 1] = new_value;
    uint32_t result = values[n - 1];
    free(values);
    free(bounds);
    return result;
}
