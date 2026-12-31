#include <assert.h>
int main(void)
{
    unsigned i;
    __CPROVER_havoc_object(&i);
#ifndef BAD
    __CPROVER_assume(i < 2);
#endif
    char table[2] = {0, 1};
    assert(table[i] < 2);
}
