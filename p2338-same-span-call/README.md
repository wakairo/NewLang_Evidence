# Track P #2338 same span write or skip and copied extent OOM

This archive records P's controls for C request 7863323911. It contains
P-authored inputs and public coordination material. R's private inputs and
oracle remain with R. The preceding archive was restored and verified at
NewLang_Evidence commit 20a4e7687a48b5f84d64e2ecb921eb3dc87cbe1b.

The fixed tests and expectations are in first/ and first/oracles.json.
raw/original holds the first CLI outputs at 56d89e26; the two
raw/original-extent-*-fault.log files contain the initial OOM classification
failures. raw/final contains the corresponding measurements on the published
tree. Its C output and native outcomes are also tracked by raw/final-native.json.
The normal, address and undefined sanitizer summaries, 18 existing related
tests and the allocation failure results are in the corresponding raw logs.
Intermediate red logs preserve the initial named Copy failure and the
overbroad post-state attempt that changed an existing rejection diagnostic.

raw/local-pin.txt, the two full-index diffs, public commit/PR GET and natural
run/job GETs record the publication. raw/option-a.txt records the internal
P review. The natural Required jobs may continue after handoff.

After a fresh clone, run `python3 -B verify-evidence.py check .` in the member
directory and compare the manifest and three identity fields.
