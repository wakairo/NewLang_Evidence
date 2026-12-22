/* K1: 分割版から下限の判定を消した保守ミス。折返しのため値は偶然正しい。 */
#include "t1_factored.h"
static int attr_set_stacksize(StackAttr *a, size_t size)
{
    if (size - STACK_MIN > SIZE_MAX / 4) return EINVAL;
    a->stackaddr = 0;
    a->stacksize = size;
    return 0;
}
#include "t1_check.h"
