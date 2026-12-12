# Trial 12 independent FIRST

Author: Track R, independent Codex agent delegated by Coordination. Release:
https://github.com/wakairo/NewLang_Compiler/issues/2200#issuecomment-7637911219

The public compiler baseline is b0713e4c8b6221be5ecccfed9f8f73c5bb3908a7,
tree 7d201a525b414bdecb30c131388ac7cb06befc96. Its CURRENT_SPEC selects
Draft 17.48. The only proposed source authority here is Draft 17.49 §18.1e,
commit 977d5f7b3b6cfcf84e2feb551364af017a19e379, tree
c06ea82ae63f3074927810e22e0f8876a45b3a5d, blob
37c4532793647b7c6567bb2d1c17bd9e35be2e46, with sole parent the baseline.
Source spelling and the existing typed and LiveTail paths follow the released
Draft's §§3.2, 16.1, 18.1a–e, 19.1 and 27.4/27.9. The normal CLI contract,
public owned observation API, and Process §7 are the other published inputs.
No prototype or producer evidence was inspected. No compiler ran.

## Symbols and predictions

A and B denote the independently issued original BackingRegion/Allocation/full
Storage packages from the first and second source sites. For typed occupancy,
O_X is the root/incarnation on X and D_X the corresponding actual governing
domain started by the receiver. Allocation order alone does not prove authority.
A native observation of a live pointer maps to a run-local ordinal, while the
source-owned proof must establish the corresponding original and full range
for each actual world.

Positive parser/source eligibility, CHECK exit zero and no output, genuine
source-issued owned proof, regular CLI C17 emission, warning-clean strict C17,
and native agreement are required target outcomes. Only eligibility and
semantic predictions follow from the Draft. Owned, C17 and native are execution
predictions pending the exact prototype release. A positive parser/CHECK
refusal, unsupported lowering, missing owned validation, or wrong native trace
is recorded at its actual layer.

Each bool sibling sets a distinct source literal in the ordinary zero-argument
entry. For helper rows the actual evaluated Copy boolean is passed explicitly;
the helper body is identical in the two siblings. A and B start outside any
typed occupancy. 'Entry A / B' below means both allocation sites succeeded.
Typed C observation for these rows reads the actual committed link under the
selected root's scoped read loan, with active link variant None and no payload
read. Distinct source-initialized data bytes 37 and 211 are a passive physical
control while the original is live. The byte cannot substitute for identity.

| Row | Bound true and false files | World and order when both Some |
| --- | --- | --- |
| N2-raw | n2-raw-{true,false}.nl | True: raw-release B, normal IF gets original A, receiver raw-releases A. False: raw-release A, normal IF gets original B, receiver raw-releases B. A and B outer binders both Consumed on both normal edges. Two real incoming worlds, each source placement ends and feeds a fresh result. No typed root/domain begins. |
| N2-typed | n2-typed-{true,false}.nl | True: helper raw-releases B and its normal IF/result/return-to-caller carry A. False: raw-release A and the analogous normal route carries B. Actual receiver uses its matching into_slot, new D_X, initialize, current link read under D_X, then EndRoot, erase, finalize and full release of X. Payload bytes respectively 37 and 211. |
| R1-then | r1-then-{true,false}.nl | True: raw-release B, actual Return of A bypasses IF-result and helper continuation. False: raw-release A, sole normal IF result is B, subsequent Copy observation 83 and whole rebind happen, then normal function completion returns B. Typed receiver observes and fully releases the selected original as in N2-typed. |
| R1-else | r1-else-{true,false}.nl | True: raw-release B, sole normal IF result is A, subsequent Copy observation 147 and whole rebind happen, then normal function completion returns A. False: raw-release A, actual Return of B bypasses IF-result and helper continuation. Typed receiver observes and fully releases the selected original as in N2-typed. |
| R0 | r0-{true,false}.nl | True/false raw-release B/A respectively and terminate with actual Return of A/B to the caller. Zero normal IF edges, no result/post-state/world/continuation for the IF, and two exit-to-call relations. No implicit unit or extra consume. Typed receiver observes and fully releases its actual selection. |
| LT-same | lt-same-{true,false}.nl | Both bools: A starts as typed head with datum 59, B as typed tail with datum 167. Real head link Change None to Some(B); actual committed Some(B) reloan through D_B; producer Changes that link to None and returns the still-live original B package. The head loan closes before IF, both normal edges consume the same packet, create a fresh IF result, and keep B's O/R/A/D. The terminal consumes through matching B's D_B, ends and releases B first, then the caller ends and releases A under D_A. Producer performs zero frees. |
| SHAPE | shape-{true,false}.nl | N2-typed plus one fresh whole rebind in actual caller prior to destructure; the consumed old caller placement is distinct from the fresh receiver. The same selected original, committed link, 37/211, effects/release order and exit are expected; subsequent syntax does not qualify the callee or IF evidence. |

FAIL-ALLOC is applied to those same frozen positive units, with each bool
in both-Some, first-None and second-None execution as applicable. For first
None, exactly the first attempt, no grants or frees, and no selection or typed
activity. For second None, A is the sole issued grant and is fully released
once. It is still raw in the OneBacking units. For the independent preexisting
LiveTail path A was intentionally initialized before the second attempt, so it
has only its existing typed cleanup; no producer/IF/terminal call. With both
Some, exactly two grants and one full release of each as specified above.
Nothing reads or compares released C pointers, and every unit has unit normal
completion in each supported allocation world. Raw, typed and LiveTail are
separate sibling controls.

For known calls independently validate symbolic formal packages and relative
requirements, then correlate actual arguments, edge, consumes, source and new
result placement, original grant/backing, exact package and caller-visible
state on each actual call. No symbolic value or locally equal ID licenses a
different target or world. Within R1 the Copy continuation matters in
source/owned/target control, no guaranteed stand-alone physical instruction.
Record whether the source-to-target mapping gives a native observation point.
An optimized-away local is no native witness of its own existence.

## Static negative predictions

Run CHECK only for these source negatives once authorized. Predict the first
specified type/availability/proof failure below, with semantic CLI exit 3 and
no C bytes. Do not lower or execute a negative even if it is incorrectly
accepted. If lexical/source admission stops it earlier, record that observed
first layer and classify the intended rule as untested by that execution.

| File | Expected first rule after ordinary source registration |
| --- | --- |
| neg-join-availability.nl | Normal IF availability join: only then consumes left by full raw release, both normals yield right, outer left disagrees. |
| neg-exit-normal-available.nl | Normal function-exit responsibility check: both normal arms yield right and both retain left. Agreement at join does not discharge left. |
| neg-exit-return-available.nl | Then function-exit responsibility check: an actual Return transfers left and leaves right Available. The false path cleans up correctly. |
| neg-exit-consumed.nl | Then Return operand value-use: left was already Consumed by its fresh ordinary local receiving the package. Return is not a second transfer. |
| neg-exit-scope.nl | Scope/loan exit compatibility: the actual ref into the selected typed root carries the closed read-loan dependency, before later committed-field use may be certified. |
| neg-raw-cross-origin.nl | Raw deallocation applicability: actual Allocation of A and full raw Storage of B have different source-issued originals. Two real grants do not establish a match. |
| neg-raw-no-full-claim.nl | Deallocate full-raw operand at semantic CHECK: earlier A release is valid, B's vacant typed slot is not B's full raw Storage. A slot cannot be relabeled to pass this primitive. |
| evidence-output-check-negative.nl | Ordinary IF input type check: u8 is not the required bool. No output destination or stdout publication on this semantic refusal. |

## Publication, fault and native evidence

Use the normal CLI in separate read-only CHECK and emission invocations on
eligible positive source; compare source bytes to this manifest before each.
For successful emission preserve source, exact compiler identity, bytes and SHA
of output and actual diagnostics before strict C17/native. The checked/owned
test path must start from genuine source-issued evidence; no mutable observer,
artifact edits, synthetic capability or fallback certificate. Read-only
source, node, IF-arm and match-arm accessors are observations of a specific
artifact; qualifying validation must exist for the actual evidence and path.
Evidence tests must verify both normal arms where present, distinct actual
Return targets as asserted above, matching source spans, payload and full
backing, and actual active result and world. An observer cannot reinterpret a
normal edge or a separate borrowed artifact as satisfying these checks.

For output refusal the public `--emit-c17-to` path must preserve prior bytes
in an existing sentinel and must not create a fresh absent destination. Do an
independent stdout invocation and require zero published C bytes. Keep actual
diagnostic and exit separate for each sink. Missing edge/result/target evidence
must fail closed before output. Fault-induced registration or lowering failure
must leave no partial registration or output and a fresh valid run must be
clean. Distinguish intentional allocation None inside a guest from tool-resource
failure during compile/lowering. If the public entry does not expose the
relevant fault seam, check only the exposed observation and record the internal
case with its expected layer as NOT ACCESSIBLE / NOT RUN. Do not mint, mutate
or replay a private internal candidate.

For native observation use only a demonstrably original allocation/free seam.
Guest success calls go through the real allocator. For failure worlds the
seam returns null on the selected guest attempt and does not fabricate a
success, alter caller data, repair authority, open a loan, or change source.
Identify each live grant by its successful site ordinal before release. Keep
trace ordinals, current live values and release events only, and retire any
pointer bookkeeping before returning from release. Never dereference, compare
or otherwise evaluate a C pointer whose allocation ended. For typed checks
observe the actual selected root and field during the genuine initialization
and committed scoped read, before EndRoot. Derive the underlying value from
actual live generated behavior using a read-only observation point. Compare
owned/source/target provenance independently of numeric C addresses.
Observations that cannot be made non-invasively through the emitted target
remain unobserved. A successful program exit or scalar alone is insufficient.
Use strict C17 and evidence from actual GCC and Clang lanes when separately
authorized and available. No execution, binaries, native traces or maintained
output exists for FIRST.

G10/G11 are separate frozen replay suites with historical attribution. This
release identifies the accepted categories but supplies no exact replay bytes
or historical oracle artifact. Record them as waiting for their independent
fixed replay inputs and exact-head execution release. G10's Copy M/N/J, IF-S
and bare-Q outcomes and G11's producer and relay/fork/retained/custody worlds
will be compared to their own accepted oracles, not inferred from these cases.
Historical unsupported/negative results and earlier non-evidentiary C remain
history. Do not align with producer-private fixtures.
