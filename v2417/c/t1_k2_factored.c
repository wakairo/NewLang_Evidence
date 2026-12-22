/* K2: 判定の前に stackaddr を書く。失敗時に対象が変わる契約違反。 */
#include "t1_factored.h"
static int attr_set_stacksize(StackAttr *a, size_t size)
{
    a->stackaddr = 0;
    if (size < STACK_MIN || size - STACK_MIN > SIZE_MAX / 4) return EINVAL;
    a->stacksize = size;
    return 0;
}
#include "t1_check.h"
