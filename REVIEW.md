# 第27回 Track F 通常carrierの移転

**固定対照は適合。#2270全体の保証完了は保留。** 対象は `c7881021ab61c7154c15f9a3f8b850da4ad28a8e`、tree `02e6e31ea512f666b2e17df03bad03e519205e39`。固定仕様 §§14.5–6、16.3.7、18.1d–e、34.2–3に基づく。 [C RELEASE](https://github.com/wakairo/NewLang_Compiler/issues/2270#issuecomment-8209786266)

- 元carrierを借りた状態で移すlocal moveとrelayのactual評価は、両入口で `P3-REF-CONFLICT`。どちらも `donor` の名前の位置で、定義登録中に停止した。既存コードで `binding_use` は元placeに対する `PLACE_END` の競合検査をconsumeの前に行う。登録前後の公開context比較は一致し、artifactは発行されなかった。競合を拒否した瞬間のprivateな元carrierの状態は未観測。初回の入力は不要なptr fieldの読取りで `HEAP-LINK-READ-PROFILE` に停止したため、その読取りを除いて再固定した。 [競合検査と消費の順](https://github.com/wakairo/NewLang_Compiler/blob/c7881021ab61c7154c15f9a3f8b850da4ad28a8e/src/semantic_check.c#L1355-L1371)
- loanを閉じた直後はlocal moveとrelayの両方が成功。relayの履歴で実引数・仮引数・結果はpackage 13、元carrierのplace 12、関数内の受取先22、caller側の受取先26。元root 6／incarnation 9／Domain 1／backing 1は対応し、元の値73と解放1回を実行で確認した。別のCopy rootを借りている間の移転でも同じ結果を得た。
- 二つの実pre-slot grantを選ぶ対照では、真正なIF腕それぞれのforwardが左はpackage 3／backing 1、右はpackage 7／backing 2を受け取る。各world内でactualとformalの値とresultが一致し、Storageは元領域の0から1 byte、選ばなかったbackingは終了済み。Returnを伴う対照でも、真正な退出と残る正常辺を観測して実行した。GCC C17で左選択 `A1:1 A2:1 F2 F1`、右選択 `A1:1 A2:1 F1 F2`。確保失敗は `N1:1` と `A1:1 N2:1 F1`。選択結果の初期化、読み取り87、終了も実行した。
- 既存の `nl_h_custody_normal_if_edge` では自己の対応が成立し、反対腕との照合は不成立。同一結果IDを持つ二腕と、同じsourceを別々に登録・CHECKした二履歴でも、数値IDが等しい別worldとの照合は不成立だった。通常sourceで元Allocationと別Storageを組み合わせると `P4-ALLOCATION-MISMATCH`、片腕の責務解消漏れは `P6-AVAILABILITY-JOIN`、消費済みの元の再使用は `P3-USE-AFTER-CONSUME`。 [既存の読取り関係](https://github.com/wakairo/NewLang_Compiler/blob/c7881021ab61c7154c15f9a3f8b850da4ad28a8e/src/h_origin_internal.c#L887-L911)
- 合流後に保存された代表履歴がtrue版とfalse版で同じpackageを示したため、false側の実callは腕内の読取りと実C17で確かめた。今回のordinary relayで `nl_h_custody_result_valid` とworld receiptは0。正規BODYの履歴と位置対応を確認した。公開前のcall結果認証の全体は未確認。旧 #2201 exact 12件は `NOT_RUN`。

GCC 14.2.0、CMake 3.31.10、Release frontend-only。最終18本はCHECK・名前付きC17とも10受理・8拒否。GCC厳格C17 O0/O2とASan＋UBSanは各54/54。拒否8本は標準出力なし、既存C17の内容・inode・mtimeを維持し、未作成先を生成しない。既存のp2199 owner-viewも8入力に成功した。
