#include "good.h"
#include <stdio.h>
#include <string.h>
int main(void) {
    const char *t = "pank checks spans";
    printf("count=%zu\n", count_byte((const uint8_t *)t, strlen(t), 's'));
    return 0;
}
