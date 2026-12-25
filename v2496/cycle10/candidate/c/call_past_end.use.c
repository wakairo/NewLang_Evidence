#include <stdint.h>
#include <stdlib.h>
unsigned long adler32(unsigned long adler, const unsigned char *buf, unsigned len);
int main(void)
{
    uint8_t t[3] = {97, 98, 99};
    return adler32(1, t + 4, 0) == 0;
}
