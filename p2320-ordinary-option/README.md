# P2320 ordinary concrete Option values

P's inputs were frozen before production edits. `first/` is the fixed
P source and oracle set. `raw/first-main/` contains stdout, stderr and
named output checks on the unmodified base `8e47a55bd2d4e5b4cd5a45f67a2b19e3a112f1f7`.
The P791 originals and historic expectations are in `P791/` and have not
changed. No independent R source, oracle or private raw is included.

The candidate and its local verification use `14c4762792d0c78e886a4a8e921a500a3ee44a3c`
on Draft #2322. The candidate-first phase logs identify CHECK/emission
observations before the final test harness. The final normal logs cover
33 tests, including P791, P534/P541, Array4 read/update, scalar Result and
integer guards, prior direct calls and scoped refs, and historical hashes.
`asan-focused.log` covers 6 ASan/LSan tests. `ubsan-focused.log` covers
the selected Option test. Strict GCC and Clang C17 O0/O2 tests include
native traces of the runtime tag, active payload, Copy and evaluation count.
The complete LLVM and Required CI matrix is hosted. CI JSON is an
observation of the natural pull_request runs, not a completion claim.

`raw/negative-registration.txt` records public registration rollback for
all 10 frozen negatives. `raw/unchanged-carriers.txt` records byte identity
of the emitted C for P2204's four Result files and P791's two Array4 positives.
`raw/PR.json`, `commit.json`, `synthetic.json` and `final.diff` bind the
archive to the Draft HEAD, actual base, tree and parent order.

Check every archived member with `python3 -B verify-evidence.py check .`.
