#include "ordinary_integer_internal.h"
#include <stdio.h>

int main(void)
{
    const NLSemanticTypeKind families[] = {NL_TYPE_I8, NL_TYPE_U8, NL_TYPE_M8};
    size_t cases = 0;
    for (size_t t = 0; t < 3; ++t) {
        const NLIntegerType *type = nl_integer_kind(families[t]);
        for (unsigned a = 0; a < 256; ++a) {
            for (unsigned b = 0; b < 256; ++b) {
                const int x = t == 0 && a >= 128 ? (int)a - 256 : (int)a;
                const int y = t == 0 && b >= 128 ? (int)b - 256 : (int)b;
                const int min = t == 0 ? -128 : 0, max = t == 0 ? 127 : 255;
                for (NLIntegerOp op = NL_INTEGER_EQ; op <= NL_INTEGER_REM; ++op) {
                    NLIntegerEvaluation want = NL_INTEGER_PROVEN;
                    int answer = 0;
                    if (t == 2 && (op == NL_INTEGER_DIV || op == NL_INTEGER_REM ||
                                   (op >= NL_INTEGER_LT && op <= NL_INTEGER_GE))) {
                        want = NL_INTEGER_FORBIDDEN;
                    } else if ((op == NL_INTEGER_DIV || op == NL_INTEGER_REM) && y == 0) {
                        want = NL_INTEGER_ZERO_DIVISOR;
                    } else {
                        switch (op) {
                        case NL_INTEGER_EQ: answer = x == y; break;
                        case NL_INTEGER_NE: answer = x != y; break;
                        case NL_INTEGER_LT: answer = x < y; break;
                        case NL_INTEGER_LE: answer = x <= y; break;
                        case NL_INTEGER_GT: answer = x > y; break;
                        case NL_INTEGER_GE: answer = x >= y; break;
                        case NL_INTEGER_ADD: answer = x + y; break;
                        case NL_INTEGER_SUB: answer = x - y; break;
                        case NL_INTEGER_MUL: answer = x * y; break;
                        case NL_INTEGER_DIV: answer = x / y; break;
                        case NL_INTEGER_REM: answer = x % y; break;
                        default: return 1;
                        }
                        if (t != 2 && (answer < min || answer > max))
                            want = NL_INTEGER_OUT_OF_RANGE;
                    }
                    bool known = false;
                    size_t bits = 0;
                    const NLIntegerEvaluation got = nl_integer_eval(
                        type, op, (NLSemanticValueView){.scalar_known = true, .scalar_value = a},
                        (NLSemanticValueView){.scalar_known = true, .scalar_value = b}, &known, &bits);
                    if (got != want || (want == NL_INTEGER_PROVEN &&
                                       (!known || bits != ((unsigned)answer & 255)))) {
                        fprintf(stderr, "%s op %d x %d y %d got %d want %d bits %zu value %d\n",
                                type->name, op, x, y, got, want, bits, answer);
                        return 1;
                    }
                    ++cases;
                }
            }
        }
    }
    printf("integer result and refusal cases %zu\n", cases);
    return 0;
}
