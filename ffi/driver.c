#include "lib.h"
#include "driver.h"
#include <assert.h>
#include <stdint.h>
#include <stdio.h>

static uint32_t state;
static uint32_t returns;
static uint32_t reported;
uint32_t stamp(void)
{
    ++returns;
    state += UINT32_C(7);
    printf("S%u ", (unsigned)state);
    return state;
}
void mark(uint32_t n)
{
    reported = n;
    printf("M%u ", (unsigned)n);
}
int main(void)
{
    const size_t got = execute();
    assert(returns == 3 && reported == 21);
    assert(got == 0 || got == 5);
    printf("V%zu\n", got);
    return 0;
}
