/* K4: 寿命の終わった対象への参照を渡す。実行しない。 */
#include "t1_factored.h"
static int attr_set_stacksize(StackAttr *a, size_t size)
{
    if (size < STACK_MIN || size - STACK_MIN > SIZE_MAX / 4) return EINVAL;
    a->stackaddr = 0;
    a->stacksize = size;
    return 0;
}
int main(void)
{
    StackAttr *kept;
    {
        StackAttr a = {131072, 8192, 7};
        kept = &a;
    }
    return attr_set_stacksize(kept, 4096);
}
