/* FAIL_AT 番目の malloc だけを失敗させる。 */
#include <stdlib.h>
void *__real_malloc(size_t);
void *__wrap_malloc(size_t);
void *__wrap_malloc(size_t size)
{
    static int count;
    const char *at = getenv("FAIL_AT");
    return ++count == (at ? atoi(at) : 0) ? NULL : __real_malloc(size);
}
