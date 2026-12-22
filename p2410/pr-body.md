## Scope

Implements the ordinary Copy IF/MATCH continuation and Return part of [#2410](https://github.com/wakairo/NewLang_Compiler/issues/2410) on protected main `a892bbded8399ab0087a992fce49a988185fdc71` (Minus 0.7). A completing MATCH edge supplies both its result package and the actual place it updated. The arm count and Copy type do not qualify an edge. A multi-edge Change still requires one common eligible Copy place and a closed caller frame. A known normal tag uses one incoming pair. An explicit Return retains its own value, target and post-world. An arm that completes normally can also contain a nested Return on another edge.

The checked graph seats one join receipt on its first custody edge, which may itself return. The ordinary C17 walk checks each real terminator and consumes the arm's entire sealed, ordered exit projection. It keeps the source/slot, checked node, owner/target, post-world, storage, scope, authority and result checks. IF's two syntactic arms, the legacy loop/loan/allocation profiles, and IfField's independent structural replay and anchor checks still apply to those paths. IfField now uses the same exit cursor. The prior sole-completing-arm replay continues to supply the parent-world package IDs.

Concrete sum/Option/fixed-Array scoped-ref signatures are separate. Direct operations passed locally. Ordinary helper extraction still stops at signature registration. The existing distinct queue items are #2394 (live loan before a separate allocation path), #2398 S02 (typed non-Copy grant/formal) and #2405 (three resources).

## Qualification

- Four unchanged inputs rejected at the old two-normal-arm precision gate now pass through exact CHECK evidence, C17 and native. The two-arm baseline already passed. The 11 committed positives include reversed arm order, u16 and four arms, a Copy product result, a unit join, mixed Return, a normal MATCH arm with two distinct nested Returns, MATCH inside IF, and a prior Return. Result, current, and sibling have distinct oracles. The observer checks the sealed owner and exit cursor, rejects a mismatched slot/cursor, and compares result/current facts against the same owned edge.
- GCC and Clang/UBSan strict C17 O0/O2 passed on the generated programs. Negative controls distinguish the finite common-place refusal, wrong mode and scope escape. stdout remains empty and named output is preserved. P's one-resource control still reaches `P5-SCOPE-OBLIGATION`.
- 40 distinct Release CTests passed after rebuilding four missing probe executables. Includes the P2175/P2177 and P990 gates, old IF/IfField and MATCH/native, P605/P634, and rollback/no-clobber. The existing mismatched-result controls are rule rejections. The Array-in-read-loan Change remains a confined-frame precision stop. The all-configuration regression sweep and compiler sanitizers are delegated to the natural hosted CI.
- Single Option result controls also reached native. A separate sequential Option composition still stops at closed caller-frame precision. Details, original inputs, old results and restore checks are in [P evidence](https://github.com/wakairo/NewLang_Evidence/tree/4e64d7c68c9951b3e0dfa931153da8f040f9eefc). Independent R evidence is tracked separately.

[P FIRST and source hashes](https://github.com/wakairo/NewLang_Compiler/issues/2410#issuecomment-7910223946)

Draft for C review.
