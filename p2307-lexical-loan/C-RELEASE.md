Track: **P — sole production compiler actor**。C RELEASE（ACTUAL START とは別）。

## 目的・固定基点
保護 main `affe22b01503b7b839115e7e75caf8e99783ff94`（#2305 採用版）、現行 `CURRENT_SPEC` は Pank Minus 0.8。選択済み §§13.8、17.4、18.2、19.1 の、live な直接 lexical local の通常貸出し、scoped ordinary ref による更新、記述順の引数評価、正常結果と dependency の転送を production の通常 source→CHECK→真正 owned→C17/native で使えるようにする。新しい source/API・権限の設計ではない。P は実基点・tree・親を ACTUAL で再GETする。

[#2136 の提言](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-7798795901)を受け、元の独立 R 原本 [#2303 FIRST](https://github.com/wakairo/NewLang_Compiler/issues/2303#issuecomment-7796279472) 01/03 が同じ `loan_write(cell)` で `LOCAL-LOAN-PROFILE` に止まることを優先する。2入力だが同一 source family である。02の CHECK 通過→C17非終端 else 未対応と、Array/Span は別層として残す。行9の先行する正当な拒否は欠落能力に数えない。

## 編集前に固定する合格能力
1. 直接 lexical local の `usize` で `loan_write(cell) { |w| ... }` を作り、scoped write ref に対する `replace(w,v)` が実旧値を返し、実値を更新する。1回更新だけでなく、同じ ref を使う順序付き2回の更新が既知 direct helper の実引数にも置け、左→右に一度ずつ評価される。貸出し正常終了後、loanに依存しない結果と最新の local 値が外側に正しく現れる。元R 01/03 の *最初の貸出し層* を越えることを確認する。後続の別の停止層を元原本のPASSと偽らない。
2. 同じ source-issued place／incarnation／scope／access と result dependency 規則を、別の選択済み ordinary scalar 型（`u8`）および単一更新の兄弟形で再利用する。型名・helper名・引数位置・更新回数で資格を推定する専用経路にしない。既存の固定 field 貸出し・read/store・loan結果と衝突しない。Pが初期調査でより適切な独立の兄弟形を見つけた場合は、編集前のFIRSTで理由と代替を示してCと照合する。合格責務そのものは縮めない。
3. liveでない／利用不能なplace、誤ったmode・型、競合するref、scope外へのrefまたはloan依存値の逃避、旧incarnation・失効後の使用を拒否する。誤受理、権限の新造、実評価順のずれ、wrong-code／UB、OOM時の部分成果物・既存出力破壊を許さない。負例は最初の拒否層と無出力／既存出力保全を区別する。既定checkと明示assumeの既存意味は保つ。

## 進め方・裁量
PはACTUAL後、**編集前FIRST** をown IssueへPOST・個別GET。必要な短いbaseline source／期待値、最初の停止層、型・place／issuer・currentness・loan scope・結果転送、frontendとbackendで再利用する規則、正負の対照を固定する。元RのFIRST／RED／rawは不変。実装方針、内部の増分、局所試験・修復・公開時期はPの裁量。公開前に今回のCLI/OOM関係も含めて関連sanitizerを回し、FIRSTが引く仕様条文と実装受理条件を照合する。案Aは可能な範囲で別視点の固定私有コード審査とし、その役割・未捕捉を明記する。

既存sole Pに調査・実装・安全な局所修復・検証・**1件のDraft PR公開と同PRの更新まで**認可する。必要な独立F/RとRequired CIは公開HEADでCが調整し、Cが実質審査・採否・main採用を担当する。source規則／公開issuer／権限の変更が必要、想定外の一般則拡張が必要、合格能力不達、wrong-code／UB、owner/source/world/issuer不整合、OOM/rollback/no-clobber破綻、証拠・独立性の喪失なら影響scopeをSTOPしてCへ報告。元の失敗を後続成功で遡及的にPASSへ変えない。