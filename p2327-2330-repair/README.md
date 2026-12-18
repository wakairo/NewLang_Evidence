# Track P repair for Draft #2330

The previous Draft HEAD is b1632d75abcf9376c0aa432e6955d921834d91f3.
The independently restored original qualification remains at
https://github.com/wakairo/NewLang_Evidence/tree/9d53f1664396397e766a400aa2694a0a5a47360f/p2327-copy-sum-reading

The fixed repair inputs and oracles are in first/. Original source-phase
observations are in raw/first/ and the original owned fixed-field witness is
raw/fixed-place.first.stdout. The direct-main sibling preserves the observed
diagnostic change from the tag (line 12) to the actual store (line 18).
The initial and repaired payload-place generated C bytes agree. Owned
evidence distinguishes the original recreated fixed descendants from the
same descendants through replace/store on the repaired compiler. The whole
same-tag replacement starts a new payload occurrence and fixed subtree.

The final Draft HEAD 743c41eba44f1dc45b9ca70bce8ca9b0ef6e2601 passed normal
82/82, ASan/LSan 12/12, UBSan 12/12 and strict native GCC/Clang O0/O2.
Selection inventories, old and new CI identities, exact repair and combined
full-index diffs, failure rollback, and named-output evidence are in raw/.
This is Track P's source and measurement archive. Use
`python3 -B verify-evidence.py check .` to verify all restored members.
