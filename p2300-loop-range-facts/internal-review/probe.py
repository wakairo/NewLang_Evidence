from contextlib import redirect_stdout
from pathlib import Path
import re
import subprocess
import sys

root = Path(__file__).resolve().parent
source = Path("/workspace/scratch/p2290/source")
adopted = Path("/workspace/scratch/p2300/build-base")
private = Path("/workspace/scratch/p2290/build")
original_head = "f3ce6175760c66e21f8a2fad495d7a92621506ca"
repaired_head = "f644a3091f61eb86aaf3b7a168ba25eb65d6d09d"

fragment_probe = r"""
#include "control.h"
#include "newlang/parser.h"
#include "newlang/semantic.h"
#include <stdio.h>

int main(int argc, char **argv)
{
    if (argc != 2) return 2;
    NLSource *source = NULL;
    NLParser *parser = NULL;
    NLSyntaxTree *tree = NULL;
    NLSemanticContext *context = NULL;
    NLCheckedFragment *artifact = NULL;
    NLCheckDiagnostic diagnostic = {0};
    if (nl_source_load(argv[1], &source) != NL_SOURCE_OK ||
        nl_parser_create(source, &parser) != NL_PARSE_OK ||
        nl_parser_parse_source_fragment(parser, &tree, NULL) != NL_PARSE_OK ||
        nl_semantic_create(&context) != NL_CHECK_OK)
        return 2;
    NLTypeId usize = nl_semantic_core_type(context, NL_TYPE_USIZE);
    NLSymbolId unproved;
    if (nl_semantic_seed_scalar(context, "unproved",
                                (NLScalarValue){usize, false, 0},
                                &unproved) != NL_CHECK_OK)
        return 2;
    NLCheckStatus status =
        nl_semantic_check_source_fragment(context, tree, &artifact, &diagnostic);
    printf("CHECK=%d diagnostic=%s", status,
           diagnostic.diagnostic.code ? diagnostic.diagnostic.code : "-");
    if (status == NL_CHECK_OK) {
        NLScalarLoopView loop = {0};
        const bool owned =
            nl_control_scalar_loop(artifact, nl_checked_root(artifact), &loop);
        printf(" owned=%d", owned);
        if (owned) {
            NLCheckStatus replay = nl_control_scalar_loop_lower(&loop);
            printf(" replay=%d slot=%zu lower=%zu", replay, loop.lower.slot,
                   loop.lower.minimum);
        }
    }
    puts("");
    nl_checked_destroy(artifact);
    nl_syntax_tree_destroy(tree);
    nl_parser_destroy(parser);
    nl_source_destroy(source);
    nl_semantic_destroy(context);
    return 0;
}
"""
recurrent_fragment = """
loop (cursor = SEED) {
    let result = OP;
    if (cursor > usize(3)) { continue(STEP); }
    else { break result; }
}
"""
positive_unit = """
fn main() -> unit {
    let observed = loop (phase = usize(1), cursor = usize(5) + usize(4)) {
        let divisor = cursor;
        let quotient = usize(81) / { let copied = divisor; copied };
        if (phase == usize(1)) { continue(usize(0), divisor); }
        else { break quotient; }
    };
    observed;
    unit
}
"""
candidate_chain = """
fn main() -> unit {
    let observed = loop (cursor = usize(12)) {
        let result = usize(72) / cursor;
        if (cursor < usize(3)) { continue(usize(0)); }
        else {
            if (cursor > usize(8)) { continue(usize(7)); }
            else {
                if (cursor > usize(4)) { continue(usize(4)); }
                else { break result; }
            }
        }
    };
    observed;
    unit
}
"""
existing_emitter_boundary = """
fn main() -> unit {
    let observed = loop (cursor = usize(9)) {
        if (cursor > usize(6)) { continue(usize(6)); }
        else {
            let result = OP;
            if (cursor > usize(3)) { continue(usize(3)); }
            else { break result; }
        }
    };
    observed;
    unit
}
"""
loan_unit = """
fn main() -> unit {
    let octet = u8(9);
    let observed = loop (cursor = usize(9)) {
        let quotient = loan_read(octet) { |r| usize(81) / cursor };
        if (cursor > usize(3)) { continue(usize(3)); }
        else { break quotient; }
    };
    observed;
    unit
}
"""
existing_guard = """
fn main() -> unit {
    let observed = loop (cursor = usize(8)) {
        if (cursor == usize(0)) { break cursor; }
        else {
            let quotient = usize(24) / cursor;
            quotient;
            continue(usize(0));
        }
    };
    observed;
    unit
}
"""
codes = ("newlang_semantic", "newlang_checked", "newlang_parser",
         "newlang_syntax", "newlang_lexer", "newlang_diagnostic", "newlang_source")

def command(arguments, check=False):
    return subprocess.run(arguments, capture_output=True, check=check, timeout=12)

def input_file(name, content):
    path = root / (name + ".pank")
    path.write_text(content.strip() + "\n")
    return path

def first_line(result):
    text = result.stderr.decode().splitlines()
    return text[0] if text else "-"

def semantic_cases():
    file = root / "fragment.c"
    file.write_text(fragment_probe.strip() + "\n")
    for name, op, seed, step in [
        ("fragment-subtract", "cursor - usize(2)", "usize(8)", "usize(3)"),
        ("fragment-divide", "usize(24) / cursor", "usize(8)", "usize(3)"),
        ("fragment-remainder", "usize(24) % cursor", "usize(8)", "usize(3)"),
        ("fragment-literal-divisor", "cursor / usize(2)", "usize(8)", "usize(3)"),
        ("fragment-zero-seed", "usize(24) / cursor", "usize(0)", "usize(3)"),
        ("fragment-zero-step", "usize(24) / cursor", "usize(8)", "usize(0)"),
    ]:
        yield name, input_file(name, recurrent_fragment.replace("OP", op)
                               .replace("SEED", seed).replace("STEP", step))
    name = "fragment-outside-loop"
    yield name, input_file(name, "{ assert(unproved != usize(0)); usize(24) / unproved }")

def build_and_run_fragment_probes():
    cases = tuple(semantic_cases())
    for tag, build in [("adopted", adopted), ("repaired", private)]:
        exe = root / f"fragment-{tag}"
        command(["cc", "-std=c17", "-Wall", "-Wextra", "-Werror", "-I", str(source / "include"),
                 "-I", str(source / "src"), root / "fragment.c", "-Wl,--start-group",
                 *(build / (f"lib{code}.a") for code in codes), "-Wl,--end-group", "-o", exe], check=True)
        for name, file in cases:
            print(tag, name, command([exe, file], check=True).stdout.decode().strip())

def source_cases():
    yield "same-carry-block-copy", positive_unit, 9
    yield "fixed-candidate-chain", candidate_chain, 18
    yield "nested-emission-boundary", existing_emitter_boundary.replace("OP", "cursor"), None
    yield "nested-emission-division", existing_emitter_boundary.replace("OP", "usize(72) / cursor"), None
    yield "loan-interior", loan_unit, None
    yield "existing-lexical-guard", existing_guard, None
    yield "other-carry", positive_unit.replace("let divisor = cursor;", "let divisor = phase;"), None
    yield "zero-step", positive_unit.replace("continue(usize(0), divisor)", "continue(usize(0), usize(0))"), None
    yield "division-stutter-transfer", positive_unit.replace("continue(usize(0), divisor)", "continue(usize(0), cursor / usize(1))"), None

def run_native(name, generated, expected):
    output = root / f"{name}-observed.c"
    exe = root / f"native-{name}"
    pattern = (r"^(?P<indent> +)const size_t (?P<var>nl_local_\d+) = "
               r"nl_loop_value_\d+(?:_\d+)?;\n")
    monitored, sites = re.subn(
        pattern, lambda m: m[0] + f"{m['indent']}if ({m['var']} != {expected}) abort();\n",
        generated.decode(), count=1, flags=re.M
    )
    assert sites == 1, name
    output.write_text(monitored)
    command(["cc", "-std=c17", "-O2", "-Wall", "-Wextra", "-Werror", output, "-o", exe], check=True)
    command([exe], check=True)
    print(f"  named output matched and native observed {expected}")

def run_unit_probes():
    for name, content, expected in source_cases():
        file = input_file(name, content)
        for tag, build in [("adopted", adopted), ("repaired", private)]:
            compiler = build / "newlangc"
            check = command([compiler, "--check", file])
            emit = command([compiler, file])
            print(tag, name, f"CHECK={check.returncode} C17={emit.returncode}",
                  first_line(check if check.returncode else emit))
            if tag == "repaired" and expected is not None:
                assert check.returncode == emit.returncode == 0
                output = root / f"{name}-named.c"
                command([compiler, "--emit-c17-to", output, file], check=True)
                assert output.read_bytes() == emit.stdout
                run_native(name, emit.stdout, expected)

def main():
    print("initial private pin", original_head)
    print("repaired private pin", repaired_head)
    print("working HEAD", command(["git", "-C", source, "rev-parse", "HEAD", "HEAD^{tree}"],
                                  check=True).stdout.decode().strip().replace("\n", " "))
    build_and_run_fragment_probes()
    run_unit_probes()

if __name__ == "__main__":
    if len(sys.argv) == 1:
        main()
    else:
        with open(sys.argv[1], "w") as out, redirect_stdout(out):
            main()
