# P #2324 ordinary nominal closed sums

`first/` contains the 22 P inputs and oracle frozen before editing.
`raw/first/` contains the original checks, exit codes, stdout/stderr and
named artifact observations on main 86776fac35ad32b7fcdbdee46398dcd1dd10ad19.
`raw/checkpoint-type/` and `raw/checkpoint-common/` are intermediate observations.
The original p6 parser expectation and its first qualification RED remain in raw.
The Option all-Return and the 2/16-variant return cases preserve the first backend
NONPASS before removal of duplicate replay exits.

The qualified Draft #2326 candidate is 122f265a850cf883894675358c8f54670b0faa28
with tree 3c8d83a7af1d44a5e9dec634eb0be877601e494a. The first committed
qualification found a probe resetting its context incorrectly after a destruction.
The probe-only follow-up uses a fresh owner. The captured LSan output on that
old probe's failed assertion is separate from the final clean sanitizer results.
Normal 52/52, ASan/LSan 9/9, UBSan 3/3 and the strict Clang reference runner
are local checks. Large Required matrices run on hosted CI. The source-level
Array proxy still stops at ARRAY4-FORM-UNSUPPORTED on both pins. No independent
R source, raw or oracle is in this archive.

`raw/public-identity.json` binds the branch, actual base, HEAD, tree, parents,
synthetic merge object and initial natural CI run/job IDs.
`raw/final.diff` uses git diff --binary --full-index against the fixed main.
Use `python3 -B verify-evidence.py check .` in this directory to read and
validate the full restored set. Test code and final source are also in the
compiler PR's pinned commit.
