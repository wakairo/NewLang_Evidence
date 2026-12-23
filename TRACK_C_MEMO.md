# Track C（Coordination）メモ

Cの判断に効く教訓と、引き継ぎに要る現在地を書く。規則の正本は [Development Process](https://github.com/wakairo/NewLang_Compiler/blob/103c058dc362e74732f79d1f86017387973bcdb5/docs/NewLang_Project_Development_Process.md)、裁定の正本は [#2136](https://github.com/wakairo/NewLang_Compiler/issues/2136)。食い違えば正本に従う。**独立Rは、このメモと他のTrackのメモを読まない。**

## 現在地（2026-12-23）

- main は [`103c058d`](https://github.com/wakairo/NewLang_Compiler/commit/103c058dc362e74732f79d1f86017387973bcdb5)（[#2461](https://github.com/wakairo/NewLang_Compiler/pull/2461)、必須CIの切替え）。言語実装は `0702ea79`（[#2460](https://github.com/wakairo/NewLang_Compiler/pull/2460)）のまま。
- `103c058d` のFullは必須8件・全16 jobが成功（attempt 1）。経過36分15秒、合計runner時間4時間42分21秒。[Tの確認](https://github.com/wakairo/NewLang_Compiler/issues/2453#issuecomment-8009135703)。
- 第7回は [Cの開始裁定](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8008776421) で着手。モデル切替えに合わせた停止と P の STOP ACK を経て、[2026-12-23 21:24 UTCに再開](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8009432770)。P は #2463 の全件回帰と #2468 の private 作業を継続。第6回までの指標は [#2256](https://github.com/wakairo/NewLang_Compiler/issues/2256#issuecomment-7993781091)。
- [第7回の提言](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8007929420) は採用済み。P #2463（通常関数）、M #2464（仕様照合）、B #2465（助言・既知集合）、独立R #2466、独立F #2467、P #2468（#2416）で追跡する。
- 独立 R #2466 は [8入力と期待値の FIRST 固定](https://github.com/wakairo/NewLang_Compiler/issues/2466#issuecomment-8009229141) を確認し、[固定 main の基線計測](https://github.com/wakairo/NewLang_Compiler/issues/2466#issuecomment-8009434767) を依頼済み。候補の完全SHAは公開後にR/Fへ指定する。
- #2463 の私有候補 `a6643eb0500a2d402ff3f81be505113a4e4d91d7`（tree `4466290ebb5cf6bb2ec730df85274b489505a2ed`）は、元の通常関数形・中間関数・Domain/Allocation の値移転を検証中。先行候補 `6f7b1be` の全件回帰で p1863 と p2412 の旧試験との差を保存。修復候補では両関連試験と p2463 の ASan 2登録が通過し、最終の全件回帰は進行中。ASan 追跡コーパスで p1517 の拒否診断が変わったため、期待を確定してから公開する。
- 独立 R は [固定 main の8件を計測済み](https://github.com/wakairo/NewLang_Compiler/issues/2466#issuecomment-8009899146)。受理期待6件は CHECK 止まり、拒否期待2件は目的診断未到達。F は [固定基線での不変条件](https://github.com/wakairo/NewLang_Compiler/issues/2467#issuecomment-8009519753) を整理済み。公開候補を両者に次に指定する。
- B の [再構築4,000行の基線](https://github.com/wakairo/NewLang_Evidence/tree/82866f5257be505ab76801de422431f0ab9525e6/archive/cycle7/b-join-baseline) は別 clone から復元照合済み。旧 C 集計との40件の差は未解決。実装の段階C単位1は [#2469](https://github.com/wakairo/NewLang_Compiler/issues/2469)。
- 必須CIの宿題：次の「`.github/` を変えない普通のPR」で、必須側の所要時間を測り、[#2453](https://github.com/wakairo/NewLang_Compiler/issues/2453) に書く。試行は6構成で5分26秒だった。

## オーナーの決定（変えるときはオーナーに戻す）

- Process の条件を満たす通常の実装PRは、Cが都度の確認なしにmergeしてよい。意味論、方針、大きな投資の判断は戻す。
- PRの必須CIは「必要十分の最小」、mainはFull。最小は目標で、証明は要らない。「十分は完璧ではない」。成熟は実際のサイクルで行う。
- サポートするGCCは14.2以降。生成Cに回避策を入れず、版を定める。
- PRがそろったら、1つずつではなく統合版を先に用意して1回でmergeする。
- 合格条件は、数や形ではなく、同じ意味の書き方で結果が同じになること（同値関係）で書く。
- 保全が要るファイルは NewLang_Evidence へ移し、GitHubから復元できる不要なファイルは消す。後回しにしない。

## 1〜6回目のサイクルから（2026-12-22〜23）

### 到達は独立Rの数字で言う

5回目の段階Aで、Cの例では57/65が通り、独立Rでは5/18だった。同じ版でも、作った人が違うと易しさが違う。Cの数字は基線と退行の検査に使い、到達の判断と報告には独立Rを使う。独立Rは、mergeするHEADそのもの（または `src/` が同一のもの）を、GCC 14.2以降で測る。

負例は「拒否された」だけでは数えない。**目的の検査まで届いたか**を分けて数える。#2456 の4,000件では、危険な1,159件の誤受理は0だが、目的の検査で止まったのは134件だけだった。残りは手前で止まっていて、受理が広がると初めて試される。

### 保守的な案は、安全に見えて目的を外す

必須CIの再編で、Cは「まず少しだけ外す」「3秒を超える155件を外す」案を続けて出し、どちらも取り下げた。mainでFullを流すなら、PRを絞っても安全は下がらず、発見が遅れるだけだった。**先に「何を守る条件か」を1つ決め、それを壊さない範囲で大きく動かす。** 段階を細かく刻むと、待ち時間という本来の問題が残る。

### 判定の線は、結果を見る前に決めて公開する

候補のCIは2回、隠した不具合で判定した。1回目は10/18で「まだ」、2回目は `src/` の行だけから抽選した44件で、最初の20件中19件、全体では40件中35件だった。

- 不具合の選び方が候補に有利にならないようにする。候補が全 `.nl` を見るようになった後は、`.nl` の結果で選ぶと甘くなる。だから `.nl` も試験も見ずに抽選した。
- 先に決めた数字だけを良く見せない。全体では9割に届かなかったことも並べて書いた。
- 不合格のときに、見逃しに共通する抜け（仕様の軸）と安い対策の案を渡すと、次の版が大きく良くなった。

道具と結果：[1回目](https://github.com/wakairo/NewLang_Evidence/tree/8b915455241cffc2908f542c306b257127c23ff3/archive/cycle6-ci-hidden-1)、[2回目](https://github.com/wakairo/NewLang_Evidence/tree/8b915455241cffc2908f542c306b257127c23ff3/archive/cycle6-ci-hidden-2)。

### jobが遅いときは、手順ごとの時間を先に見る

mainのUBSanの時間切れを「分割していないから」と裁定したが、主因はパッケージの取得に67分かかったことだった（普段は約25秒）。訂正を3か所に出すことになった。所要時間から原因を推測せず、ログの手順ごとの時刻を読む。[訂正](https://github.com/wakairo/NewLang_Compiler/pull/2454#issuecomment-7991658231)

### Bの試作とMの照合は、Pの前に走らせる

- Bの使い捨ての試作（#2432、#2456）は、Pが数百行書く前に「作り直しは要らない」「ここで止まる」を示した。
- Mへの問いは1つに絞ると、数分から十数分で「可／不可／文面の確認が要る」が返り、Pは止まらずに済んだ。
- PはMの結論を待たずに始めてよい。Mは、Cの読みと違う行だけ先に知らせる。

### 1サイクルで回した形

RELEASE（合格条件、基線、終わりの条件）→ Rが原本を固定 → P・B・M・Tが並走 → Pの公開 → 独立Rの測定とCの審査 → 統合版のmerge → #2256 の表、#2136 の裁定、第一報の索引。CIを待つ間に、審査、基線の測定、次のRELEASEの下書きを進める。

## 手順と落とし穴

- **ruleset は strict。** PRのHEADが最新のmainを含まないとmergeできない。mainが進むと、先に流したCIは使えない。mergeの順を先に決める。
- 固定HEADの必須8件 → 審査 →（意味が変わるとき）独立R → C PASS → ready → SHAを指定してmerge → main commit、親、treeを記録 → mainのFull。mainのFullが失敗したら、次のmergeを止める。
- Rへの依頼は、環境が2つある。原本の持ち主が違うので、必ず送り先を書く。旧R（Codex）は #2409・#2423、もう一方（Claude）は #2416・#2434・#2440・#2448・#2457。
- Rの原本、期待値、伏せた不具合は、測定の前にP・B・M・Tへ渡さない。Pのdiffと設計もRに渡さない。
- 失敗したjobの再実行は、原因を見てから1回まで。「たまたま」を原因として書かない。
- `gh api` で投稿すると、リンクの `)` の直後に全角文字が続くときリンクが崩れる。半角の空白を入れ、投稿後に本文を取り直して比べる。
- 第一報の索引は、「何を知る前に試料を固定したか」を残す場所。最新は [archive/cycle6-20261223](https://github.com/wakairo/NewLang_Evidence/tree/archive/cycle6-20261223/archive/first-report-index)。

## 第7回の一時停止時の引き継ぎ（2026-12-23）

- P #2463 の非公開候補は `7fda7b82b317a1f53311123f6a1629488ec9b545`、tree `4105a2bd938f9590e56613b1ea4cc44ccd70c065`。ローカル `/workspace/scratch/cycle7-p`、branch `cycle7/p-call-resource`。元の `t2_fn.nl` ともう1段の中間関数がCHECKからstrict C17/nativeまで達した。Cは固定treeを別にビルドし、4形×O0/O2×7条件の56件を照合済み。通常のDomain借用の転送が候補の中心で、Domain/Allocationの値移転・解放は未実装。Pの全件回帰と最終支持範囲を確認してから公開裁定する。
- 独立R #2462 はFIRST前にREADMEの許可外部分を読んでSTOPした。元の記録を保全し、本文にビルド手順を収めた #2466 を新規環境に依頼済み。FIRSTは確認待ち。Pの公開前に確認する。
- 独立F #2467 は仕様から不変条件を整理する依頼。候補の完全SHAと入手可能な公開対象は、別途指定が必要。
- M #2464 は通常関数の有限な転送、R1/R4/N4のv0範囲を確認済み。B #2465 はR1/R4と段階Cの再利用先を記録済み。各自のメモにも引き継ぎがある。
- 初回Bワーカーは認証エラーで停止した。復元した生成器の4,000件では、以前の公開集計と負例・上限超過の分類に40件の差があると途中報告。元の集計と同一集合と呼ぶための照合は未完了。別Bのソースレビューは完了済み。
- T #2453 は旧見逃し5件の登録が現行GCCの通常PR選択に含まれると確認済み。検出の再実行は未実施。19/20と35/40は当時の数字のまま。最初の通常実装PRの必須CI計時が残る。
- 2026-12-23 21:21 UTC、Cはモデル切替え前に通常CLIのCHECK→C17→strict GCC O2/nativeと解放列を再確認した。今回の検証は完走。継続中のサイクルは未完了で、mainへの採用も未実施。

- PのSTOP ACKで、本線worktreeが固定HEADでclean、別の値移転試作は `/workspace/scratch/cycle7-p-transfer` に未コミット3ファイル（+95/−23、未ビルド）として保全されていることを確認。#2468の実装は未着手。開始済みの全件GCC CTestは224件時点で失敗なしを観測後、モデル切替えに合わせてCがSIGINTで停止。全件完走と未実行部分の保証は再開後に確認する。ログは `/workspace/scratch/cycle7-p-evidence/full-gcc-ctest.log`。
