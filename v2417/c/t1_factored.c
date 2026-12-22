/* 分割版。範囲の判定を純粋な関数に出し、符号なしの折返しに頼らない。 */
#include "t1_factored.h"
static bool stacksize_is_valid(size_t size)
{
    return size >= STACK_MIN && size - STACK_MIN <= SIZE_MAX / 4;
}
static int attr_set_stacksize(StackAttr *a, size_t size)
{
    if (!stacksize_is_valid(size)) return EINVAL;
    a->stackaddr = 0;
    a->stacksize = size;
    return 0;
}
#include "t1_check.h"
