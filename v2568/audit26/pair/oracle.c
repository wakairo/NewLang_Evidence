#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>

uint32_t lookup(uint8_t seed, uint8_t selector);

int main(int argc, char **argv) {
    if (argc != 2) return 2;
    const unsigned limit = (unsigned)strtoul(argv[1], NULL, 10);
    if (limit != 3 && limit != 4) return 2;
    unsigned tried = 0;
    for (unsigned seed = 0; seed <= UINT8_MAX; ++seed) {
        for (unsigned index = 0; index <= UINT8_MAX; ++index) {
            unsigned expected = 256;
            switch (index) {
                case 0: expected = seed; break;
                case 1: expected = 11; break;
                case 2: expected = 29; break;
                case 3: if (limit == 4) expected = 47; break;
            }
            if (lookup((uint8_t)seed, (uint8_t)index) != expected) return 1;
            ++tried;
        }
    }
    printf("%u\n", tried);
    return 0;
}
