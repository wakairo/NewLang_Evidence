# Trial 19 cleanup inventory

Keep the launcher’s original logs, sources, and evidence. Review candidate regenerable outputs before designating them for inventory. The inventory accepts only explicit `build`, `output`, or `tmp` selections under one finished launcher run.

```sh
python3 cleanup-run.py --root "$RUN_PARENT" --run "$RUN_BASENAME" \
  --eligible build --eligible tmp
```

The command reports regular-file count, nested-directory count, and logical file bytes. These figures describe the selected contents. Filesystem accounting determines actual reclaimable capacity. The command requires an owned, private launcher run with first raw/status and preflight records. It rejects traversal, symlinks in selected subtrees, special files, hard-linked files, different owners, and different filesystems. Inventory is read-only. Cleanup of real runs remains manual under the project’s evidence retention policy.

## Synthetic apply check

```sh
python3 cleanup-run.py --root "$RUN_PARENT" --self-test --apply-synthetic
```

The self-test launches a new owned synthetic run. An explicit apply removes one empty, known synthetic file and its now-empty directory. The same invocation checks refusal of a candidate containing a sentinel and a candidate containing a symlink. It retains both refused candidates and verifies byte-for-byte preservation of the raw log, exit status, preflight record, generated synthetic source, and sentinel. Omit `--apply-synthetic` to exercise inventory and symlink refusal without deleting any synthetic files.

The initial Cloud test successfully inventoried four files, three nested directories, and 28 logical bytes. The sentinel and symlink cases were refused, only the empty clean probe was removed, and protected bytes were unchanged.

[Trial 19 issue](https://github.com/wakairo/NewLang_Compiler/issues/2231)
