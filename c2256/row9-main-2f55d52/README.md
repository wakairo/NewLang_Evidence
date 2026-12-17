# C auxiliary baseline for #2256 row 9

C auxiliary measurement on 2026-12-17 at 02:49 UTC. The locked R-2274-C source and oracle were restored verbatim from their public fenced-block bodies. Both matched the lock's UTF-8, LF, single final LF, byte counts, and SHA-256 before and after the checks. The old independent R result refers to candidate commit `eadac5f4232b552ec3d7c2c5d7dcbe206fff361b`, tree `d6e1918424c44a10d52465b791a91eb0d209f20b`. [Lock](https://github.com/wakairo/NewLang_Compiler/issues/2274#issuecomment-7718816409) · [Independent R result](https://github.com/wakairo/NewLang_Compiler/issues/2274#issuecomment-7726331028) · [Fixed row 9](https://github.com/wakairo/NewLang_Compiler/issues/2256#issuecomment-7732998449)

The compiler was fetched into a fresh checkout with detached main commit `2f55d52a77a15412ea9254783a0d17c20560482f`, tree `34f08858c1be3258941ff87b6ebe453b55ae77b8`. The checkout was clean after measurement. Frozen Pank Minus 0.8 is tag object `65f349c60ec815977f4953808b096ce7f8426409`, peeled commit `e634cdad8b9e307252f7b80fc28ae222804b8112`, tree `15cf170794215bfb7ad2887492594ccfb52c011d`. §§8.1, 8.4, 34.7 and 34.12 govern the divisor precondition and invalidation of facts after a write. [Protected main](https://github.com/wakairo/NewLang_Compiler/commit/2f55d52a77a15412ea9254783a0d17c20560482f) · [Frozen specification](https://github.com/wakairo/NewLang_Compiler/blob/e634cdad8b9e307252f7b80fc28ae222804b8112/docs/reference/NewLang_v0_spec.md) · [Project Compass](https://github.com/wakairo/NewLang_Compiler/blob/2f55d52a77a15412ea9254783a0d17c20560482f/docs/NewLang_Project_Compass.md)

Build used GCC 14.2.0 and CMake 3.31.10, target `newlangc`, Release, LLVM off and default contract checks. These commands ran from the measurement root and then from its evidence directory, respectively.

```sh
cmake -S compiler -B build -G 'Unix Makefiles' -DCMAKE_BUILD_TYPE=Release -DCMAKE_C_COMPILER=gcc -DNEWLANG_FRONTEND_ONLY=ON -DBUILD_TESTING=OFF
cmake --build build --parallel 2 --target newlangc
../build/newlangc --check r2274c.nl
../build/newlangc --check row9-field-update-only.nl
../build/newlangc --emit-c17-to original-output.after.c r2274c.nl
```

| Input and path | Exit | First diagnostic | Observation |
| --- | ---: | --- | --- |
| Original `--check` | 3 | Semantic `USIZE-DIVISION-ZERO` at 4:5–4:39 | The first rejection is at the separate-value call for the line 11 divisor. The line 21 diagnosis remained individually unobserved in the original. |
| C diagnostic derivative `--check` | 3 | Semantic `USIZE-DIVISION-ZERO` at 5:5–5:28 | This location is the `updated_value` call associated with the line 21 divisor. The oracle predicts the store at line 18 makes the copied current divisor zero. The first observed diagnostic is the divisor check. |
| Original named C17 output | 3 | Byte-identical to the original `--check` diagnostic | The pre-existing 47-byte sentinel survived byte for byte. |

The C derivative blanks only the line 4 call and retains source line numbers. It supplies an observation for the field-update path as a supplemental C case. The original's stopping point and the independent R record remain as stated above. Standard output was empty in all three invocations. Guest C17 publication, guest C compilation and native execution did not occur. The manifest covers the public evidence files in this directory.
