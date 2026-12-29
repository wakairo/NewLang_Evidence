# 第23回 所有者入り積を組み直す `continue`

私有候補 `9cc52509475185167dea8986523363d4924ee494`、tree `becd11029dbb03d1d0332a0e72ff0540a72af6a4`、親 `ec0fd296e54facaf55a935917cab30123d6b3306`。Cの採用審査に渡した。通常LLVM Debug全件の結果はこの記録に未収録。Releaseバイナリ、差分、私有復元bundleの各SHA-256を保存した。原本の出典。 [第22回の固定原本](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8171509598)

単一の非入れ子ループで、元の `LifetimeDomain` 実値1つと普通のスカラーCopyフィールドからなる積を扱う。各継続辺では旧積の終了と同じDomainの唯一の移転、外側place・scope・backingの保持を照合する。再検査はDomainの実値IDを保ち、Copyフィールドは新しい値IDで未知から検査する。通常退出では全Breakが同じDomainを運ぶことを確かめ、Copyフィールドだけを合流させてDomainを新しい積へ移す。別Domain、以前の値の二重消費、未処理Domainを残す退出、型境界外の所有者構成は既存の拒否と照合した。

12入力で基線は1受理・11拒否、候補は3受理・9拒否、両版ともCHECKとC17が一致した。拒否20回で名前付き出力を保持した。GCC 14.2とClang 23.1.3の厳格C17 O0/O2と両ASan+UBSanを実行し、候補18/18と基線6/6が成功した。候補の追加CTestは2受理・5拒否を固定する。焦点6件は初回に `p2227_observe` 未ビルドで2件が起動不能、そのまま保存した。観測targetを組んで同じ6件が全件成功した。

初期試作では第2周の初めが `usize` 最大になる例の無防備な `+1` がCHECK/C17で受理された。普通のscalar loopとCopy積loopの同形は既存版から `USIZE-ADDITION-PRECISION`。`initial-rejection-gap/` に当時の生成Cと、第2回の本体検査に `[1, usize最大]` が渡った計装を保存した。Copyメンバーの値IDを新しくした固定版は同じ例をCHECK/C17で `USIZE-ADDITION-PRECISION` として拒否し、正例2形は実行まで成功した。

`exercise.py` は固定入力の先頭診断、生成C、名前付き出力の保全、ネイティブ終了を `fixed-matrix/status.json` と個票へ記録する。引数は基線 `newlangc`、候補 `newlangc`、GCC、Clang、入力ディレクトリ、新規出力ディレクトリの順。恒久試験の `p2557_owner_continue.integration` は同じ正負7入力を通常経路で検査する。

公開基点を新規リポジトリへ取得し、私有bundleから候補のコミット、親、treeを復元した。差分は `--binary --full-index` で両リポジトリのSHA-256が一致した。通常の短いblob IDを含む差分SHAの違いと復元結果は `owner-bundle-restore.txt` に記録した。
