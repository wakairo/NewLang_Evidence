# P2397 V3 evidence

Draft #2400 V3 is `b6bfbeaa1456b70458025ad1f763afe592aa77a9`, tree `e6420788df455c5f96af4fea9badd2a8cd8f627e` on Pank Minus 0.7. Its parent is the V2 public head `1b7eebe093235c73bd424c3fe047bcbc2dba856a`. The protected base is `752265db8e59a3c141dfe39c3fd8da65a892dd62`. [Draft #2400](https://github.com/wakairo/NewLang_Compiler/pull/2400)

The first diagnostics and their P-authored sources are in `first/` and `inputs/`. The raw-live contrasts separate full grant parts from the intact package, and separate runtime Return from normal continuation. `r3-result.log` records the first local repair and the remaining C17 gate for closing the captured prefix on a normal edge. `c-public-measured.log` records the byte-pinned C public cases measured separately. The original independent R source and oracle remain with R. [C change request](https://github.com/wakairo/NewLang_Compiler/issues/2397#issuecomment-7899351899) · [C public cases](https://github.com/wakairo/NewLang_Evidence/tree/3aef9e4926e36b39b402f3a31d99bffeece8a5cf/c2400/v2) · [V2 P evidence](https://github.com/wakairo/NewLang_Evidence/tree/3ef6c6c3fb7fb06d235b0f658eab141c99fb7ea9)

The CI excerpts retain V2's Early ASan, Early UBSan, and Required GCC failure. The P1020 frozen negative still refuses a write through a read ref and preserves its output. Its current diagnostic is checked separately from the archived parser oracle. The first local ASan P990 attempt records the missing auxiliary OOM target and is separate from the measured rerun.

`repair.diff` compares V2 with V3. `candidate.diff` compares the protected base with V3. Both use full-index binary diff with external diff disabled. Validate the archive files using `SHA256SUMS`.
