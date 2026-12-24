# Ordinary CLI comparison with the legacy output suppressed

The fixed reference is `9a483d431f39f4a5675724f19b1f47f875be832e`. The private comparison is `be7bfd6de50f42b5490d6034b607d7ad92fff74a`. Both used GCC 14.2.0 Debug and LLVM 23.1.3. `compare.patch` shows the successful `src/main.c` fallback's output suppression. The emitted artifact is discarded after the existing verifier succeeds. The ordinary unsupported diagnostic is then returned for that reading. The CLI's established second reading remains available, so an accepted input can still emit ordinary C17. [C release](https://github.com/wakairo/NewLang_Compiler/issues/2469#issuecomment-8013584129)

| Tracked outcome | Rows |
| --- | ---: |
| Total | 2,399 |
| Expected refusal, CHECK only | 792 |
| CHECK changes | 0 |
| New C17 successes | 0 |
| C17 success lost, all `V1-BACKEND-UNSUPPORTED` | 35 |
| C17 success on both | 1,476 |
| Changed C17 among those successes | 12 |
| Retained C17 refusals | 96 |

Both compiler passes used the same source files. `tracked-pairs.tsv` records input and output hashes, both exits, first diagnostics, and elapsed nanoseconds. The executable order alternated by input. Median CHECK was 2.600 ms on the reference and 2.578 ms on the comparison. Median paired C17 was 4.874 and 4.797 ms while the other verification jobs ran. These are observed wall times under that workload.

The twelve inputs with changed C17 passed 216 paired native scenarios under strict GCC and Clang at O0 and O2. Each success and each individually failed allocation produced equal stdout and the same complete release sequence. `changed-native.tsv` has 432 individual executions across the pairs. The three original allocation and handoff fixtures and their ordinary source checks of the payload value `2` also passed 128 individual native executions. `migrated-native.tsv` includes the generated C hashes and separate host and optimization results.

The ordinary reading of the 35 lost inputs succeeds at CHECK for nine. Its existing C17 backend rejects all nine. The other 26 first reach `LOCAL-LOAN-PROFILE` (14), `ONEBACKING-TYPE-PROFILE` (8), `P13-JOIN-PRECISION` (3), and `P8-SIGNATURE-PRECISION` (1). A migration needs the existing checked lexical root and fixed-field conditions for the 14, preservation of the whole original allocation package for the eight, a correlated original-owner join for the three, and the actual scoped write and linked-result contract for the shared-tail writer. The nine already statically accepted need their existing loan and state evidence admitted by the ordinary C17 plan. The normal CLI CHECK remains available for all 35. See the row-level CHECK and C17 tables.

## Full registered comparison

Both variants use the same 1,710 registrations and the same GNU 14.2 Debug configuration with LLVM and Clang 23.1.3. The reference verified all 1,710 registrations. Its raw run passed 1,709, and the same fixed compiler passed the final registration after a leftover test-output directory was moved. The comparison completed all 1,710 with 1,680 passing and 30 failing in 2,250.17 seconds. `registrations.tsv` joins each comparison outcome to the verified reference by index and name.

| First failing registration requirement | Registrations |
| --- | ---: |
| C17 success for the registration's main source | 16 |
| C17 success for a separate positive control | 3 |
| Existing generated C or observer contract after successful C17 | 11 |
| Native value or release mismatch as the first failure | 0 |

Two independent controls depend on `node_initial_some` and the target-model control depends on `asymmetric.nl`. The three preserve CHECK and stop before their native assertions. The eleven representation failures include the five-root preamble and allocator spelling, the heap reloan observer, the two allocations' C representation, and the old owner receiver. They keep the established tests' original expectations.

The thirty registration rows and the thirty-five tracked inputs are different inventories. `registration-differences.tsv` identifies each failed test and the recorded first barrier. `tracked-changes.tsv` records the source-level shifts. The changed C17 on twelve tracked successes was exercised in 216 matching native pairs. Those observations cover stdout and every allocation and release, and the explicit payload assertions cover three of the migrated fixture families. The existing observer contracts remain independently measurable and are still required by their original tests.
