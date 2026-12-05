## Scope

Support both declaration orders of the two independent local originals already selected by Draft17.46 §17.32.7. One closed ordinary `fn main() -> unit` has one literal `Array<Option<u8>,4>` and one whole-initialized two-`u8` destination, both before the existing read loan. The Some Copy can replace one actual destination child once. None yields the ordinary literal fallback and leaves both destination fields intact. Both post-loan Copies still identify the original destination.

Bind the two checked declarations to their retained source sites before validating the loan. The destination-first Array checkpoint covers that same destination binding, root and two fixed children, with exact coverage and the existing checked result/custody. Emit the originals in the written order. Existing Array-first generated C is byte-identical on the frozen control. Late initialization, the Array as replacement destination, and out-of-bounds indices remain rejected. The change is confined to this body shape and uses the existing source, checked-owned and C17 contracts.

## Evidence

On protected main `39e0c1324ac6527f94c5d94bf15ed8d8c8fc4a24`, the independent destination-first Some and None sources stopped at SOURCE with `ARRAY4-FORM-UNSUPPORTED` and empty stdout. The Array-first control passed. The explicitly deferred named `usize` nominal initializer is separately preserved; the typed literal works and its emitted C stayed byte-identical. [P2129 preflight and FIRST hashes](https://github.com/wakairo/NewLang_Compiler/issues/2129#issuecomment-7432858484)

- Independent controls passed CHECK, C17 and strict GCC/Clang native at O0 and O2. Some wrote retry 13→81 once and preserved mode 167. None reported fallback 29, performed zero writes and preserved retry 13 and mode 167.
- The regular p2058 suite replays the actual registered owned result and field identities. Both destination-first arms passed allocation-failure rollback, preservation and recovery (753 Some and 709 None wrapped failures each in the exercised sweep). Negative cases keep existing output identity and leave absent outputs uncreated.
- 22/22 each on GCC Release, Clang ASan/LSan and Clang UBSan. The selection includes P534/P541/P791, P2045/P2050/P2058, P2127 and the P634/P605 historical checks. Pinned clang-format and `git diff --check` passed.

Base and sole parent `39e0c1324ac6527f94c5d94bf15ed8d8c8fc4a24`. HEAD `fc3674df2cd7f926217de1843f5bed236ecf87af`, tree `ddb2c60ebc31caeccbb36ca7e4e2dfeba2654abf`. Full-index binary diff 18,455 bytes across 3 paths, SHA-256 `0e83114d3960603fbb0368a445cd804abc6122ca4356b0c93a6f5e0a3b11bb9c`. Natural PR CI and independent C review follow. [Issue #2129](https://github.com/wakairo/NewLang_Compiler/issues/2129)
