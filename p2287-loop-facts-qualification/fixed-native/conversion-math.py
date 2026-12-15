"""Compare the checked interval and payload helpers to exact Python integers."""
from pathlib import Path
import random
import subprocess
import sys

source, output = map(lambda path: Path(path).resolve(), sys.argv[1:])
probe = output / "conversion-math.c"
binary = output / "conversion-math"
probe.write_text(r'''#include <inttypes.h>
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
''')
command = ["/usr/bin/gcc", "-std=c17", "-pedantic-errors", "-Wall", "-Wextra", "-Werror",
           "-I" + str(source / "include"), "-I" + str(source / "src"), str(probe), "-o", str(binary)]
(output / "conversion-math.command").write_text("\n".join(command) + "\n")
subprocess.run(command, check=True)
types = [*[(width, False) for width in (8, 16, 32, 64)],
         *[(width, True) for width in (8, 16, 32, 64)], (64, False)]
seed = 2287
rng = random.Random(seed)
inputs = []
oracles = []
for src, (width, signed) in enumerate(types):
    zero = 1 << (width - 1) if signed else 0
    mask = (1 << width) - 1
    for dst, (target_width, target_signed) in enumerate(types):
        target_zero = 1 << (target_width - 1) if target_signed else 0
        target_mask = (1 << target_width) - 1
        border = {-zero, mask - zero, -1, 0, 1}
        for value in (-target_zero, target_mask - target_zero):
            border.update((value - 1, value, value + 1))
        endpoints = sorted(n for n in border if -zero <= n <= mask - zero)
        intervals = [(a, b) for a in endpoints for b in endpoints if a <= b]
        intervals += [tuple(sorted((rng.randint(-zero, mask - zero),
                                    rng.randint(-zero, mask - zero))))
                      for _ in range(16)]
        for a, b in intervals:
            fits = -target_zero <= a <= b <= target_mask - target_zero
            inputs.append(f"{src} {dst} {a + zero} {b + zero} {a & mask}")
            oracles.append(f"{int(fits)} {a & target_mask}")

data = "\n".join(inputs) + "\n"
(output / "conversion-math-input.txt").write_text(data)
(output / "conversion-math-oracle.txt").write_text("\n".join(oracles) + "\n")
result = subprocess.run([binary], input=data, text=True, capture_output=True, check=True)
(output / "conversion-math.stdout").write_text(result.stdout)
(output / "conversion-math.stderr").write_text(result.stderr)
assert result.stdout.splitlines() == oracles and not result.stderr
print(f"{len(inputs)} exact interval/payload pairs across {len(types)} source and destination types, seed {seed}")
