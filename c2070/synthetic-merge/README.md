# C archive of the historical PR #2070 merge snapshot

The original Git commit payload was recovered from a completed C review checkout. The public Compiler Git API returned the same commit, tree and ordered parents, but the snapshot is not an ancestor of current main and no advertised ref specified it during cleanup. This is a historical merge snapshot, with no new compiler run or adopted result.

- Source repository: https://github.com/wakairo/NewLang_Compiler
- PR: https://github.com/wakairo/NewLang_Compiler/pull/2070
- Snapshot commit: cd7d2419734706f7347865e62b9b97ac4e3f71d9
- Tree: debe5077ecc2250ff9ee3a1700b4f6232176d439, also reachable from the second parent below
- Ordered parents: 02914b756fcf110e1930e21af877d98e868c41fc, a75ea839aef2160ac58ad8e2cc36bce29e69fb0a
- `commit.raw` is the original Git commit payload. It includes the signature and can be verified with `git hash-object -t commit commit.raw`. GitHub returned the same author/committer metadata and reported the signature valid.
- To recover the object with its graph in a Compiler repository, retrieve the two parent commits from public Compiler history, then run `git hash-object -t commit -w commit.raw` and verify the resulting commit, tree and ordered parents. The original payload is not normalized or regenerated.
