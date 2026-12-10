# Trial 9 ordinary Copy IF · P6 scope audit

Fixed main `ec18dc28ae091e325b02a24bcb035508ba17b39f` · Draft17.47  
Production checkpoint `e91fb4f890e3fb6b141e39d91f302072e00ca923` · qualification candidate `2668190e9f64c0dc0c68d5b743839bb6d2e6e665` · tree `04519c7c9b0eb56a7d0a6a7a874aec61ae4920dc`

## Evidence and emission

| ID | Implementation and compatibility |
| --- | --- |
| G1 | Borrow the actual IF arms with `nl_checked_if_parts`. For an ordinary sealed entry, validate each normal result with its fork world and each Return with the actual function target and exit state. Emit the selected source arm. A sole-normal replay remains evidence in the parent. |
| G2 | Preserve the checked control and field issuers. Retain their original result-world seal for an ordinary field operation inside an IF. Existing loop and recursive-input custody retain their original world rules. |
| G3 | Preserve exact checked actual order and each current lexical ref formal. A place, incarnation, scope and occurrence come from the original loan or formal. A selected write emits one assignment per checked replace. The emitted C keeps its actual old value, local scope and field position. |
| G4 | Remove the CHECK-only flag as a C17 admission barrier. The shared ordinary walk preflights supported operations. V0 uses its narrower tests to choose the existing byte-compatible formatting. |
| G5 | Both ordinary and compatible block formatting use `c17_emit_if_arms`. The compatible ternary and specialized byte representation remain for existing emitters. Ordinary runtime IF selection has one pair of lexical branches. |
| G6 | Ordinary lowering consumes the typed block, actual ordered operations, normal carrier and true exit. Member count and mutually distinct legitimate field targets have no additional ordinary admission condition. The existing provisional scalar-only validation remains in the absence of the complete result world. |
| G7 | Ordinary checked selections use the shared walk. The checked-node consumer remains available for its established H, independent scalar, and other old representations. |
| G8 | Validate the original arithmetic receipt in its actual nested IF lineage. Exact `usize != usize` and a typed literal numerator with a fixed nonzero divisor use the existing scalar and arithmetic rules per C. The specialized guard and other legacy scalar code remains. |
| G9 | Prepare and flush complete stdout C in a staging file. The named path retains its existing sibling temporary and rename. Actual file-size and allocator failures separately check prepublication, no-clobber and successful retry. |
| G10 | Use registered by-value layout and field projection, preserve the verified nominal identity, and check C target size, alignment and range. All supported product layouts retain the existing semantic field/resource bounds. |
| G11 | Historical P2175, P990 and P1020 oracle files remain intact. Ordinary IF uses 46 P and 46 R cases plus existing controls. Seven earlier coverage-only source refusals have explicit current native observations, while historical source hashes/expectations and true refusals remain. |

J1 and J2 use the fixed M and N paths for normal, mixed and Return effects across the local original and the checked caller's original. J3 includes twelve separate perturbations and nine pairwise rows. The perturbations cover naming, declaration position, initializer order, line trivia, ordinary statements, equivalent tail/Return, and other actual branch values. The R projection derives signatures and field indices before observing native data. The R files retain the exact original five blobs.

The earlier P1359/P1364 compatibility failure was in ordinary loop-bound field profiles. Restricting new world retention to the selected IF path reestablishes the original legacy C. The H+T/P990 rejection at 44:9–44:30 is checked against the same baseline stdout/stderr. The scalar standalone unit binding remains outside the retained-world path, preserving P878's output-free refusal. P1020 changes only the current expectation for the two legacy exact-one-Change coverage examples. It keeps the original verifier and true rejection observations.

## Project boundary

This checkpoint measures new compiler coverage and maintenance of source-issued evidence. Compass assigns Product GO and author/caller audit-locality evaluation separately. No corresponding field ABI or new proof publisher is added.

## Existing coverage and rejection examples

Release at the production checkpoint found 11 historical CTest mismatches
(1,474/1,485). Independent current observations re-ran 62 legacy inputs
against the adopted base and the current compiler. 35 of the old source or
C17 refusals now produce native C without changing their source. The two
parser projections replace the old parser-only `a!=b` refusal with an exact
operator span/kind check and retain rejection of separated punctuation. The
P1592 case exercises the same typed, fixed-divisor numerator as N27 and
observes the actual 22 and returned 9 from the old source.

For P2095, P2103, P2106, P508, P701, P728 and P817, the registered current run
uses explicit emitted values, actual Return and Change counts on the original
coverage inputs. Original runners still accept their historical invocation,
and the source hashes and historical oracles remain intact. P974 still checks
the named output after an invalid function world and a genuine successful
world. It uses the same charge input now covered in P817. Short-arm read-only
unit-gate instances in P2103/P2106 use an issued field world and keep the
selected normal continuation. The P2095 unit guard without an issued field
operation in either arm still stops in C17. The unsupported terminal blocks
and checked lifetime, source-type, underflow and no-clobber tests retain
their refusal cases. Previous successful fixed C output bytes are unaffected
by this test-only qualification commit.

A complete baseline-fixture C17 phase/byte sweep covered 1,996 tracked source
files containing a main declaration. All 939 previous C17 successes
retained identical C and phase. There were 54 old backend refusals with
current C17 success and 1 fixed-divisor typed-numerator SOURCE change.
The other 1,002 fixtures retained their phase (747 exit 3, 255 exit 4).
The full changed-status path list and per-file digests are in
`old-coverage/baseline-native-audit`. The first compatibility rerun found a
test-directory collision in P817. The cleanup/no-clobber directory is now
separate from native observation files and the same 11 affected tests pass.

The resource-bound check exercised all 16 members after both runtime
edges, with exact old/current values and one Change, under strict
GCC and Clang at O0/O2. At 17 members, base and candidate issued
the same P3-RESOURCE-LIMIT diagnostic, no stdout and no named
clobber. Forcing an incompatible aggregate packing was refused
by the existing nominal C layout assertions.
