#include <stdint.h>
#include <stdlib.h>
unsigned long adler32(unsigned long adler, const unsigned char *buf, unsigned len);
int main(void)
{
    uint8_t *t = malloc(20000 ? 20000 : 1);
    if (!t) return 2;
    for (unsigned i = 0; i < 20000; i++) t[i] = (uint8_t)(7 * i + 3);
    unsigned long r = adler32(1, t, 20000);
    free(t);
    return r != 671148331ul;
}
