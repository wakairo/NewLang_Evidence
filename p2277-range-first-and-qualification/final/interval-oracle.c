#include "ordinary_integer_internal.h"

bool range_test(unsigned type_index, unsigned op_index,
                uint64_t a, uint64_t b, uint64_t c, uint64_t d)
{
    const NLIntegerOp operations[] = {NL_INTEGER_ADD, NL_INTEGER_SUB,
                                       NL_INTEGER_MUL};
    return nl_integer_range_fits(&nl_integer_types[type_index],
                                 operations[op_index], (NLIntegerRange){a, b},
                                 (NLIntegerRange){c, d});
}
