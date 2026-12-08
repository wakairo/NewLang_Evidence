# P2175 ordinary scalar replay on both Return exits

The P6 repair follows Draft17.47 and the fixed Trial 8 CHECK contract. [C release](https://github.com/wakairo/NewLang_Compiler/issues/2175#issuecomment-7516757259) · [P first observation](https://github.com/wakairo/NewLang_Compiler/issues/2175#issuecomment-7516966863)

## Original observation at `47c6bcca6602a079ff34966389b02ed26d16be14`

The 901-byte `first/original.nl` matches the public all-Return unit control. Its SHA-256 is `6ac69a9488772257afad27b093026ca5f8b7ec320efe960e785d8274cbc0a167`. The 930-byte `first/comparison.nl` adds one pure comparison in the else arm and has SHA-256 `5c27e2eacccf3a73faecf99e4eb041a543ac2395b7c5756a408c829a2b9e1dd7`. CLI CHECK exited 0 with empty streams for both. The public getters issued genuine views at both actual helper calls. The original validated `0,0`, and the comparison validated `3,3`. Both arms still reported a unit Return and one Change apiece. The mixed 893-byte and 922-byte controls both validated `0,0`. Original commands, unmodified streams, statuses, source hashes, comparison patch and named-output receipts are in `raw/first/`. The original compiler is also retained there at its measured hash. C's independent observer used a different stdout format and is recorded separately in the release.

The combined all-Return arithmetic/comparison fixture at SHA-256 `87111f45b8f23d7cc05f2c0c9b7b02786441b9883ae55fdcf001ebbde43f474a` independently returned CLI CHECK 0 and validator `3,3` on the same predecessor. Its initial bytes and raw are in `raw/family-first/`.

## Repair and observations at `51441b5f079e03ca416241c0f9b9ad171695419b`

The common scalar walker uses the issued Return-bearing proof, its authenticated caller formal and the ordinary product layout to decide eligibility. Both exit shapes use the existing exact operand order, arithmetic receipts, comparison truth, world, Return target, Change and post-state validation. The historical no-layout H+T/P990, legacy unit and two-normal C17 profiles retain their existing gates.

Both actual helper calls now validate `0,0` for the exact comparison and the combined fixture. The original and both mixed controls remain byte-identical at the P observer. Substituting only the status in the baseline comparison and combined observer outputs gives an exact match to the repair. The combined fixture checks both Return-package values, each single Change on the original and unchanged sibling state. The auxiliary operand observer verifies each division, remainder and comparison against both actual arms' own world. Both arms retain Unknown for the joined input. The known input has quotient/remainder/comparison `5/3/false` and `4/3/true` in arm order.

Each exit profile had 11 CHECK-accepted scalar variants and 12 frontend refusals in the paired audit. The all-Return variants transition `3,3` to `0,0` and the mixed variants remain `0,0`. A separate control returns a Bool comparison directly from both arms. It preserves CLI CHECK 0 and transitions `3,3` to `0,0` at its two actual calls. All 12 refusals retain diagnostics per profile. These include zero divisors, overflow/underflow, mixed operand types, and earlier source boundaries for compound expressions and conversion. Exact nominal layout probes accept field counts 1–16 in both profiles. The existing registration budget rejects count 17.

The 12 paired output-controls inputs preserve diagnostics and empty stdout across stdout emit, an existing output and an absent destination. The named sentinel retains its bytes, inode, size, mode, mtime and ctime. The wider new CHECK forms continue to refuse C17 before output under the fixed contract. Eight prior generated C outputs match byte-for-byte. The strict GCC/Clang O0/O2 matrix passes 40 compile/native pairs. Exact legacy P990 stays CHECK 3 with `P6-JOIN-PRECISION` at `44:9–44:30` with identical stderr. Both P990 positives pass, and the original frozen R runner passes on the repair.

The candidate tree is `0cfc15969f3c491e1002772e8f320ce5102321c0` and its sole parent is `47c6bcca6602a079ff34966389b02ed26d16be14`. The parent diff covers 6 paths and 11,847 bytes. Binary full-index SHA-256 is `40a40ca8a2b6cfc9e4c3dd53c200040b7d2de4cbc9bc38670d08ba0c07c9c78c`. The 64-path base diff against `6d0e2d7fbe4780fad1889c5fc38d2f9204467dea` covers 293,820 bytes with SHA-256 `2be08d0cfd385990410e5ea7600fc6001ab4066c9b44b52256a7ebaa82b15d51`.

## Complete local qualification

The CMake dependency and CTest selection audit records 6 paths, 2 direct build targets, 351 transitive build targets, 1461 CTests with affected executable arguments, all 1481 normal and 124 selected sanitizer CTests

- Release with both T991 sidecars passed 1,481/1,481. Total Test time (real) = 945.75 sec
- ASan/LSan passed 124/124. Total Test time (real) = 1078.26 sec
- UBSan passed 124/124. Total Test time (real) = 454.31 sec
- The added scalar rollback, P605/P634 history and native tests, P990 negatives, and frozen R and no-clobber checks passed on the registered selections.
- The two supplemental prior-source allocation sweeps passed in Release, ASan/LSan and UBSan. Whole-tree pinned clang-format passed.

The local sanitizer selection excludes CTests outside the 124 registered names in `sanitizer-tests.txt`. The whole normal registry includes those other tests. Hosted CI is a separate observation.
