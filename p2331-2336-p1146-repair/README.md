# Track P #2331 · Draft #2336 repair

The preceding fixed HEAD was 5915e51a57512a31d4cbb3f2697e4938e10445ce.
The revised Draft HEAD is 6aeb78c50726643851899bfe20043694ef757060, tree
2eba4da8c8500971529b681e650a85eb5b4bdca7. The adopted base stayed
ffce32deffb9ddb4936811066a4f63fa2e30f9c3.

The first development archive is
https://github.com/wakairo/NewLang_Evidence/tree/ef5cfe772481af78c2769c2a67ba4b03fee25dce/p2331-ordinary-integer-loops
The C release, subsequent direction and posted P ACTUAL are captured in raw/.
The four original GitHub job logs are decoded copies from the individual
log endpoints and are in raw/ci-first/. The candidate's original local RED,
the old main CLI outputs, current C17 and CHECK evidence, GCC and Clang
native traces, independent sibling, rollback and output preservation
observations are recorded separately.

The repair updates the current test projection for the formerly unsupported
clean input. The repository's original P1146 freeze, old runner, oracle,
sources and evidence are unchanged. The 31 fixed entries were verified.
The archive preserves the original sources, runner and oracle under frozen/
and records the other historical objects by their frozen manifest on the
unchanged commit. Current test results, test-only and cumulative diff,
fresh CI identities and commit relationships are in raw/.

Use `python3 -B verify-evidence.py check .` to check every restored member.
