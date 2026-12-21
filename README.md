# P2397 V5 P2175 regression and qualification

Protected main is `752265db8e59a3c141dfe39c3fd8da65a892dd62`. The V4 failure belongs to commit `b72ceebe6e92f85e48e6891804369fb3d3441809` and synthetic merge `e4f032ead0af9e35b94da744f465a2c27967544c`. V5 is `b8524d99786a5951e4d8568405b91062f4815e0e`, tree `d3f3f37f5dafa74e05ee5281c4cf22cd1b5ed858`, whose sole parent is V4.

The V4 ASan executable is reconstructed using the V4 `semantic_check.c` object and the otherwise identical objects in the ASan build. The V3 probe uses its pinned `semantic_check.c` with the otherwise identical V4 semantic library. Neither replaces the original observations. The archive contains decoded GitHub Actions job logs from the six V4 failed jobs and the local first RED and post-fix measurements. The V4 independent reports stay on their original pin.

Two actual returns and the call result exist on V4. The closed IF's checked return summary and IfField view are missing. The V5 production change gives the existing checked field plan its original opportunity before proceeding to the ordinary function-exit fold. Existing IfField sealing, caller state and consumers are retained. P2175 tests and inputs are unchanged. See `first/observe-v3.log`, `first/observe-v4.log` and `first/observe-candidate.log` inside the measurements bundle.

- [C V4 CHANGES REQUIRED](https://github.com/wakairo/NewLang_Compiler/issues/2397#issuecomment-7901079727)
- [C ASan follow-up](https://github.com/wakairo/NewLang_Compiler/issues/2397#issuecomment-7901127847)
- [P V5 ACTUAL](https://github.com/wakairo/NewLang_Compiler/issues/2397#issuecomment-7901100066)
- [P V5 FIRST](https://github.com/wakairo/NewLang_Compiler/issues/2397#issuecomment-7901170813)
- [V4 archived evidence](https://github.com/wakairo/NewLang_Evidence/tree/24b2ead3dd112419d1cb490cdaa2f3e941716d51)

The selected regression list was rerun where local prerequisites or inode exhaustion blocked the first pass. The unchanged P1654 native checks were also executed with a temporary output wrapper that archived each passing case before reclaiming its generated files. The source inputs, compiler invocations and assertions were those of the registered test. The first resource failures and retries are separately logged.
