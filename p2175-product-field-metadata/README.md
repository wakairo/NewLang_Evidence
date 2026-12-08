# P2175 registered Copy product field metadata

The fixed C continuation is issue comment 7511583655. P's original Gate 0
is comment 7511816127. P's first full build RED on e6ff545 is retained at
`raw/e6ff545/release-build.log`. The test-only follow-up 26b9af5 binds
the P718 and P722 probes to the actual terminal arm's existing receipt.

The first full runtime result on 26b9af5 was 1,477/1,478. P990's historic
branch row changed CHECK 3 to 0 while C17 refused before output. The input,
first diagnostic, output status, sentinel and full logs are retained under
`raw/26b9af5`. Issue comment 7512937961 distinguishes the measured boundary
from the historic oracle. Final commit c6c112c preserves the separately
selected H+T path using the already registered layout distinction and keeps
P990's input, historical expectations and neighboring refusals intact.
Issue comment 7513137869 records the measured correction.

The public base is 6d0e2d7fbe4780fad1889c5fc38d2f9204467dea. The prior
public pin is a3e81e04e6374aaeedb3f590cc5435bf0ceb44b9. The compiler HEAD
is c6c112c5c621bd755428e919b14dc98b1e5ff440, tree
69d6910372a1636dd0d64da091005df8b16194c9, sole parent
26b9af5b0b409e313c677c43a81f61b1c6fe5a13.

`raw/first` and `first` preserve the original P measurements. The
965-byte source has SHA-256
6125e92668ac3a9ed40e65f011eb5c06de9892ae2f12f0df6d78fab6b70df63f.
The preserved first CHECK returned 3 with P6-JOIN-PRECISION at
20:9–20:39. On the final HEAD the same input reaches CHECK 0.
The final observations for every arity from 1 to 17 are in
`raw/c6c112c/field-counts/results.json`. The 17-field input reaches the
pre-existing compiler registration resource limit.

The original R source and oracle are reachable in the pinned compiler
history. The archive records P's exact authorized replay, eight unchanged
generated-C outputs and 40 strict GCC/Clang compile/native pairs. The
prior public F/S rows, P's independent measurements, and later
independent F/R/CI judgments have separate identities.

## Exact local qualification

* GCC Release full SDK registry including both T991 sidecars. All 1,478 selected cases passed, with zero missing, skipped or duplicate entries.
* Clang ASan/LSan and UBSan each covered all 121 selected cases. The first suites each passed 120 and reported a missing dynamically invoked p990_oom executable for p990_new_native.integration. The runtime dependency was built from the same source pin. The unchanged compiler and the isolated retest account for 121/121 per sanitizer. First and retest JUnit files are separate.
* The original two explicit rollback sweeps passed in Release, ASan/LSan and UBSan. Each checked 2,713 registration and 1,756 CHECK allocation points for return-both-updates, and 4,207 registration and 2,859 CHECK points for mixed-return.
* The final checked field-count sweep, frozen gate replay, strict C17/native matrix, legacy P990 original controls, and whole-tree formatting all passed.
