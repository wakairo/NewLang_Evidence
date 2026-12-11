## Scope

Implements Draft17.48 §18.1d for the selected two-original unit. The common consume-out path uses the issued checked value and fresh destination for both `LiveTail` and `OneBacking`. It covers complete producer tail and Return, local rebinding, transparent one- and two-call relays, custody acceptance and pre-consume refusal, retained policy, and the terminal fork. The producer, terminal and allocation checks continue to verify their actual source and lifecycle obligations.

The fixed matrix includes allocation failure at either site, the original address and domain, head-link updates, one matching release per original, and rejection with output preservation. The source fence keeps one selected transport site per unit. General non-Copy products, different-package joins and the H+T composition have their own specification boundaries. [C FREEZE v1](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-7614574219) · [C RELEASE](https://github.com/wakairo/NewLang_Compiler/issues/2193#issuecomment-7615078854)

## Exact candidate

| Item | Value |
| --- | --- |
| Head | `ea8fb892fa32e081fdb44e9815cb2a3fb4e3c0fc` |
| Base and sole parent | `cc57ff45f4146e053180230037b723150ab3de4a` |
| Tree | `d5d9a04d283f858874eb04e29e2c5dd4c5b4fc58` |
| Full-index binary diff SHA-256 | `20de1a6a08dc6a4809377f3e0945754d85e20f233d5cac947c2d3b03a4082487` |
| Changed paths | 25 |

## Local evidence

- GCC 14 and Clang 23 strict C17 O0/O2 exercised 39 positive inputs in all three allocation worlds and seven rejection controls. A further 32 configurations per compiler at O2 varied transport site, policy, declaration and field order, and tail/Return.
- Entry coverage for the matrix and the additional configurations recorded zero visits to the six designated legacy transport entries. `consume_out` recorded 406 and 432 visits, with separate genuine `OneBacking` and `LiveTail` anchors.
- The 40 selected CTests passed with ASan/LSan and with UBSan. Compiler fail-at-N and staged C17 output checks covered both relay carriers. The full GCC Release run passed 1,479 of 1,486 tests on this head. One timeout and six prior-output directory collisions each passed an exact command replay. The release run and replay receipts cover all 1,486 registered tests.
- The local P733 proof refusal regression was repaired by including the actual producer entry, exit and return state in the existing seal. P11's original 8 MiB stack run and the P738 runtime observations pass on this candidate. Three previously unsupported P738 profiles now pass via the selected path. The frozen inputs and their first results remain in the issue evidence. [First P733 result](https://github.com/wakairo/NewLang_Compiler/issues/2193#issuecomment-7615653234) · [First Release result](https://github.com/wakairo/NewLang_Compiler/issues/2193#issuecomment-7616158553)

The original inputs, first nonpasses, route counters and final receipts were restored from the evidence archive and checked by file size and SHA-256. [Evidence archive](https://github.com/wakairo/NewLang_Evidence/tree/ce0d9d9240643970b141704d377b9bcff390a05a/trial11/p2193)

Ref #2193
