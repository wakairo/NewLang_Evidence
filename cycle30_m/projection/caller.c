#include <stdio.h>
#include <stdlib.h>
#include "grow_api.h"

static bool flag(const char *name)
{
    const char *value = getenv(name);
    return value != NULL && value[0] == '1';
}

int m30_generated_main(void)
{
    const bool need = flag("PANK_TEST_NEED");
    const bool fail_second = flag("PANK_TEST_FAIL_SECOND");
    const uint8_t actual = probe_grow(need);
    const uint8_t expected = need ? (fail_second ? 3U : 2U) : 1U;
    printf("result tag %u\n", (unsigned int)actual);
    return actual != expected;
}
