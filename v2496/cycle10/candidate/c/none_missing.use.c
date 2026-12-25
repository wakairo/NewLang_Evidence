#include <stdint.h>
#include <stdlib.h>
unsigned long adler32(unsigned long adler, const unsigned char *buf, unsigned len);
int main(void)
{
    return adler32(300286872, NULL, 0) != 1;
}
