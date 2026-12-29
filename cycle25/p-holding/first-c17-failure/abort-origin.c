#include <stdio.h>

_Noreturn void __real_abort(void);

_Noreturn void __wrap_abort(void)
{
    fprintf(stderr, "abort caller %p\n", __builtin_return_address(0));
    __real_abort();
}
