#include <inttypes.h>
#include <stdio.h>
#include "ordinary_integer_internal.h"

int main(void)
{
    const NLSemanticTypeKind kinds[] = {
        NL_TYPE_U8, NL_TYPE_U16, NL_TYPE_U32, NL_TYPE_U64,
        NL_TYPE_I8, NL_TYPE_I16, NL_TYPE_I32, NL_TYPE_I64, NL_TYPE_USIZE,
    };
    size_t from, to;
    uint64_t low, high, bits;
    while (scanf("%zu %zu %" SCNu64 " %" SCNu64 " %" SCNu64,
                 &from, &to, &low, &high, &bits) == 5) {
        const NLIntegerType *s = nl_integer_kind(kinds[from]);
        const NLIntegerType *t = nl_integer_kind(kinds[to]);
        printf("%d %zu\n", nl_integer_conversion_fits(s, t, (NLIntegerRange){low, high}),
               nl_integer_conversion_bits(s, t, (size_t)bits));
    }
    return 0;
}
