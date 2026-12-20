# C review evidence for Compiler PR #2392 V1

Candidate `1c02adb354085be050945c25cfb93fe71d7040bc`, tree `2792bc0b2a5c84f9fb9edccac6fc811bf218a248`, parent and baseline `13cc385f52ca522dbfc1c892d2627346abc998b0`. C used separate GCC Release frontend-only builds, BUILD_TESTING=OFF, target newlangc.

`newlangc --contracts=check --check <source>` and `newlangc --contracts=check --emit-c17-to <output> <source>` were the usual CLI paths. Both block-read inputs passed CHECK on both revisions. On the baseline both emitted C and ran under strict GCC O0/O2. On V1 both stopped at C17 exit 4. The first-grant-in-if input passed CHECK and emitted C on both. Strict GCC O2 compiled baseline, but rejected the V1 output with a missing C type. C did not execute that V1 output. The split-cleanup example was stopped at CHECK on baseline and at C17 on V1. The same-type example passed on V1 with the derived link-time allocation probe at strict GCC O0/O2, including ordinary failure and distinct successful origins.

Candidate compiler SHA-256 `94f9a4882e89042ce1f1b9fd01cb9fc83646a51f9551cd757ed4d5e389aaeba3`. Baseline compiler SHA-256 `5d9b15b5ee3d53dea6afba6f1f9ddf1572460bd0ad8fadd49747eb91731c58fc`. This cohort contains public C review inputs and results only. [C disposition](https://github.com/wakairo/NewLang_Compiler/issues/2391#issuecomment-7887371934).
