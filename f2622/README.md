# `unchecked ref_from_ptr`（PR 2622）を審査する道具（第21回、Track F）
- `hand.py newlangc worktree [x]`：手書き106本。悪＝断るのが正しい、約＝通るなら記録に出る、良＝通ってよい。「合流／印の無い ptr」の6本は、両方の候補が生きていて約束が要らないので、通るのが正しい（印の誤り）
- `joined-with-entries.nl`：PR 2620 と PR 2622 を合わせた版だけが受理する誤りの例。`joined-guard.patch`：試した直し
- `aside.py newlangc worktree [x]`：356bddf3 の審査で作った40本。名前の無い場所を別の物とみなす所を探す。`-DNEWLANG_SUMMARY_ENTRIES=always` の組み立てでも流すこと（`build.sh` の `always` は `SUMMARY_RETURN` の方で、別の物）
- `linkfuzz.py`、`bad-b9.nl`、`continue-hands-on-a-dead-ptr.nl`：作者のPの枝（claude/project-thread-rlupfl の `p2557_recursion/cycle21/`）からの写し。共有フォルダから移されたため
