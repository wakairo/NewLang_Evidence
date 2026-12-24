# Track C（Coordination）メモ

Cの判断に効く教訓と、引き継ぎに要る現在地を書く。規則の正本は [Development Process](https://github.com/wakairo/NewLang_Compiler/blob/3205cd0e5c180273a7614c861b1bb5b40b6b82e8/docs/NewLang_Project_Development_Process.md)、裁定の正本は [#2136](https://github.com/wakairo/NewLang_Compiler/issues/2136)。食い違えば正本に従う。**独立Rは、このメモと他のTrackのメモを読まない。**

## 引き継ぎ（2026-12-24 UTC）

- **第7回は #2470・#2471・#2472 で一区切り。** #2470 の通常関数の変更は統合 #2471 に含めて `8b52bf68245183f78925d92160229515ab632514` に採用し、実 main の Full を完了した。#2472 は E1b と E4b の追補で、採用後の基点は main `3205cd0e5c180273a7614c861b1bb5b40b6b82e8`。候補 `72a004b4eddba18a4d42a38ae726e4489d070d25` と同じ tree `06df061226022df7b36ff8b3bebbe0dc88e089bb` を確認済み。 [第7回の裁定](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8015160670) · [#2472 の採用](https://github.com/wakairo/NewLang_Compiler/issues/2416#issuecomment-8019063600)
- **#2416 の検証は完了。** 独立 R の固定15例は正例 native **10/10**、同値対 **5/5**、目的診断 **5/5**、誤受理 **0/5**。独立 F も同じ候補で確保試行の実型・配置、名前付き payload の元の Domain と貸出、N4 の拒否を確認した。PR CI は必須8件・全16ジョブ成功。 [R の原本再測定](https://github.com/wakairo/NewLang_Compiler/issues/2416#issuecomment-8018669262) · [F の独立確認](https://github.com/wakairo/NewLang_Compiler/issues/2467#issuecomment-8018977337) · [C PASS](https://github.com/wakairo/NewLang_Compiler/pull/2472#issuecomment-8019031506)
- **実 main の Full も完了。** `3205cd0e` の自然 push、両 workflow の attempt 1 で必須8件・全16ジョブが成功した。11の実行ジョブのログで同じ SHA と Full 範囲を確認。2026-12-24 04:00:25 UTC に全ジョブ完了し、経過33分46秒、18,078 runner秒。 [Compiler validation](https://github.com/wakairo/NewLang_Compiler/actions/runs/51500397361/attempts/1) · [Production](https://github.com/wakairo/NewLang_Compiler/actions/runs/51500397335/attempts/1)
- **C に残るのは #2416 の記録整理。** issue は open で、最新の公開コメントは採用と Full の結果待ちまで。引き継ぎ先で Full の2 run と原本15例の成績を追記し、完了判定と close を記録できる状態。オーナー指示による作業停止を引き継ぎ、新しいサイクルの着手はオーナーの判断を待つ。 [#2416](https://github.com/wakairo/NewLang_Compiler/issues/2416) · [公開済みの採用記録](https://github.com/wakairo/NewLang_Compiler/issues/2416#issuecomment-8019063600)
- **次の裁定に持ち越す範囲。** #2466 の独立8例は統合候補までの計測で native 0/6、目的診断0/2、誤受理0/2。旧 C17 経路の撤去は35追跡例の移行と、通常登録の実値・失敗・解放および必要な observer の照合が条件。Product GO #624 は PAUSED、H1 #268 は HOLD。 [#2466 の実測](https://github.com/wakairo/NewLang_Compiler/issues/2466#issuecomment-8013854642) · [撤去条件](https://github.com/wakairo/NewLang_Compiler/issues/2469#issuecomment-8014912737) · [Project Compass](https://github.com/wakairo/NewLang_Compiler/blob/3205cd0e5c180273a7614c861b1bb5b40b6b82e8/docs/NewLang_Project_Compass.md)
- **証拠と起動文。** 第一報の索引、P の復元確認、F の独立観測から、別環境で必要な資料を固定 SHA で取得できる。各担当の再起動を依頼する際は、範囲・完全 SHA・取得先・停止条件を issue に置き、短い起動文をチャットにも記載する。R の原本と FIRST の独立性は従来の取り決めに従う。 [第一報の索引](https://github.com/wakairo/NewLang_Evidence/blob/c1c8181151547ad1b9cc1930f5d73a73a1279fc0/archive/cycle7/first-report-index.md) · [P の復元確認](https://github.com/wakairo/NewLang_Evidence/blob/cd3b404e704d15ec1347b552cd15a3e9b00b7003/cycle7/track-p/2468-remaining/archive-final-restored.log) · [F の固定証拠](https://github.com/wakairo/NewLang_Evidence/tree/2b73927454c022676881e942634cd6922820906f/f2467)

## 第7回と追補の経過（2026-12-24 UTCの停止時まで）

- #2470・#2471 の統合時の main は [`8b52bf68`](https://github.com/wakairo/NewLang_Compiler/commit/8b52bf68245183f78925d92160229515ab632514)。#2471を2026-12-24 00:15:21 UTCに一回mergeし、#2470も同じmain SHAに含まれた。親 `103c058d` と `9a483d43`、treeは固定候補と同じ `00b323a063e6bbb7e70a0659cbdf1a2ed89ff0a3`。実main Full attempt 1は必須8件・全16 job成功、34分39秒と18,066 runner秒。 [Cの採用裁定](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8014232208) · [到達表](https://github.com/wakairo/NewLang_Compiler/issues/2256#issuecomment-8014233862) · [Compiler validation](https://github.com/wakairo/NewLang_Compiler/actions/runs/51471216686/attempts/1) · [Production](https://github.com/wakairo/NewLang_Compiler/actions/runs/51471216719/attempts/1)
- 直前main `103c058d` のFullは必須8件・全16 jobが成功（attempt 1）。経過36分15秒、合計runner時間4時間42分21秒。 [Tの確認](https://github.com/wakairo/NewLang_Compiler/issues/2453#issuecomment-8009135703)
- 第7回の採用とFullの確認を締めた。#2416 は E1b の公開差の確認と E4b のprivate試作が続く。原本再測定への起動文は公開候補の完全SHAをIssueに指定してからチャットにも記載する。 [第7回の完了](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8015160670) · [第一報の証拠索引](https://github.com/wakairo/NewLang_Evidence/blob/c1c8181151547ad1b9cc1930f5d73a73a1279fc0/archive/cycle7/first-report-index.md)
- 第7回は [Cの開始裁定](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8008776421) で着手。モデル切替えに合わせた停止と P の STOP ACK を経て、[2026-12-23 21:24 UTCに再開](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8009432770)。P は #2463 の全件回帰と #2468 の private 作業を継続。第6回までの指標は [#2256](https://github.com/wakairo/NewLang_Compiler/issues/2256#issuecomment-7993781091)。
- [第7回の提言](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8007929420) は採用済み。P #2463（通常関数）、M #2464（仕様照合）、B #2465（助言・既知集合）、独立R #2466、独立F #2467、P #2468（#2416）で追跡する。
- 独立 R #2466 は [8入力と期待値の FIRST 固定](https://github.com/wakairo/NewLang_Compiler/issues/2466#issuecomment-8009229141) を候補公開前に完了。
- #2463 の固定 `5377f2cf6e3c21eb0f9ee04bd9470cf09aa9f762`（tree `b21ba9d1eba4f7f56687e1dd6c61b82d3ae7a4a4`）を [Draft PR #2470](https://github.com/wakairo/NewLang_Compiler/pull/2470) に公開。GCC Debug（LLVM 23.1.3）1,706/1,706 と別構成 T991 2/2。先行候補の p1863／p2412、live-tail／typed-owner のREDを保存。Cの別ビルドはASan 9関連登録、追跡2,393件、原形・直接形・helper・中間形 native 56/56。Evidence の通常関数28ファイル・869,853 bytes を別 clone で復元照合した。 [Cの公開裁定](https://github.com/wakairo/NewLang_Compiler/issues/2463#issuecomment-8011760869) · [固定した証拠](https://github.com/wakairo/NewLang_Evidence/tree/00949d50e92f7f1f78a50dc546aa019b0c334bf8/archive/cycle7)
- R は [main の8件](https://github.com/wakairo/NewLang_Compiler/issues/2466#issuecomment-8009899146) と [#2470の実測](https://github.com/wakairo/NewLang_Compiler/issues/2466#issuecomment-8011975725) を完了。関数分割4件は型、合流4件は確保経路でCHECK停止。native 0/6、目的診断0/2、誤受理0/2。#2416の原本保有者も [基線の15件](https://github.com/wakairo/NewLang_Compiler/issues/2416#issuecomment-8012556695) を実測済み（7/10、3/5、4/5、0/5）。
- B の [再構築4,000行の現 main 基線](https://github.com/wakairo/NewLang_Evidence/tree/82866f5257be505ab76801de422431f0ab9525e6/archive/cycle7/b-join-baseline) と [段階Bの固定頭での再測定](https://github.com/wakairo/NewLang_Evidence/tree/199333f667439bc52f6c4f46d79d174b97971c24/archive/cycle7/b-stage-b-replay) は、全20列・4,000行で一致。旧Cの拒否期待40件差・目的診断3件差は、現存の4,000行を使ったコンパイラ頭の違いでは説明できず、旧台帳・集計条件の照合が残る。段階Cの実装は #2469。 [Cの受領](https://github.com/wakairo/NewLang_Compiler/issues/2465#issuecomment-8010699427)
- 独立Fは #2470 の実呼出しと定義用の仮証拠、元のDomain／backing、専用LiveTailの分離を確認した。公開 transfer の等価な明示 Return 2形が CHECK 0・C17 exit 4・出力0で、Cも再現し #2470 の採用を保留。結果数0のarmで実値ID 0・型0/unit の同値を扱う局所修復を統合した。 [Fの記録](https://github.com/wakairo/NewLang_Compiler/issues/2467#issuecomment-8012322998) · [採用保留](https://github.com/wakairo/NewLang_Compiler/pull/2470#issuecomment-8012368270)
- T #2453 は #2470 の通常PR範囲で必須8/8・実16 jobの成功を確認。経過6分44秒、runner合計32分45秒。旧見逃し対応5登録は今回の正常版で実行・成功。19/20と35/40は旧検出成績。旧故障版12の資源状態は未計測。 [Tの確認](https://github.com/wakairo/NewLang_Compiler/issues/2453#issuecomment-8009135703) · [固定したPR計測](https://github.com/wakairo/NewLang_Evidence/tree/f0ab466ff9c3f653c7040366540d0d8e137b27b4/archive/cycle7/t-first-pr)
- P #2468 の追補 `2e01b04bde624316fb5e8e370da8e0f76659594b` で、実 Held を使う仕様の `pass_ticket(Ticket)->Ticket` と borrowed `Held(_)` がCHECK/C17/native。実 Vacant が仮の Held 腕で `P3-DEAD-DOMAIN` になる形は残る。R1 の別試作は独立した確保を間に置き、実成功・各失敗・終了順を GCC/Clang の40観測で確認し、永続登録を準備中。独立原本15例は別に測る。 [Cの公開縮小結果](https://github.com/wakairo/NewLang_Compiler/issues/2468#issuecomment-8010959105) · [Pの固定メモ](https://github.com/wakairo/NewLang_Evidence/commit/5541c1f8614bbc0d2550428e5b446cd64536e457)
- 段階Cの先行 `6f14dd4909cad6e5012e33bc302265f38728cc52` は固定4,000行で native 670→805、目的診断137→187、誤受理0/1,199。公開前全件で既存の正常な p2429 random seed 1017 が CHECK `P14-LOOP-PRECISION`。Copyの収納位置の差を出所の差として判定した原因を切り分け、順序付きの全ref factsを保つ `6894efe9` で既存random/shapes/rulesとp2469が通過。 [先行比較](https://github.com/wakairo/NewLang_Compiler/issues/2469#issuecomment-8011432020)
- [統合Draft #2471](https://github.com/wakairo/NewLang_Compiler/pull/2471) の固定候補は `9a483d431f39f4a5675724f19b1f47f875be832e`（tree `00b323a063e6bbb7e70a0659cbdf1a2ed89ff0a3`、`cycle7/integrated-repaired`）。CのASan重点4件と追跡2,399件、明示Returnを含む正常4形のC17/native80観測が成功。4,000行は段階C単独とTSV全列で一致。正しいGCC 14.2 Debug＋LLVM 23.1.3構成の全件実行は2,235.84秒、1,709/1,710。中断した初回の出力が残って停止した `p1227_oom.unit` は同じ構成で1/1成功。初回、全件、個別の生ログと合算台帳を別cloneで照合。 [Cの公開記録](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8013635782) · [Pの固定証拠](https://github.com/wakairo/NewLang_Evidence/tree/cdc88040eaf3589049c05a39a692412580b1bcdc/cycle7/track-p)
- 固定候補の通常PRは validation `51467738824` と frontend `51467738927`。全16 job・必須8件成功（323秒、1,729 runner秒）。独立RとFに同じ候補をRELEASEし、チャットに起動文を置いた。 [Tの実測](https://github.com/wakairo/NewLang_Compiler/issues/2453#issuecomment-8009135703) · [FのRELEASE](https://github.com/wakairo/NewLang_Compiler/issues/2467#issuecomment-8013626916)
- 独立Fは固定候補で明示Returnの保留を解除。27入力、正常21件に対する158 native実行、45関連CTest。read-only IF/値MATCHの実候補、単一の確保結果の評価順、元Domainの値移転と借用wildcardを照合。確保結果2個の同時保持、Domain payloadの名前付き借用、別関数呼出しによる同型sum再転送の適用は保留。 [Fの報告](https://github.com/wakairo/NewLang_Compiler/issues/2467#issuecomment-8014153072) · [Fの固定証拠](https://github.com/wakairo/NewLang_Evidence/tree/ef7fb7c78d44b21d9d3a05e2c1247f34c3377a/f2467)
- #2416の固定15件は native 7→8/10、同値対3/5、目的診断4→5/5、誤受理0/5。E4aとN4が改善。E1bはCHECK 0→C17 exit 4、E4bは名前付き借用payloadで `SUM-BORROWED-MATCH-PROFILE`。MはE4bの停止操作を選択済みと判断。Rに公開差の要約を依頼し、Pには別private worktreeで実Domainによる限定のread loanをRELEASE。固定8件は三版ともCHECKで0/6、目的診断0/2、誤受理0/2。 [15件の報告](https://github.com/wakairo/NewLang_Compiler/issues/2416#issuecomment-8013801863) · [8件の報告](https://github.com/wakairo/NewLang_Compiler/issues/2466#issuecomment-8013854642) · [Rの追補](https://github.com/wakairo/NewLang_Compiler/issues/2416#issuecomment-8013937070) · [Pの追補](https://github.com/wakairo/NewLang_Compiler/issues/2468#issuecomment-8013974348)
- 旧C17比較はPの隔離 `be7bfd6de50f42b5490d6034b607d7ad92fff74a` で、通常unitの最終fallbackが成功したときの出力だけを止めた。Cの4,000行は全列と3,032ログが一致。Pの追跡2,399行はCHECKの差0、C17の35行が exit 4、継続成功1,476行のうち12行の生成に差。12行の正例は実値・解放216対が一致。全1,710登録の比較では1,680成功、30失敗（C17停止19、生成形式／observer11）。35行のうち9行は普通readingのCHECKが既に成功、26行は精度又はprofileで停止。Cは35行の移行と実結果の一致を撤去条件とした。 [Cの撤去裁定](https://github.com/wakairo/NewLang_Compiler/issues/2469#issuecomment-8014912737) · [Pの全件証拠](https://github.com/wakairo/NewLang_Evidence/tree/19a3ee6b483dc8a8eab214eb1181a1d433ed9f9d/cycle7/track-p/fallback-comparison)
- E4b の限定private `cef6d5b7888f9e1e85285b70bf46e845fa95aab7` で公開R4由来の named payload read が実値と元の解放まで到達。CはGCC O0/O2とASan・UBSanで52実行、意図した7診断を確認した。独立原本の再測定はこの候補を公開・指定してから行う。 [Cの追加照合](https://github.com/wakairo/NewLang_Evidence/tree/b6fc9df/archive/cycle7/c-named-borrowed-private)
- #2416 のR追加報告を受領。E1bは異なる型の先行確保の後で後続確保を束縛し、S1xがC17で停止。E4bは参照名だけを付けたS2xでCHECK停止。公開7入力のSHAを全件照合し、前候補 `cef6d5b7` でS2xのCHECK/C17/nativeを実測済み。`main` と同treeの基線は80実行、`cef6d5b7` は96実行。Pが実mainを親に両修復をまとめる。次の原本15件の独立測定には公開後の固定HEADを指定する。 [Rの報告](https://github.com/wakairo/NewLang_Compiler/issues/2416#issuecomment-8015496604) · [P RELEASE](https://github.com/wakairo/NewLang_Compiler/issues/2468#issuecomment-8017385431) · [Cの生データ](https://github.com/wakairo/NewLang_Evidence/tree/7463d50be9f6b91651b19b120e8c5182cda7faa5/archive/cycle7/c-2416-followup)
- モデル切替えの指示で2026-12-24 02:31 UTCに停止。両修復の候補 `72a004b4eddba18a4d42a38ae726e4489d070d25`、tree `06df061226022df7b36ff8b3bebbe0dc88e089bb`、worktree `/workspace/scratch/cycle7-p-remaining-affine` はclean。Cの公開8対照GCC/Clang O0/O2が128/128、P重点12/12。全件1,710は197成功・3開始後未結果でSIGINT終了130。実行中の試験なし。再開時は全件完走、追跡2,401と固定候補のsanitizer、公開可否、原本15件の独立再測定・F・必須CIを順に進める。 [Cの実行証拠](https://github.com/wakairo/NewLang_Evidence/tree/3dc8f6ed5bd208e8d492dd2447ed41e78c088208/archive/cycle7/c-2416-followup) · [Pの停止記録](https://github.com/wakairo/NewLang_Evidence/tree/80cb722/archive/cycle7/p-2416-model-handoff)
- 通常モデルで同じ `72a004b4` を再開。02:38:22 UTCから同一SHAの新しいGCC 14.2 Debug＋LLVM 23.1.3ビルドで全1,710登録を実行中。既存2,399追跡は同結果、追加2件は通常CLI成功。GCC/Clangのnative328観測、Clang計装frontendの主要対照・全追跡、整形が成功した。Pは先行証拠166ファイルの復元照合後に旧buildと復元cloneを整理。中断ログは別に復元照合した。 [再開記録](https://github.com/wakairo/NewLang_Compiler/issues/2468#issuecomment-8017938964) · [確定した先行証拠](https://github.com/wakairo/NewLang_Evidence/tree/1b4e28ac583f3846229da7b1192950a1d88df83a/cycle7/track-p/2468-remaining)
- #2416の残件 Draft #2472 を公開。固定 `72a004b4eddba18a4d42a38ae726e4489d070d25`、tree `06df061226022df7b36ff8b3bebbe0dc88e089bb`。全1,710登録が新しい走行で成功（1,754.41秒）。原本15例のRと独立Fに同じHEADをRELEASEし、チャットに個別起動文を置いた。通常PR検査は `51497687894` と `51497687882`。#2416の合格目標は native 10/10、同値対5/5、目的診断5/5、誤受理0/5。独立確認・必須CI・採用後の main Full を照合して完了を記録する。 [Draft #2472](https://github.com/wakairo/NewLang_Compiler/pull/2472) · [R RELEASE](https://github.com/wakairo/NewLang_Compiler/issues/2416#issuecomment-8018600208) · [F RELEASE](https://github.com/wakairo/NewLang_Compiler/issues/2467#issuecomment-8018596562) · [全件証拠](https://github.com/wakairo/NewLang_Evidence/tree/30117badfdc6a6a64717d03f2f5bf36ad252eceb/cycle7/track-p/2468-remaining)
- #2472 の独立Rは原本でE1b/E4bの実値・解放順一致を確認し、正例10/10、同値対5/5、目的診断5/5、誤受理0/5。基線は同一treeの前回結果を引用。通常PRは必須8/8、全16 job成功、511秒・2,061 runner秒。Cの採用前に同じHEADのF結果を照合する。 [原本15例の結果](https://github.com/wakairo/NewLang_Compiler/issues/2416#issuecomment-8018669262) · [Rの受領](https://github.com/wakairo/NewLang_Compiler/issues/2416#issuecomment-8018698963) · [PR validation](https://github.com/wakairo/NewLang_Compiler/actions/runs/51497687894/attempts/1)
- #2416残件を #2472 でmain `3205cd0e5c180273a7614c861b1bb5b40b6b82e8` に採用。親 `8b52bf68` と `72a004b4`、tree `06df061226022df7b36ff8b3bebbe0dc88e089bb`。独立Fが同じHEADで25入力・native184実行、確保と借用の証拠、目的診断を照合した。実mainの自然Full `51500397361` と `51500397335` をTが監視中。成功を確認して #2416 の完了を記録する。 [Fの報告](https://github.com/wakairo/NewLang_Compiler/issues/2467#issuecomment-8018977337) · [Cの採用](https://github.com/wakairo/NewLang_Compiler/issues/2416#issuecomment-8019063600)
- 2026-12-24 03:55 UTC、オーナーは #2470・#2471・#2472で一区切り、実main CIの確認だけなら停止と指示した。C/Tの監視を停止し、自然push CIは実行を継続。停止時点でProduction FullとGCCが必須成功、UBSan u2とASan a1も成功、残るCompiler validationは進行中。残件は `3205cd0e` のFull完走確認と、その結果を #2416 に記録すること。 [Compiler validation](https://github.com/wakairo/NewLang_Compiler/actions/runs/51500397361) · [Production](https://github.com/wakairo/NewLang_Compiler/actions/runs/51500397335)
- Cは段階Cの現存凍結入力3,837と一致する非空ログ3,032本を保存し、GitHubから6,869ファイルの全パス・サイズ・SHA-256を照合。不要なCの復元clone、重複ログ、旧ビルドを整理した。Pも別branchで79件を復元後、旧3ビルドを整理。C/Pの対象合計は4,821,803,008 bytes。 [Cの復元と削除](https://github.com/wakairo/NewLang_Evidence/tree/0e042d714592c67e5f5beda1646ad512d76739f5/archive/cycle7) · [Pの復元](https://github.com/wakairo/NewLang_Evidence/blob/629ec4d4475b8faefc98e09d8d8cf472160dc2cc/cycle7/track-p/https-restore-before-cleanup.log)

## オーナーの決定（変えるときはオーナーに戻す）

- Trackの起動・再起動は、Issueに詳細を置き、チャット返信にもそのままコピーできるプロンプトをコードブロックで記載する。
- Process の条件を満たす通常の実装PRは、Cが都度の確認なしにmergeしてよい。意味論、方針、大きな投資の判断は戻す。
- PRの必須CIは「必要十分の最小」、mainはFull。最小は目標で、証明は要らない。「十分は完璧ではない」。成熟は実際のサイクルで行う。
- サポートするGCCは14.2以降。生成Cに回避策を入れず、版を定める。
- PRがそろったら、1つずつではなく統合版を先に用意して1回でmergeする。
- 合格条件は、数や形ではなく、同じ意味の書き方で結果が同じになること（同値関係）で書く。
- 必要な証拠は作業中にも NewLang_Evidence へ適宜保存する。GitHubからの独立復元と記録を済ませて、次に使わない復元可能なコピーを片付ける。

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
