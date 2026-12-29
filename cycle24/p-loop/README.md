# 第24回 Track P · owner と独立したループ引数

公開 Compiler 基点 `a7d6f11abb83f458a0806242932b3217d4a47478`。規則の照合では、独立Copy counter、実rootのptr・Allocation・Domain、二つのownerの交換、入れ子、HeapArray、同じ二fieldの所有者、owner直和を個別に扱う。 [Mの七形](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8182374043) [助言原本](https://github.com/wakairo/NewLang_Evidence/tree/b0829ed92d057be86f8b97fb1a6b39606ec06e99/advisor-probes/compiler-a7d6f11a/shapes) [Mの照合ソース](https://github.com/wakairo/NewLang_Evidence/tree/86f7bfa8ee97b618144004af9b9f8d24230a648c/cycle24_m/probes)

## 固定したコードと検査

`c35f97be80899a39763c84f4c0f04fb77944805a` の最初のcounter版は、元のowner productを引数の実位置で追い、すべてのCopy slotの包含条件を確認した。`24602eeb4797a19b1467fbabb5557ffbe505ee2b` はその後の共通frame検査まで使う。移転した旧・新wrapperを共通 `ordinary_arm_post` に渡し、通常の型とfamily、外側の束縛・place/incarnation・scope・occurrence、実backing、終了済みの局所、後退辺の変更許可を確認する。rawの内容は `nl_raw_includes`、Break側は既存 `join_copy_changes`、Returnは元の退出検査を通る。再構築がある場合は厳密な値IDの一致用の経路を使わず、更新を照合する共通のframeへ進む。

`88e81fc33fabf67ae513e5c37f15ab851b813832` は、その共通経路に実ptr／Allocation／Domain の組を加えた。各到達辺で実ptrのplaceとincarnation、live rootのgoverning Domain、同じlive backingと実配置rangeを照合する。Copyのscalar欄は新しい値identityで反復を再検証する。旧wrapperを保管したまま別の実ownerを持込むケースは `P14-LOOP-CARRY`。counterとownerのscalar欄を独立に進めるとき、counterの狭い範囲から他方の未証明の加算は許可されない。両者を共存させる対照では同じ `i + 1` を明示する。

`c473e9a8f449b8f564d2ca5a0c715595b74abedb` は共通frameへ積む前のtuple試作。その結果も保持する。3つのtuple例で成功と先頭OOMを GCC 14.2／Clang 23 の O0/O2、通常および ASan/UBSan で実行し、48件。確保成功は `A1:1 F1`、先頭OOMは `N1:1`。counter版は2つの通常形とraw書込みの成功・OOMを同じ構成で32件。raw成功で `A1:4 F1`、OOMで `N1:4`。Breakの後に同じrawの byte 7 を観測し、書込みを取り除いた形は `P4-UNSPECIFIED-READ`。2周目のoverflowも両入口で拒否し、命名出力を保持した。

Compiler のPR公開と採用はCの判断。ここは比較と復元用の試作。

登録回帰付きの公開ref は `cycle24/p-loop-owner`、HEAD `7a11122e321a6ed8373ad5b79b982cbb5d1f960c`、tree `861bccd6e8197e08a99f7b7752fb24f8f2f7790d`。コード親 `88e81fc33fabf67ae513e5c37f15ab851b813832` の GCC 14.2 Release frontend-only CLI SHA-256 は `5874871793568170d1eb648048eb98d83af530b0caee7ba5737286a7c9fb61be`。固定した共通frame版でもnative 80件が通過。登録された正例3・負例3を含む重点5登録と、Clang23 ASan/UBSan の `owner_continue.py` が成功。初回登録負例の括弧誤記のログと、目的のDomain不一致に直した再実行を保存。助言39件で基線との差は右の2形の `P14-LOOP-CARRY` からの受理だけ。七形表は両入口の照合を示す。 [Compiler公開ref](https://github.com/wakairo/NewLang_Compiler/tree/cycle24/p-loop-owner)

`patches/counter-live-root.diff` は基線からコード親まで。`independent-counter.diff` は基線、`shared-backedge.diff` は `c35f97be`、`real-owner-before-shared.diff` は `c35f97be` へ適用する。`loop-trials.bundle` に、基線からの両コード履歴を保全した。登録試験は公開refから取得できる。

## owner直和の独立診断

基線の1ファイルへ6行を加えた `f97d7795069d89ea4c69d846b7fab79c85570527`（tree `c538b11d612ab5e4afbcb4f69d9248c922627db6`）。Copy用の反復slotで非Copy直和を抽象化しようとする箇所で `P14-LOOP-PRECISION` を返した。Mの所有者入り直和3形と自作1形では両入口の終了3と名前付き出力の保全を維持し、先頭診断だけ `P3-INTERNAL` から変わった。Copy直和のloop、loopを使わないowner直和、既存のowner-continueとordinary登録の2件は通過した。この診断は公開限定候補 `7a11122e` と別の試作。

`results/compiler-restore.tsv` は、別のHTTPS取得で公開refの完全SHAとtreeを確認し、bundleから両コード履歴を読み戻した記録。`inspect.py` は `python inspect.py <出力先> <newlangcの絶対パス>`。実行対照は `bash run-loop-native <公開基線のCompilerツリー> <Clangの絶対パス> <生成Cのディレクトリ> counter-break-raw-write:4 real-owner-copy-counter:1 copy-owner-copy:0`。基線の `tests/p2507/trace.c` で実際の確保・解放を追跡する。保存したCに同じ手順を適用できる。

診断の既存受理対照は、Copy直和を運ぶ非反復loop、loop外に置いたowner直和を通常loopの後で処理する形、loopを使わないMのowner直和。いずれも両入口0で生成Cが基線とバイト一致。有限でunitを返すMの `sum_param_unit_break` は基線から拒否され、この差分は診断だけを変えた。特殊なsource経路は `source_loop` がこの一般のslot予約より前に選ぶ。固定した助言39件でも判定・先頭診断の差は0。これらの観測の範囲で既存受理を確認した。

#2634 の公開refの台帳追記は `74f20dedfe5d509eaeb530d7e25834e04cced3ff`、tree `89b64c8cf0451df408c07c654a4be45fe4445ec4`。旧HEADからの差分は `ci/minimum/corpus.tsv` の6追加のみ。固定Releaseの通常C17入口で追跡3023件すべての終了と先頭診断が一致した。 [#2634](https://github.com/wakairo/NewLang_Compiler/pull/2634)
