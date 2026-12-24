#include <stddef.h>
#include <stdint.h>
size_t core_fn(const uint8_t *s, size_t n)
{
    size_t found = 0, i = 0;
    if (n > 8) return 0;
    while (i < n) {
        if (s[i] == '%') {
            if (i + 1 >= n) break;
            if (s[i + 1] == 'b') { if (found < 8) found++; else return found; }
            i += 2;
        } else i++;
    }
    return found;
}
