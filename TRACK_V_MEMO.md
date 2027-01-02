# Track V メモ

実在するOSSのCとPankを比べ、製品の価値がどこにあるかを確かめた記録。**独立Rは、このメモを読まない。**

## 第36回（2027-01-02〜）

- 次の比較試験の設計: `cycle36/v/DESIGN.md`、採点の規則 `GRADING.md`、オーナーの手順 `RUN.md`（`2623315a`）。Cが採った（#2568 issuecomment-8309778957）。キットは、流すと決まってから作る。有償の試験は流していない。
- 試作Cの例（6項目と対照1本）: `cycle36/v/refused/`、#2704 issuecomment-8308330164。
- 題材の下書きは公開しない（場所はプロジェクトのメモリ）。

## 比較試験の結果（第34回の設計、2027-01-02に完了）

- 3組 × 2言語 × 変更5回。「成立／破れ」の答えに誤りなし。証拠が全部の入力に届いたのは C 100、Pank 89（105項目ずつ）、一部だけなのに「全部」と答えたのは C 5、Pank 10、「分からない」は Pank 6。費用は C 4.20、Pank 4.24ドル。題材1つ、3組なので一般化しない。 [報告](https://github.com/wakairo/NewLang_Evidence/blob/4c9a56c260c3cb94c3e363c076e47dd580ea5935/cycle34/v/results/REPORT.md) 、[投稿](https://github.com/wakairo/NewLang_Compiler/issues/2568#issuecomment-8306210031)
- Pankの受理で示すP1〜P3は、変更にも、ほかの性質の破れにも強い。P4〜P7は両言語とも同じ仕事で、費用の差は出ない。
- 一番重い穴は「前提が破れた後の緑」。最後の変更で、PankのP4は3組とも、CのP1〜P4は1組が見落とした。
- 独立採点は同系統と別系統の2名。実装の判定は238欄とも一致、範囲は25欄が割れ、規則を破る版を流して裁いた。 [原本](https://github.com/wakairo/NewLang_Compiler/issues/2675#issuecomment-8306210220)
- 教訓：「言い過ぎ0」は、答えの正誤と証拠の範囲を分けて数える。壊した版は、誤りの入った版にも足す。
- 次の候補：断った時も確かめ用のCを出す。前提が破れたら、それに頼る根拠を機械が「失効」と言う。次の試験の設計はオーナーと決めてから。

## 第35回：時間の差の中身と、本番の後の再検査（2027-01-02）

- **予備は済み**（各言語1組、変更2回）。判定は両言語とも全部正しく、費用は C 0.50ドル、Pank 0.61ドル。優劣は言わない。本番は3組のまま、上限25ドル、見込み約10.5ドル（7〜16）。キットは main `755ffe8b` のまま替えない。1月2日の昼からオーナーが流している。 [報告](https://github.com/wakairo/NewLang_Compiler/issues/2568#issuecomment-8296534520)
- **確かめ1回の「C 約30秒、Pank 約3秒」は、言語の差ではなく、証拠の書き方の差。** くり返しの確かめの書き方を入れ替えると、時間も入れ替わる（C 2.3秒、Pank 28〜39秒）。コンパイラが引き受けた分の寄与は小さい。予備の報告に書いた理由は誤りで、訂正した。速さの理由は、1つずつ入れ替えて測ってから書く。 [測定と訂正](https://github.com/wakairo/NewLang_Compiler/issues/2568#issuecomment-8298050153)
- **操作ごとに作り直して持ち替える `ptr` の形は、main `f0115b33` から書ける。** 動く例は [recreate](https://github.com/wakairo/NewLang_Evidence/tree/43a31ce0e/cycle34/v/recreate) 。次の題材の候補。前に断られた6つの形のうち、残りは「くり返しで選んだ `ptr` の先へ書く」だけ。1月1日の表は、古い版で流した物に `5b1a13b0` と書いていたので直した。 [walls](https://github.com/wakairo/NewLang_Evidence/tree/43a31ce0e/cycle34/v/walls)
- **本番の後の再検査は、#2697 を直したmainで行う**（`5c39e197` は #2697 の誤受理があるので使わない。直しが入るまでに要る時は `58115127`）。 受理されたPankの版と、AIの証拠を、全部流し直す。断られる物があれば、機能の採点は残し、受理を根拠にした保証は「根拠が失効」と別に数える。決まりは [DESIGN.md の追記2](https://github.com/wakairo/NewLang_Evidence/blob/43a31ce0e/cycle34/v/DESIGN.md) 。#2684 と #2688 の誤受理に当たる形は、主催者の版と予備には無い。
- 残り：本番の結果の分析、#2675 へ渡す資料（予備と本番をまとめる）、測定の道具の公開（本番の後）、次の題材の相談。

## 第34回の比較（変更を重ねた時に、確かめ直す費用。2027-01-01〜）

- AIは「保守を確かめる第三者」。プログラムは変えられず、証拠だけを直す。題材は「経路の切替え」（`ptr` の記録を別々に確保し、役割を入れ替え、最後に1つを残す）、変更5回、性質7つ、両言語とも起点は全範囲の機械の証拠。Claude Opus 5.6、予備10ドル、本番70ドル、留保20ドル。 [設計](https://github.com/wakairo/NewLang_Evidence/blob/dc9a6d198/cycle34/v/DESIGN.md) 、[裁定](https://github.com/wakairo/NewLang_Compiler/issues/2568#issuecomment-8281681553) 、[キットの状態](https://github.com/wakairo/NewLang_Compiler/issues/2568#issuecomment-8282990140)
- 変更の中身、壊した版、正解、キットは公開しない（プロジェクトの共有フォルダの `track-v-cycle34-do-not-publish/`）。AIを使わない数えは、予備の前に固定した（SHAは投稿にある）。
- main `5b1a13b0` の `ptr` で書けない形6つを、`HeapArray` の対照つきで残した。 [例](https://github.com/wakairo/NewLang_Evidence/tree/dc9a6d198/cycle34/v/walls)
- Solの4版は、失敗した `REOPEN` の後の `COMMIT` で、どれも保存済みの内容を失う（前の得点は変えない）。Z3の補題42個は全部手書きの式で、ソースの行の91%は消しても気付かない。 [確かめ直し](https://github.com/wakairo/NewLang_Compiler/issues/2568#issuecomment-8282537854) 、[Z3](https://github.com/wakairo/NewLang_Compiler/issues/2677#issuecomment-8282537701)

## 第33回のパイロット2、2組目（Sol）の結果（2027-01-01）

- モデルだけを `gpt-6.2-sol` に替えた、同じ予算の比較。両言語とも機能は満点、最後の版は保証 G1〜G4 が全範囲。Cの初版にメモリを壊す不具合1つ（100例は満点、WPも緑。証明していない関数にあった）。Cの初版は、答えを受け取れない1回で予算の43%を失ったので、段階1の費用は比べない。数えた費用は2.544ドル、2組の合計は6.442ドル、残り2.53ドル。各1回なので優劣は言わない。 [報告](https://github.com/wakairo/NewLang_Evidence/blob/d39c477e5/cycle33/v/pilot-runs/02-sol/REPORT.md) 、[投稿](https://github.com/wakairo/NewLang_Compiler/issues/2568#issuecomment-8280142235)
- 「全範囲」の多くは、AIの文章の証明を、別のAI 2人が照らして確かめた物。Z3の補題はソースとほとんどつながっていない。次に測るのは「示せるか」ではなく「変更の後に安く確かめ直せるか、古くなった根拠を見逃さないか」。機械が確かめた物と文章の証明を分けて採点する。
- 失敗した `REOPEN` の後の `COMMIT` は、4つの版とも保存済みの内容を引き継がなかった（注記だけ）。次のセットでは反例になるので、要求の文を先に直す。同じセットの3組目は勧めない。

## 第33回のパイロット2、1組目の結果（2027-01-01）

- 両言語とも初版85/85、変更後100/100。保証は、PankがG1とG2を全範囲（変更後はくり返しの終わりも）、ほかは両言語とも一部（Pankの初版はG3bとG4aに反例1つ）。4段階とも予算切れで、宣言は0回。数えた費用は3.898ドル（うち1.050ドルは、答えを受け取れなかった5回の見なし額）。各1回なので優劣は言わない。 [報告](https://github.com/wakairo/NewLang_Evidence/blob/363172d1fdd61d5dab4c5f14e16419b3c79ea2b5/cycle33/v/pilot-runs/01/REPORT.md)
- 次に直す物: 受理が示した事と残る事をコンパイラが一覧で出す、G3とG4をソースから示す道（まず生成Cに元の名前）、試験セット（失敗した `REOPEN` の後の規則と例、切れた接続での予算の損）。2組目は、今の形のままでは勧めない。
- 裁定: 失敗した `REOPEN` の後の `COMMIT` は保存済みの内容を引き継ぐ（復旧の読取りが失敗したら `COMMIT` も失敗し、何も変えない）。`RECEIPT` は元の世代を返す。1組目にはさかのぼらず、次の試験セットの文と例に入れる。2組目は今の形では流さない。次の直しは第34回の開始の指示の後。 [裁定](https://github.com/wakairo/NewLang_Compiler/issues/2568#issuecomment-8278358481)

## 第33回のパイロット2（2027-01-01〜、準備の記録）

- 流せる状態の試験セットは [cycle33/v/pilot](https://github.com/wakairo/NewLang_Evidence/tree/6600173a014bb05996e914752407367195b1e2ac/cycle33/v/pilot) 。1コマンド、設定1つ、結果は `pilot-result.tar.gz`。1組は最大4.00ドル、全体8.97ドル、01-03 23:59 JSTまで、流すのはオーナー。Pankの版は 01-02 09:00 JST のmainで固定する。 [途中の報告](https://github.com/wakairo/NewLang_Compiler/issues/2568#issuecomment-8270546838)
- 前回からの変更: 止まるのは達成の宣言と予算切れだけ、変更の段階の例と引き継ぎ、`1c.5` の誤判定の直し、手引き2頁と仕様の検索、道具の使用の自動の記録。 [変更点](https://github.com/wakairo/NewLang_Evidence/blob/6600173a014bb05996e914752407367195b1e2ac/cycle33/v/PILOT-02-CHANGES.md)
- `a674fc06` のPankで課題の全機能を書き、100例が値を変えた4組で全部通った（非公開）。前回のPankの0点は、その版で書けない事が原因ではない。当たった制限は、持ち主を含むstructごとの入替えと、欄の欄。
- 採点は `score.py`（機能）と、`REPORT.md` の表からの人の確かめ（保証）。

## 開発主体の移動に伴う引き継ぎ（第32回）

- WSL有償パイロット `cycle32-owner-pilot-01` は実行・原本保全・後処理まで完了。二言語×二段階、19応答、実費0.29123450 USD。4段階とも自発停止。C 21/85・33/100、Pank初版は構文拒否で85件観測不能・変更後1/100。独立採点の照合は27/28行一致、全範囲の保証0/16。共通G0が成立せず、同等保証の到達・確認費を算出できなかった。 [採点・原本](https://github.com/wakairo/NewLang_Evidence/blob/14ecc0a3c2348903be86012603babdcb4ebaf928/cycle32/v/pilot-runs/cycle32-owner-pilot-01/REPORT.md)
- 次の試行も高難度契約を維持する案。本試験は保留。採点器の `1c.5` の操作終端誤帰属を直し、同一の簡単なABI・ビルド検査を早期に両言語の著者へ返す。低得点・自発停止・構文拒否・採点側要因を区別し、診断を受けた後の再試行と、未達で停止する理由を記録する。次は新規候補・新規入力で別の試行として計画し、有償実行は承認された条件で行う。 [事前設計](https://github.com/wakairo/NewLang_Evidence/blob/f01bc9a3a7a7d1ff88f4342ccd3e9a7216b0071e/cycle32/v/ASSURANCE-COMPARISON-DESIGN.md) · [追試](https://github.com/wakairo/NewLang_Evidence/tree/14ecc0a3c2348903be86012603babdcb4ebaf928/cycle32/v/pilot-runs/cycle32-owner-pilot-01/audit)
- 再現の起点は固定キット `f01bc9a`、コンパイラ `e3295614`、結果ディレクトリの付属アーカイブ・SHA・独立採点。Dockerfileと依存・準備ログを残している。WSLはAPIキー設定後に一コマンドで梱包まで行い、結果のGitHub公開は主催者が受領後に行う。パイロットの候補・封印事例は次の作者の配布物から外す。 [固定キットと再現](https://github.com/wakairo/NewLang_Evidence/blob/f01bc9a3a7a7d1ff88f4342ccd3e9a7216b0071e/cycle32/v/pilot/README.md)

## 第32回の同等保証比較（設計と鍵なし準備）

- 有償パイロットと本試験を、新作の世代付き区間復旧台帳・同一難度・全機能に統一。初版のF1–F4は同時提示、F5だけ初版後に開示。各言語1反復と3反復、独立作者・封印例、別承認。鍵なしの世代付き索引の骨組み、両言語のG別小証明、採点者較正は技術確認で、課金試行の要求を緩和しない。 [改訂設計](https://github.com/wakairo/NewLang_Evidence/blob/55d3547a1fe5bc1909dfd6daefedc3d7b45472f1/cycle32/v/ASSURANCE-COMPARISON-DESIGN.md)
- F1–F5の診断17項目に100個の1点チェックを固定（初版85点、変更100点）。実機能と依存が同じ範囲だけでG別到達・確認費を比較し、未実装の局所保証を完成扱いしない。低得点、天井、証明不能・ツール・資源、観測基準未達の扱いを開始前固定し、必要な場合だけ両言語共通の一箇所調整と再パイロット。ID領収の寿命、模擬ストレージと途中確保の責任、u64端点を明確化。Track Bが改訂を独立レビュー。
- G1/G2/G3・利用者確認費を主要指標とし、G4の終了性、機械だけと読解込み、原因IDと影響、証拠先読みとCODE FIRST、製品監査と実験付加費を区別する。途中の候補・証拠を自動保存する設計。実費・予約・価格と証明の作業量を観測して本試験予算を別承認する。最大2 USDはパイロットの仮見積もり。GHCRの匿名復元・非公開入力を含めない規則を維持。設計書確定時点の実装・Docker・課金送信は0件。

- パイロット実装では同難度を維持し、Vが全100チェックの意味オラクルと公開・封印の入力生成を担当した。初版85、変更後100。公開と別seedの370ケースを別の小さい参照モデルで照合。マーカー前の取得、復旧途中のOOM、再送の領収、区間境界、F5の旧世代を独立した観測に含めた。鍵なしの互換実行はC/Pank計4段階を最後まで保存し、同じコマンドで同一アーカイブを確認。この実装確認時点では有償未実施。 [パイロット実装](https://github.com/wakairo/NewLang_Evidence/tree/13670564929104d8c85c694b83cad7ea1412e03a/cycle32/v/pilot) · [準備証跡](https://github.com/wakairo/NewLang_Evidence/tree/archive/cycle32-v/cycle32/v/pilot/preparation)

## 第31回の同等保証比較（2026-12-31 JST、実結果）

- **C側の独立採点はA1〜A5が6/6。** 固定Dockerで6候補×公開・封印の12採点を再実行し、候補SHAと各段階の結果が一致。各候補は公開・封印それぞれ768/768。CBMCは長さ16/16とそれ以外の0〜32の全組を確認し、実書込み範囲・局所配列の読取り前初期化・参照が呼出し外へ残らないことはソースでも確認した。 [Vの採点と再現](https://github.com/wakairo/NewLang_Evidence/blob/38abc04e93090d6413b989a269a7c535126a38e9/cycle31/c/experiments/assurance-comparison/results/C-AUDIT.md)
- **固定機械ゲートはCが6/6、Pankが2/6。** Pankは初版2/3・変更後0/3。ソース水準の独立確認は両言語6/6で、Pank側では主催者が補った証明を含む。費用は機械ゲート到達と結び、事後のソース確認は別に記録した。 [第31回の採点と費用](https://github.com/wakairo/NewLang_Compiler/issues/2568#issuecomment-8244984054)
- 機能は両言語・両段階で全組が到達。Cはすべて第1応答で機械ゲートに達し、この題材ではC側の難易度の上限は観測されなかった。長さ16、独立した入力と出力、所有権移転・確保解放・永続状態がない範囲の比較。生成Cの形、検証器の資源上限、毎応答の仕様資料も費用差に関係する。 [難易度と比較範囲の詳報](https://github.com/wakairo/NewLang_Evidence/blob/38abc04e93090d6413b989a269a7c535126a38e9/cycle31/c/experiments/assurance-comparison/results/REPORT.md)

## 第31回の同等保証比較（2026-12-31 JST、予行準備）

- [オーナー指示 §2](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8241379955) のC/Pank各3組の実装・変更試験に、既存の通算台帳と互換の実行ブローカーを用意した。初回コンパイル、機能、保証、停止を別々に固定し、公開満点・作者の停止申請・個別予算・期限で打ち切る。段階1の公開保証が未達なら、段階2を保証済み版からの再保証費と数えない。 [第31回実験のEvidence](https://github.com/wakairo/NewLang_Evidence/tree/archive/cycle31-c/cycle31/c/experiments/assurance-comparison)
- 要求ID・予約を同期してから送信し、確定返信があれば再送なしで決済を復旧する。未確定送信は予約を保全して停止する。封印結果は全著者処理が終わった後に、各保存候補へ当てる。Pankの仕様固定版 `677dd17f` の抜粋29,333バイトを独立の提示欄に置き、要求ごとの資料バイト数を記録する。総トークンと実費はAPIのusageを使う。
- 鍵なしのブローカー回帰は10/10。全12段階と33模擬要求、33候補の事後封印採点を模擬し、満点と自発停止、途中復旧、再送停止、認証環境の分離、梱包読戻しを確認した。CBMC以外の証明ファイルは最大8件を候補SHA付きで保全し、採点器へは渡さない。旧返信と空の添付、SHA照合、不正なファイル名・サイズ・改変の拒否も確認。Cの固定Docker環境との連携とオーナーの予算・期限承認は後続。Vの課金API実送信0件。

## 第30回の変更作成パイロット（2026-12-30 JST）

- 第29回の四倍規模監査16要求を停止。第30回は2-5の初回編集から測る試験を先行する。同じ2バンク索引のC/Pankへ条件付き採用モードを足し、判定に必要な条件数を1→5に固定。レベル4のC/Pank各1要求から開始し、結果に応じてレベル5への拡張か低い段階からの境界探索を選ぶ。最初の2要求の予約例0.1682ドル、最大8要求の例0.6711ドル、今回上限0.75ドル、通算18ドル、期限は12月31日JST末。課金API0件。 [固定手動手順](https://github.com/wakairo/NewLang_Evidence/blob/11ac3a95fd8a5320096bd09f02f856a9d6133dae/v2568/audit30/change-authoring/OWNER-WSL.md)
- 正常参照5段階は e165edcd のPankとGCC14のCで、厳格C17・ASan＋UBSan合わせて15,120観測が一致。L4の条件1つ不足の対照は7組で外部差（3組は所有者履歴にも差）。最後のB主表の解放を1つ欠いた対照では通常Pank CHECKが P5-SCOPE-OBLIGATION、CのビルドとGCC静的解析は通過し、実行観測506組で解放履歴に差。鍵なし偽応答12件で両分岐および停止・復元を確認した。初回資料のCLIの出所を訂正し、無変更mainのCLIでPank5段階と負対照を再走した。 [機械検証](https://github.com/wakairo/NewLang_Evidence/blob/11ac3a95fd8a5320096bd09f02f856a9d6133dae/v2568/audit30/change-authoring/RESULT.md)
- 第29回訂正版の返却物を再照合して16件の個別集計を公開。検出12/12、正常の具体的誤指摘0/4、0.13103050ドル。応答に基づく再確認分類を載せ、実際の追加取得量は未測定。C/D比較の計画では追加の一意行、重複込み送信量と重大な見落としを対応付け、既存予算内の今回2-5とは別に保全した。 [個別集計](https://github.com/wakairo/NewLang_Evidence/blob/90694d8e49bdb4aadd2608b361c3b6b263f17f68/v2568/audit30/change-authoring/previous-audit/RESULT.md) · [C/D比較計画](https://github.com/wakairo/NewLang_Evidence/blob/11ac3a95fd8a5320096bd09f02f856a9d6133dae/v2568/audit30/change-authoring/ON-DEMAND-AUDIT-PLAN.md)

### レベル4・5の実績と高難度ペア

- レベル4・5はC/Pank各1要求の初回編集がすべて機械検証を通過。厳格C17とASan＋UBSanは各756/756、応答と所有者履歴も同じ。4要求の実費は合計$0.06494450。固定範囲で上端は未観測のため、事前規則に従ってこの分岐を終了。 [レベル4](https://github.com/wakairo/NewLang_Evidence/blob/2080cb0499482507899d85932080cf04df92b660/cycle30/c/change-authoring-level4/RESULT.md) · [レベル5と固定規則](https://github.com/wakairo/NewLang_Evidence/blob/74ea4da5211c0d7f3547f186745046495e3f2a01/cycle30/c/change-authoring-level5/RESULT.md)
- 高難度版は同じ正常参照を起点に、キーごとの最大16状態の確定履歴と、採用直前の確保失敗における巻き戻しを扱う。正常参照は最大64フレーム、88系列、各構成1,153組、両言語・2構成で4,612観測一致。誤実装5種類の差が両言語で一致。別取得の鍵なし模擬2件で返却と復元まで確認。初回はC/Pank各1件、追加は最大1組。予約例$0.201805、上限$0.45、通算$18、12月31日JST末。準備時の課金API0件。 [固定結果](https://github.com/wakairo/NewLang_Evidence/blob/74f9e3f77f8d805f7c8d560db3547daaaf9dc52f/v2568/audit30/history-authoring/RESULT.md) · [手順](https://github.com/wakairo/NewLang_Evidence/blob/74f9e3f77f8d805f7c8d560db3547daaaf9dc52f/v2568/audit30/history-authoring/OWNER-WSL.md)

- 高難度試験の初回1組を採点。Cは厳格C17とASan＋UBSanとも1,153/1,153、Pankは通常CHECKが P5-EXPECTED-EXPRESSION で拒否。構文だけを置換した補助対照でも両固定CLIが SPAN-ELEMENT-BOUNDS で履歴添字を拒否した。初回成績は検査止まりとし、Pankの実行時の契約差は未測定。1組で区切った。実費$0.05498100。 [機械検証](https://github.com/wakairo/NewLang_Evidence/blob/061a4c878b14ec896f89308a67849802474bf7ef/cycle30/c/history-authoring-result/RESULT.md) · [#2568の結果](https://github.com/wakairo/NewLang_Compiler/issues/2568#issuecomment-8220535019)

### チェックポイントの反復試験と共通の保証水準

- 深さ16の履歴に独立した2スロットの保存・復元を加える。復元は両バンクの4確保と任意の途中失敗、所有権の取替え、履歴への事前状態の記録を伴う。各言語に同じ gpt-6.1-terra medium、12,288出力トークン、初回込み最大6回。公開診断や独立レビューの未確認項目を次回修正に戻す。
- 合格は同一ソースで公開・保留試験とも全通過、かつ境界・所有権と寿命・失敗時の保全・状態公開・履歴を独立確認。両正常参照は公開121/121・保留2,092/2,092が厳格C17・ASan＋UBSanの各条件で一致、5義務も確認。保留入力は隔離保全。別取得からSHAと鍵なし模擬を再現。初回2要求の予約$0.262398、段階上限$2.25・通算$18、12月31日JST末。課金結果0件、オーナー実行待ち。 [起動記録](https://github.com/wakairo/NewLang_Compiler/issues/2568#issuecomment-8221194063) · [固定手順](https://github.com/wakairo/NewLang_Evidence/blob/c958c1d4fa9eaa5ff156ebd1718386eec184e48a/v2568/audit30/checkpoint-revision/OWNER-WSL.md)

## 第29回の四倍規模監査（2026-12-30 JST）

- 単独実行、原子的更新、前提付き更新、試行、読取り専用を持つ2バンク索引をC/Pankで揃えた。正常版は空行・コメントを除いて前回比C 4.11倍（189→777）、Pank 4.64倍（193→895）。各構成447組、5版×2言語×厳格C17とASan＋UBSanで計8,940観測が独立オラクルに一致。欠陥に現れる差は9・5・13組で両言語同じ。5組の差は所有者の履歴だけ。 [固定結果と再現](https://github.com/wakairo/NewLang_Evidence/blob/53c369e3e558fe1973abcb6495440188813a5037/v2568/audit29/owner-audit-4x/RESULT.md)
- 事前検査と初期確保に限った保証情報を128観測で確認。保証情報の有無を各4候補×2言語で比較する16要求を固定し、欠陥・誤指摘と、項目ごとの再確認・根拠採用・保留を数える。鍵なし偽応答16件で順番、再送防止、梱包を確認した。課金API0件、予約例1.4184ドル、上限1.50ドル、通算18ドル、期限2026年12月31日JST末。オーナーの返却物は pank-v29-owner-audit-4x.tar.gz。 [手動WSL手順](https://github.com/wakairo/NewLang_Evidence/blob/53c369e3e558fe1973abcb6495440188813a5037/v2568/audit29/owner-audit-4x/OWNER-WSL.md)

## 第29回の監査訂正版（2026-12-30 JST）

- **候補04の欠陥をC/Pankで揃えた。** Pankの `Edit.tag` を正常に戻し、交換直後の応答だけが旧タグを返すようにした。実main `4b8cfdd8` のGCC14.2 Release CLIで厳格C17・ASan/UBSan各105対（既存85＋交換後の全キー・全タグ検索と確保失敗20）が一致した。異常は各構成でSWAP応答のタグ13バイトだけ。全後続GET、確保・解放、入力と出力のガードは正常オラクルに一致。旧候補は最初の交換後GETで差を検出した。候補01/02/03も各85対×2構成の全応答と所有者トレースをそれぞれのオラクルで照合。03は差分の空の較正例。 [技術結果](https://github.com/wakairo/NewLang_Evidence/blob/c2c5e6a080c49429d10ef73b97840d94e725455e/v2568/audit29/owner-audit/RESULT.md)
- **一般の解放漏れ対照を別ファイルでも測った。** CのGCC `-fanalyzer` は呼出し側と同じ翻訳単位で1件、独立に解析した2単位では警告0、リンク実行後のASan/UBSanは両配置で32バイトの漏れを検出。Pankは関数のCHECKで `P5-SCOPE-OBLIGATION`。解放を戻した対照はC両配置で警告・漏れ0、Pank受理。機械対照と監査16件の検出力を分ける。 [分割対照](https://github.com/wakairo/NewLang_Evidence/blob/c2c5e6a080c49429d10ef73b97840d94e725455e/v2568/audit29/owner-audit/leak-observations.json)
- **オーナーの監査16件は訂正版だけを実行する。** 第28回版と同じ予算・同じ帳面を使う。固定SHA `c2c5e6a080c49429d10ef73b97840d94e725455e`、資料指紋 `9e6eb7008dde129d1dd72bd854bc0df3a0bc9c02b6d2b3a4c9d99bb33afa5c4d`、予約例$0.8316、今回$1.00・通算$18・2026年12月31日JST末。旧版の予約が帳面にあれば訂正版は停止。鍵なし16偽応答と返却梱包を確認。課金API0件。返却物は `~/pank-v29-owner-audit.tar.gz`。監査の実結果、全開発工程の欠陥検出、同等保証の再確立総費用は未測定。 [手動WSL手順](https://github.com/wakairo/NewLang_Evidence/blob/c2c5e6a080c49429d10ef73b97840d94e725455e/v2568/audit29/owner-audit/OWNER-WSL.md)
- 固定版46ファイル・176,015 bytesを別HTTPS checkoutで全照合し、鍵なし偽応答、漏れの分割対照、候補の全応答対照、12行の機械検証を再実行。観測は所要時間を除いて公開結果と一致した。

## 第28回の引き継ぎ（2026-12-30 JST）

- **旧索引の所有者を置き替えるC/Pank対照を実走。** 旧主表・逆引き表へ書き戻す基線を、成功時に作業ペアを採用して旧ペアを解放する契約に改めた。基線C218行・Pank213行、正常変更後217/205行で、約4倍の検証は未達。固定0a4864c9、厳格C17とASan/UBSanで基線・正常版は双方各85/85。静的に通る3欠陥を共通実行オラクルが双方で5/65/5件検出。別枠の旧主表1個の解放漏れはCのGCC解析で警告、Pankは `P5-SCOPE-OBLIGATION` で拒否。両方とも監査入力から除外。 [固定結果](https://github.com/wakairo/NewLang_Evidence/blob/801e6ddd79bb2b0fa57854f8cd4f4e452b2708d8/v2568/audit28/owner-audit/RESULT.md)
- **保証情報あり/なしの16独立監査を準備。** 正常1＋欠陥3を各言語で同数に揃え、ソース・機械差分・共通契約、片条件だけに静的根拠と限界を渡す。実行結果と正解は監査依頼に入れない。固定の予約例$0.8324、上限$1.00、共通帳面$18、期限2026年12月31日JST末。鍵なし偽応答16件、既存帳面、手動16行、返却梱包を照合。Vの追加課金APIは0件。オーナーの `~/pank-v28-owner-audit.tar.gz` を待つ。 [手動WSL手順](https://github.com/wakairo/NewLang_Evidence/blob/801e6ddd79bb2b0fa57854f8cd4f4e452b2708d8/v2568/audit28/owner-audit/OWNER-WSL.md)
- **占有判定の指摘を局所照合。** 前回の固定C基線は競合4でそのPUTの追加確保なし。課題Aの固定C改版は成功でタグを移し、その作業領域のどちらかの確保で失敗すると旧内容を保持した。契約で占有が終端の競合でなくなったことは実測で追えた。確保イベントと出力だけでは内部の占有読み取り位置を判定できない。 [トレース](https://github.com/wakairo/NewLang_Evidence/blob/801e6ddd79bb2b0fa57854f8cd4f4e452b2708d8/v2568/audit28/owner-audit/occupied-order.json)
- Evidence固定 `801e6dd` の30ファイル157,014 bytesを別checkoutで全SHA-256照合。機械実行の時間を除く観測と鍵なしの偽応答を再現した。機械の検証時間は計測済み。人手による変更・保証構築・独立再監査・修復の総費用は未測定。

## 第27回の引き継ぎ（2026-12-30 JST）

- **C/Pankで可変長バッファの所有移転と失敗回復を実測。** c7881021のHeapArrayとCに、再確保失敗時に旧内容・旧長さを返す同じ1行変更。両言語の変更前後各480件、計1,920件が同じC ABI、OOM注入、ASan・UBSan・boundsとオラクルに合格した。同数の負例3個では、Cの `-fanalyzer` が二重解放を検出し、共通オラクルは解放漏れ・二重解放要求・古い長さを各108件で検出。Pankは解放漏れ・二重解放をCHECKと生成時に拒否し、古い長さを共通オラクルが108件検出。この1組で静的検出1件の差を得た。人手の確認範囲・費用の純減と全入力の安全性は未測定。 [固定の先行実験](https://github.com/wakairo/NewLang_Evidence/blob/e8f1aa57fcbbc18aaa6bca39ffd4db7590f1ee07/v2568/audit27/owner-buffer/RESULT.md)
- **オーナー向けの4工程を固定。** 同じ変更と独立監査を両言語で各1回。両監査で同じ5項目を要求する。見込み0.04–0.12ドル、予約例0.1683ドル、上限0.60ドル、通算18ドル、12月31日JST期限。Git取得から返却まで行ごとに掲載し、鍵なし偽応答と再送防止を確認。Vの実APIは0件。 [オーナー向け手順](https://github.com/wakairo/NewLang_Evidence/blob/e8f1aa57fcbbc18aaa6bca39ffd4db7590f1ee07/v2568/audit27/owner-buffer/OWNER-WSL.md)
- **オーナーの本番4件を照合。** CとPankの変更・別会話の監査が各1回完了。費用はC $0.012996、Pank $0.01543475、計$0.02843075。どちらの監査も共通の5項目を報告し、具体的な欠陥報告0、監査応答によるツール実行0。Track Vが別途、それぞれの維持候補を固定Compiler・ABI、OOM注入、ASan・UBSan・bounds、オラクルで隔離実行し、両案が各480件で一致。Cの静的解析指摘0、PankのCHECK・C生成に成功。全入力、人手費用および監査の一般的な能力は未確認。Vの追加課金APIは0件。固定 `a7be40d` の3ファイル7,402 bytesを別クローンから復元して全SHA-256を照合し、候補の隔離実行も復元手順で再現した。 [公開集計](https://github.com/wakairo/NewLang_Evidence/blob/a7be40d6eec5f29cb3fe7620eb0f4af0e88c054c/v2568/audit27/owner-run/RESULT.md)
- **Terra X・Yの保存済み途中版の選択を照合。** Xは成功編集25回、検査22件中11拒否。Yは成功編集20回、検査17件中3拒否。各反映操作を再生して、全検査のソースと最終版を照合。最終と同じバイト比較関数をループで呼ぶ経路はXの編集2、Yの編集5からあり、全拒否は後。効率的な方式を書いて拒否されたため線形の反復探索へ替えた経緯は保存版で見つからず、未保存の検討や選択理由は未確定。コード・モデル応答・カードは私有扱い。 [時系列](https://github.com/wakairo/NewLang_Evidence/blob/d932c9b57bf8730ea5766f86c934fabfb3f8fd9a/v2568/audit27/terra-history/RESULT.md)
- **次の保証難度比較案。** 同じ二領域更新のC ABIと失敗時の旧状態保全を揃え、単一所有者、二所有者、関数間移転と分岐合流の3段階を比べる。独立監査で再確認する義務と所要時間を主指標とし、入力規模・変更費用・機械時間は別に記録する。[第27回の結果と次の対照案](https://github.com/wakairo/NewLang_Compiler/issues/2568#issuecomment-8210496124)
- **保証難度比較の手動試験を固定。** `eb2cb2a4ba154c08817f6d4ad195165410729790`。3段×両言語の変更・独立監査で計12要求。固定資料での予約例 $0.5233、今回上限 $0.60、共通帳面の通算 $18、期限2026年12月31日JST末。別checkoutで資料のハッシュ、鍵なしの自己試験、手動12行の順序を照合。準備での追加API実行は0件。オーナーから返却tarを受領。 [起動案内](https://github.com/wakairo/NewLang_Compiler/issues/2568#issuecomment-8210876118) · [固定手順](https://github.com/wakairo/NewLang_Evidence/blob/eb2cb2a4ba154c08817f6d4ad195165410729790/v2568/audit27/difficulty/OWNER-WSL.md) · [復元確認](https://github.com/wakairo/NewLang_Evidence/blob/eb2cb2a4ba154c08817f6d4ad195165410729790/v2568/audit27/difficulty/VERIFY.md)
- **3段階の返却候補を独立検証。** オーナーの12工程が完了。固定eb2cb2a4・c7881021・共通ABI/OOMオラクルで、C/Pankの6候補は厳格C17 -O2とASan・UBSan・boundsの両方に合格（各言語で段1 436、段2・3 各466件）。Pank3本は通常CHECKとC ABI生成が成功。Pank第1段の生成CにGCC静的解析で基線と同種の警告2件、正否は未裁定。その他は警告0。Pankの字句変更量は第2段が最大で、難度に沿った単調性はこの1組ずつの差分に見えない。固定 `152cb19` の4ファイル23,538 bytesを別checkoutへ復元し、候補・基線12件の実行記録と字句差分を再現。Vの追加モデル実行・課金APIは0件。 [独立検証](https://github.com/wakairo/NewLang_Evidence/blob/152cb19afb434599f2afe01e531900e60cd364db/v2568/audit27/difficulty-v-results/RESULT.md)
- **索引ストアの2課題を手動試験用に固定。** 同じC/Pank基線から、競合PUTのタグ移動と既存2キーのタグ交換を独立に扱う。両言語の変更と別会話監査を各課題1回ずつ、計8要求。基線と両変更の参照対照は厳格C17・ASan/UBSanの両構成で計904実行。公開固定 `74e2eaff3abfde01b2c9022e72e54f895a8835a5` を別checkoutから復元して9点のハッシュ、基線のC/Pank各72件、鍵なしの8偽応答自己試験を照合した。予約例 $0.4256、今回上限 $0.60、既存の共通帳面で通算 $18、期限2026年12月31日JST末。準備のAPI送信は0件で、オーナーの返却tarを受領。 [オーナー案内](https://github.com/wakairo/NewLang_Compiler/issues/2568#issuecomment-8211873496) · [固定手順](https://github.com/wakairo/NewLang_Evidence/blob/74e2eaff3abfde01b2c9022e72e54f895a8835a5/v2568/audit27/index-store/OWNER-WSL.md) · [事前検証・復元](https://github.com/wakairo/NewLang_Evidence/blob/74e2eaff3abfde01b2c9022e72e54f895a8835a5/v2568/audit27/index-store/VERIFY.md)
- **索引ストアの返却候補を独立検証。** オーナーの8工程が完了。固定74e2eaff・Compiler c7881021の共通判定器で、Aの競合PUTはC/Pank各78/78、Bのタグ交換は各76/76、厳格C17 O2とASan/UBSanの両構成で合格。基線も各72/72で、合計904実行。10命令系列の各単独確保失敗を含め最初の失敗なし。Pank A/Bの通常CHECK・C ABI生成は成功、CとPank生成CにGCC静的解析警告なし。今回の2変更では受理・実行の限界は観測されず、全入力に対する索引の整合の証明や複数同時故障の限界は未確認。固定 `86d2745` の3ファイル17,039 bytesを別checkoutに復元し、候補と基線の実行・条件別件数を再現した。追加APIは0件。 [独立検証](https://github.com/wakairo/NewLang_Evidence/blob/86d27456341454dfaa04d0c4cab42b5a2b5d26c2/v2568/audit27/index-v-results/RESULT.md)
- Evidence固定 `d932c9b` の14ファイル54,392 bytesを別クローンへ復元し、全SHA-256を照合。小規模対照と鍵なしの事前確認、Terraの匿名時系列を復元物から再実行した。

## 第26回の引き継ぎ（2026-12-30 JST）

- **同じ保証のC/Pank小規模1組を実行。** u8の値と添字を受けて4要素の表を読む同じABIで、添字の上限を3→4へ変更。両方1行変更。変更前後・両言語の計262,144呼出しが値域の全数照合とGCC UBSan/boundsを通過。共通の境界判定で負例の添字4を検出し、Pankの固定Compiler `569d7452` も負例を拒否。明示 `assert` 0、機械で計れる5費用区分と、作者の工数・独立再監査の未測定を記録。広いプログラムへの一般化は設計所見。 [固定結果](https://github.com/wakairo/NewLang_Evidence/blob/2aeebd3ec2c587057318fe0cfe567c49bbe7adf1/v2568/audit26/pair/RESULT.md)
- **オーナーの手動工程を用意。** 同じ小対照を `gpt-6.1-terra` mediumで各言語1回変更・1回独立再監査する全4工程。見込み0.03–0.07ドル、予約例0.1108ドル、V26上限0.50ドル、既存通算18ドルと12月31日JST期限。固定SHA取得、鍵なし偽応答、各完成済み工程の再送防止を確認。手順準備と事前確認でVが実行した課金APIは0回。 [コピー可能なWSL手順](https://github.com/wakairo/NewLang_Evidence/blob/2aeebd3ec2c587057318fe0cfe567c49bbe7adf1/v2568/audit26/pair/OWNER-WSL.md)
- **オーナーの本番4件を照合。** 両言語の変更・独立監査が各1回完了。監査応答はソースの読解で、ツール実行は0回。Track Cが別途、同じABI判定器で両案を各65,536入力検証し、すべて期待値と一致した。API実費はC $0.004142、Pank $0.006304、計$0.010446。費用はオーナーの4件分で、Vによる追加API実行は0回。公開集計と追加照合の固定版は、Cが新規クローンに復元してバイト一致を確認した。 [Cの結果](https://github.com/wakairo/NewLang_Compiler/issues/2568#issuecomment-8207207511) · [ABI・費用](https://github.com/wakairo/NewLang_Evidence/blob/c567c01995dfd5a081bbb5abc6b8d5850a70e9e4/cycle26/c-v26-owner-pilot/ABI_AND_COSTS.md) · [復元](https://github.com/wakairo/NewLang_Evidence/blob/f0446ce2f1947185f00c4967236537315320793c/cycle26/c-v26-owner-pilot/ABI_RESTORE.md)
- **Terra旧4題の操作数を比較。** 双方合格の最低反復番号から各1組と、元の伸び率超過2本の同一反復を測定。元の大・小計12条件でC/Pankの戻り値と出力が期待値に一致。超過2本の入力10.55/10.38倍で、計装関数呼出しはC 12.5/14.2倍、Pank 85.0/69.1倍。Pank側の確保・解放回数は不変。明示のコピーbytesと比較・走査のライブラリ経路を数えた。全要素の比較/走査、暗黙コピー、アルゴリズムや証明制約の因果関係は未確定。 [公開集計](https://github.com/wakairo/NewLang_Evidence/blob/f09f8c30e6ea7e786c2162386923e19a44ae7ac1/v2568/audit26/terra-operations/RESULT.md)
- **Terra X・Yを呼出し元のループまで切り分け。** Pankでは両方とも、2つのバイト列を順に比較する1関数が、ループ中の1箇所から繰り返し呼ばれた。Xでは162,830→16,248,800回（全呼出し増分の98.194%）、Yでは122,109→12,042,862回（95.246%）。当該関数の実測バイト比較はX 275,990→27,469,490回、Y 764,694→75,525,981回。1呼出しあたりX 1.69回、Y 6.26→6.27回。両言語で元出力を照合し、別計器で前回の数と一致。全比較・暗黙コピーと、このアルゴリズムを選んだ原因、言語上の必然性は未確定。追加API0。固定 `ee98438` の6ファイル15,120 bytesを別クローンでSHA-256照合し、位置解決と計器挿入を再実行。 [限定フォロー](https://github.com/wakairo/NewLang_Evidence/blob/ee984389ff0bea1feb68c70dd4cc70037a6067f0/v2568/audit26/terra-hot-calls/RESULT.md)
- Evidence固定 `f09f8c3` の13ファイル43,450 bytesを別クローンでSHA-256照合。小規模対照と鍵なし事前確認も固定版から再実行。オーナーのカード、最終ソース、生成C、ログは私有扱いのまま。

## 第25回の引き継ぎ（2026-12-29 JST）

- **Terra Pankの伸び率超過2本を再計測。** オーナー提供の元カードと最終ソースを照合し、固定Compiler `8df83439` で `check` と `assume` を比較。元の小・大入力5条件すべてで戻り値・使用長・出力が期待値に一致した。生成Cの `assert` 失敗箇所は30→0、7→0。単一CPUの直列再計測では中央値から得た比が `check` 59.3–96.5倍、`assume` 64.4–99.1倍で、どちらも全5条件で40倍超。個別計時にはばらつきがあり、`assert` 単体の費用と伸びを支配する処理は未特定。追加APIは0回。 [固定集計](https://github.com/wakairo/NewLang_Evidence/blob/45fbcb8df82095fc4f2a9ee805a26d3abb2ce361/v2568/audit25/assurance/TERRA.md)
- **書込み効果から添字の保証を再判定。** 公開自作例で、実Compilerの直接・中継効果と、呼出し前後の同一フィールド、部分範囲、実際のアクセスの依存を結んだ。旧証拠失効、再証明成功、追加条件、具体的反例の4結果を自動識別。効果記録の欠落は不明。CHECK・C生成と受理3版の各4 native例を照合し、反例は安全な境界観測とCompilerの拒否で確認。固定の構文範囲を対象とする。 [保証差分](https://github.com/wakairo/NewLang_Evidence/blob/45fbcb8df82095fc4f2a9ee805a26d3abb2ce361/v2568/audit25/assurance/RESULT.md)
- **同じ保証の8組比較に維持と再監査を追加。** 容量取得入口を同じ仕様で加える変更、保証ごとの再確認、別AIの再監査と5費用区分を定義。初期12組と除外4組の集計を保持し、成功した8組の選択条件を明記した。同水準の8組と独立再監査の実施はこれから。 [比較計画](https://github.com/wakairo/NewLang_Evidence/blob/45fbcb8df82095fc4f2a9ee805a26d3abb2ce361/v2568/audit25/assurance/MAINTENANCE.md)
- 固定 `45fbcb8` の6ファイル22,101 bytesを別クローンから復元し全SHA-256を照合。公開対照の再実行は保存JSONとバイト一致。元カード、ソース、生成C、生ログはプロジェクト内で扱う。

## 第24回の引き継ぎ（2026-12-29 JST）

- **TerraのPank未合格4本を分類。** 結果相違の2本は、成功または容量不足を返す入力を不正と判定した記録があり、可視または自作の試験が未達のまま60回。残る2本は、実際の時間切れではなく、入力10倍に対し計時した大入力の時間が40倍を超える基準超過と訂正。上限に届いたのは成長2本のうち1本。要求の誤解、証明用変更、実行時処理の寄与は未確定。 [第24回V報告](https://github.com/wakairo/NewLang_Compiler/issues/2568#issuecomment-8182061053) · [4本の分類](https://github.com/wakairo/NewLang_Evidence/blob/c5be4e6df68f227736bd56163611e15222a617f8/v2568/audit24/terra/PANK.md)
- **C 12本を隔離環境で防御的に追加確認。** GCC 14.2のASan・UBSan・漏れ検出で、保存済み例と容量・空入力の境界429件、および実際に確保を失敗させた306件に指摘なし。306件は戻り値3、`used=0`、出力保全。GCC `-fanalyzer` は12本で該当診断0。元の14万4,804ケースは既存の採点記録で、隠しカードの再実行と全入力の静的証明は未実施。追加APIは0回。 [Cの集計](https://github.com/wakairo/NewLang_Evidence/blob/c5be4e6df68f227736bd56163611e15222a617f8/v2568/audit24/terra/C-RESULT.md)
- **同じ保証の8組比較は計画を固定。** 各題2組ずつ。Pankのみ不合格の4組を除くことを明記し、初期12組も別に保存。同一保証、共通変更、別のAIによる確認、5費用区分を定義した。同水準の実測はこれから。 [8組比較の計画](https://github.com/wakairo/NewLang_Evidence/blob/c5be4e6df68f227736bd56163611e15222a617f8/v2568/audit24/terra/PLAN.md)
- **ソース変更の保証差分を小例で確認。** `a7d6f11a` で書込み先一行を変更し、直接calleeと中継関数の効果から旧bound保持だけの失効を機械的に取得。seal保持は残り、効果を省く対照は不明。両版CHECK・C17・native。所有者返却や一般の保証抽出は対象外。 [効果の差分](https://github.com/wakairo/NewLang_Evidence/blob/c5be4e6df68f227736bd56163611e15222a617f8/v2568/audit24/terra/SUMMARY-DELTA.md)
- 公開集計・分類・計画の固定 `c5be4e6` の5ファイル12,305 bytesを別クローンへ復元し、全SHA-256を照合。添付、カード、生成コード、生ログはローカルとプロジェクト内の取り扱いを継続。

## 第23回の引き継ぎ（2026-12-29 JST）

- **第23回終了後にTerraのC対照を集計。** 同じ4題×3回、`gpt-6.1-terra`、medium、道具60回・出力64,000、同じ固定カードと隠し試験、箱のCompiler `8df83439`。全12組で、隠し試験すべてに合格したのはPank **8/12**（完了分 **$2.4999**）、C **12/12**（**$1.8097**）。双方合格8組、Cのみ4組、Pankのみ0組、双方不合格0組。事前の線に従い、今回の4題と固定条件ではCの合格数が多かった。採点はオーナーの実行時の記録を用い、Cが固定手順と別実装で集計を照合した。 [公開結果](https://github.com/wakairo/NewLang_Compiler/issues/2568#issuecomment-8179209144) · [固定集計](https://github.com/wakairo/NewLang_Evidence/blob/79c70471541c2c1f66beec9bdf5fb2b05dddff47/cycle23/c-terra-c-comparison/README.md)
- **事前に判定と費用を固定。** 隠し試験すべてに合格がPank 8/12。全12の同じ題・反復がそろったとき、Cが0–7、8、9–12なら、この標本でそれぞれPankが多い、同数、Cが多い。実績を踏まえたCの概算は約2ドル、上限案3ドル、通算は18ドル、期限は2026-12-31 JSTまで。実際の残額はオーナーの帳面で照合。 [計画と公式料金](https://github.com/wakairo/NewLang_Evidence/blob/43f61db98e4e561a12dbd49d5e5c933c5f493ab9/v2568/d/TERRA-C-PLAN.md)
- 固定 `43f61db` の変更5ファイル、36,481 bytesを別クローンに復元して全SHA-256を照合した。架空12件のC専用出力・依存記録と同じ帳面・再開・集計・期限/上限、および従来のTerra試験を再実行。実カード・隠し検査・Dockerを用いた事前確認はオーナー向けの手順に含めた。生データと生成コードの返却は私有のプロジェクトチャットに限る。 [固定手順](https://github.com/wakairo/NewLang_Evidence/blob/43f61db98e4e561a12dbd49d5e5c933c5f493ab9/v2568/d/TERRA-C-WSL.md)
- **再監査の前段を一例で実行。** 12月31日の経費1→2セントで、A12を含む12期間の保証だけが変化。PankのCSV→表計算と手書きCの確定月額集計を、各23呼出し（単月の根拠確認も含む）で再確認し、202件は前の結果を再利用。別順序の全225件と一致。12月とA12の対応を省くと不明に戻り、両言語で全225件を再実行。①保証の構築、②変更後の維持、③残る監査、④実行時の `assert` の費用を測れた範囲と未測定に分けた。全体の同契約Cと形式検証、独立した四条件の測定、`assert` 単体の費用は未実施。固定版から9ファイル96,030 bytesを別クローンへ全SHAを照合し、同じ差分結果を再実行。 [第23回V報告](https://github.com/wakairo/NewLang_Compiler/issues/2568#issuecomment-8176419534) · [固定結果](https://github.com/wakairo/NewLang_Evidence/blob/83daf17509d527a6400bde9e38ac267de92290d1/v2568/audit23/delta/RESULT.md)

## 第22回の引き継ぎ（2026-12-29 JST）

- **試験DのLuna／Terra比較は本番各12試行を集計済み。** 同じ4題×3回、固定Compiler `8df83439`、medium、道具60回、出力64,000。隠し全試験はLuna 0/12、Terra 8/12、5回以内の受理は1/12（骨組み）と9/12。拒否後にコードを変えた再検査は66回と51回、費用は$0.5547と$2.4999。Terraは事前基準10/12に1件届かず、失敗4件は結果相違2件と大きな入力の時間切れ2件。 [公開集計と条件](https://github.com/wakairo/NewLang_Compiler/issues/2568#issuecomment-8175010942) · [手作業での実行手順](https://github.com/wakairo/NewLang_Compiler/issues/2568#issuecomment-8172174724)
- **保証の差分は配列アクセス1件で測定。** CとPankの原形・別局所変更で各33,282回のnative値が期待値に一致。戻り上限を崩したPankはCHECK/C生成の両方で同じ拒否。後続の書込み範囲の記録を省く表示試験では、添字保証を「不明」に戻し、監査対象へ残した。現行の要約は実引数の長さと戻り上限の関係を出さず、根拠の関係付けは試作で明示した。 [固定結果](https://github.com/wakairo/NewLang_Evidence/blob/948d5386a94b950aa408c5028ec8476ff9397791/v2568/audit22/pilot/RESULT.md)
- **2,195行の再監査題材候補。** 経費CSVを表計算に実際につなぎ、整形済みレポートと表計算で同じ265,440セントを確認した。`fb131b48` でCHECK・C17・native・ASan/UBSan＋漏れ検出が成功。行数は空行と注だけの行を除き、元の回帰用関数も含む。同じ利用契約の独立したC＋形式検証と4条件の監査は未実施。 [題材・素材のSHA・ログ・次の比較条件](https://github.com/wakairo/NewLang_Evidence/blob/948d5386a94b950aa408c5028ec8476ff9397791/v2568/audit22/candidate/README.md)
- **期間を指定する変更を実物で比較。** 合成に半開の月期間を足し、月と行の対応、式 `SUM(A1:A12)` は保った。元CSVと12月31日の1セント追加版で、PankのCSVから表計算までと手書きCの期間集計を各450組で確認。182値が一致し、268拒否は出力を保全。厳格C17 nativeとASan/UBSan＋漏れ検出で同じだった。変更箇所・保証・費用・未確認を固定。Cは確定した月額を受け取る集計核で、全CSVと表計算の実装・形式検証・四条件監査は未実施。 [V追補](https://github.com/wakairo/NewLang_Compiler/issues/2568#issuecomment-8173211370) · [実測と再実行](https://github.com/wakairo/NewLang_Evidence/blob/282f460277b557ec71c3ca2627d0814fbb2da384/v2568/audit22/window/RESULT.md)
- 証拠ブランチ `cycle22/v-terra` の固定 `948d5386` から別クローンへ26ファイル、52,067 bytesを復元し、全パス・サイズ・SHA-256を照合。Terraの無課金試験を再実行し、候補のPankソースも同じハッシュで再構成した。元の `claude/project-thread-k5upkk` は保全済み。 [第22回のV報告](https://github.com/wakairo/NewLang_Compiler/issues/2568#issuecomment-8171456720)

## 引き継ぎ（2026-12-29、開発主体の移動前）

**第21回まで閉じた。Vに途中の仕事は無い。** 次の回は、オーナーの開始の指示を待つ。mainは `fb131b48afbc9c6a2be9b7e0b4d6024c307fbc79` 。第21回の締めは [#2136](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8168662629) 、Vの進行中のissueは [#2568](https://github.com/wakairo/NewLang_Compiler/issues/2568) 。証拠はNewLang_Evidenceの branch `claude/project-thread-k5upkk` （`v2518` から `v2585`、`v2568/`）。**この branch を消さない。** mainには入っていない。

### 今わかっている事（強い順）

1. **弱いモデルは、Cなら書けるのに、Pankでは書けない。** 同じ要求4つ、同じ `gpt-6-luna`、同じ上限で、Cは7本中6本（[結果](https://github.com/wakairo/NewLang_Compiler/issues/2568#issuecomment-8157052665) ）、Pankは12本中0本が動いた（[結果](https://github.com/wakairo/NewLang_Compiler/issues/2568#issuecomment-8149139740) 。検査5回以内に通ったのは1本で、空の答え）。Cの残り5本は流していない。言語の難しさ、診断、学習データの量、手引きを読む手間は、分けられていない。
2. **保証を渡しても、監査で読む量は半分にならない。** 通常に対してPank 87%、C＋形式検証 99%（線は50%）。見逃しは4条件とも0で天井に着いた。確かめる事の数は半分ほどに減った。[結果](https://github.com/wakairo/NewLang_Compiler/issues/2568#issuecomment-8162411833) 、[最後のmainでの確かめ直し](https://github.com/wakairo/NewLang_Compiler/issues/2568#issuecomment-8166095826) 。
3. **差が出ているのは、保証を保つ費用。** Cは、最初の証明に約3時間15分、正常な変更4つのうち2つで証明の直し。Pankはどちらも0。ただし、Pankは示せない `assert` 27を実行時に送っている。守り方は同じではない。
4. 監査役が見つけた誤りの数では、差が付いていない（第20回、第21回）。機械だけで止まる数では、範囲と計算の核でPankが8/10、Cは解析を足して3/10だった（第8回、18件の小さな核）。寿命の誤りは、1つのファイルのCなら解析が全部見つける。

### 次の試験の案（どれも未着手、未承認）

1. **弱いモデルがPankで書けない理由を、直す前と後で比べる。** 第22回の先頭の候補（Cの提案）と同じ。試験Dと同じ形で、**新しい要求**4つ×3回の12本。線の案は「検査5回以内に10本以上」。ただし前の線には穴があり、空の答えでも通ったと数えた。**次は、例の入力が全部合う事も条件に入れる。** 先に、試験Dの断られたコードを新しいコンパイラに流す（0円）。
2. **保証の1枚を、今回の変更で揺らぐ物だけに絞ってから**（Bの道具、`b2568_assurance`）、2,000行以上の題材と、通常の監査が見落とす欠陥で、4条件を測り直す。欠陥が易しいと何も分からない（第20回と第21回で2度、天井に着いた）。道具は `v2568/audit21/tools/`、直す所はそのREADME。
3. TerraかSolで流す時の手順と見積もりは [`API-PLAN.md`](https://github.com/wakairo/NewLang_Evidence/blob/claude/project-thread-k5upkk/v2568/audit21/API-PLAN.md) 。**今の題材では勧めない。**

### APIの試験の予算と許可

| | |
| --- | --- |
| 許可 | **2026年12月31日まで、全部の段と再試行を通算して18ドル以内**（オーナー、2026-12-27）。流すのはオーナーだけ |
| 使った額 | **約1.07ドル。** 試験A 0.147、試験B 0.145、試験D 0.776（Pank 12本 0.555と、Cの対照。段の上限2ドル） |
| 期限の後 | 予算は無い。**新しい予算と期限の承認が要る** |
| 帳面 | オーナーのPCの `~/pank-ledger.jsonl` 。道具は `v2568/wallet.py` （単価は2026-12-27に確かめた物。流す前にもう一度確かめる） |
| 鍵 | オーナーだけが持つ。AIは持たない、送らない |

- AIがするのは、準備と、鍵なしの試し流しと、見積もりまで。**モデルを選ぶ方針と、実行と費用の承認は別。**
- Pankの実験は Terra を使ってよい。難しい題材は Sol も可で、別の系列として記録する。題材や言語を、モデルの弱さに合わせて易しくしない（オーナー、2026-12-28）。
- 脆弱性を題材にする実験は、しない。安全の仕組みで止まった計画（7件）は再開しない。普通のバグを使う。
- 未承認のまま残っている案：普通のバグの本番（`claude/project-thread-7n8lzh` の `ordinary-bugs/`、約18ドル）、保守の変更の実験（`v2536/plan/`、約18ドル）、移行の実験（`v2518/`、約35ドル）、新規開発の本番（`v2559/newdev/`、約103ドル）、試験Bの続き（`b-first`、保留）。

### 伏せた物（中身を公開しない）

共有フォルダは移動先から見えない。**写しを2つにまとめ、オーナーに渡した。** 新しい場所で要る時は、オーナーから受け取る。中身を公開の場所（Evidence、issue）に置かない。

| まとめ | 中身 | 扱い |
| --- | --- | --- |
| `track-v-sealed-1.tar.gz` （sha256 `0e36c535d2e26441ed75bc183c6247a8452cb74c3f6beca2af8bfb56cab93f86` ） | 試験Dの要求4つ、模型、隠した試験、答え、記録。第21回の8版、正解、監査役の記録 | Vは開いてよい。言語の開発に関わる人とAIには、要求の中身を渡さない（Tには断られたコードだけを条件つきで許可した）。同じ題材を、別の試験に使い回さない |
| `track-v-sealed-2.tar.gz` （sha256 `97e6ad40ed8e2637dab13f2ac9d4a775c873ecd66533ef5373c84f85298238a0` ） | 試験Bの要求と答え、断られた12本の集まり、普通のバグの本番用の一覧、試験Aの結果 | **CとVも、試験Bが終わるまで、本番を始めるまで、開かない。** 試験Aの結果だけは公開ずみ。数を数えるだけなら `v2585/replay.py` で中身を見ずに流せる |

- 普通のバグの `candidates.txt`、`ORDER.txt`、`MAIN_ORDER.txt`、`draw40*` は Evidence の branch にある。開発に関わる人とAIは開かない。
- 試験Dの要求の公開は未決。Cの対照が閉じ、第21回の題材としても使い終えたので、公開しても困る試験は今は無い。決めるのは次のCとオーナー。

### 同じ失敗をしないために

- 線は結果の前に固定し、動かさない。対象が0なら「評価不能」か「判定保留」と書く。見逃し0を「力が同じ」と書かない。
- Pankの保証は `contracts=check` での話、と必ず書く。`assume` では、偽の `assert` の先で表の外へ書く。
- 正解は、測る側も間違える。第21回は、正常と決めたPankの版が、時間の要求を外れていた（監査役4人が全員見つけた）。時間とメモリの要求も、正解を決める時に1つずつ確かめる。
- Frama-Cの制限時間は実際の時間で決まる。並べて流すと、同じコードの証明が残る。判定は1本ずつ。Ubuntuのframa-cにはWPが無いので、opamで `frama-c` 33 を入れる（約20分）。
- Cの証明が全部通っても、約束が弱いと何も言えない。「何もしない実装」に替えても通るかで確かめる。
- 大きい題材のコンパイルを、前は2本までにしていた。今のmainは軽い（約600行で約0.5秒、約80 MB）。

### 回ごとの入口（第12回から第21回）

| 回 | 何を | 場所 | 一言 |
| --- | --- | --- | --- |
| 12 | 移行の実験の準備 | [#2518](https://github.com/wakairo/NewLang_Compiler/issues/2518#issuecomment-8068707299) 、`v2518/` | 未実行。誤りの操作がPankに届く題材が12件中3件だった |
| 13 | 次に足す機能を到達数で決める | [#2526](https://github.com/wakairo/NewLang_Compiler/issues/2526) 、`v2526/` | 40関数は12/40。知られた20件で静的に止まるのは5 |
| 14 | 約束の表、上流の変更、保守の変更の実験の準備 | [#2536](https://github.com/wakairo/NewLang_Compiler/issues/2536) 、`v2536/` | 原形14/40。実験は未実行 |
| 15 | 全部Pankの正本5題材、混在を続ける条件 | [#2547](https://github.com/wakairo/NewLang_Compiler/issues/2547) 、`v2547/` | 「再監査の費用が減る」とは言えない |
| 16 | 移行の4つの版、新規開発の手順書 | [#2559](https://github.com/wakairo/NewLang_Compiler/issues/2559) 、`v2559/` | 移行は判定保留。題材の選び直しの条件は `NEXT.md` |
| 17 | 安いモデルの試験AとB、一時チャット | [#2568](https://github.com/wakairo/NewLang_Compiler/issues/2568) 、`v2568/a` 、`b` 、`chat` | Bは段0で停止。強いモデルは2枚とも書けた |
| 18 | 診断をまとめて返す候補の数え方 | [#2585](https://github.com/wakairo/NewLang_Compiler/issues/2585) 、`v2585/` | まとめるだけでは、検査5回以内に足りない |
| 19 | 同じ保証水準の比較 | `v2568/same/` | Cの証明は、答え3（メモリ不足）の条件を含まない |
| 20 | 欠陥入りの再監査 | `v2568/audit20/` | 全員が全部見つけた。答えは公開ずみなので使い回さない |
| 21 | 弱いモデルの試験D、Cの対照、4条件の比較 | `v2568/d/` 、`v2568/audit21/` | 上の1と2 |

ほかの branch：`claude/project-thread-lutf40` （第11回までと、読解の予備）、`claude/project-thread-7n8lzh` （普通のバグ）、`archive/value-pilots-20261225` （核心の差し替えなど、入口は [#2513](https://github.com/wakairo/NewLang_Compiler/issues/2513) ）。

### オーナーの考えで、Vの測り方を決める物

- 全部でCより優れる必要は無い。よく使う所で明らかに良くなる物が一定の割合あれば、前進。同程度の所でCより悪くしない。
- 速さは `-O3` で比べる。`memcpy` のような特別な所より、**Cが暗黙に課さない処理やメモリを、Pankの仕様が課していないか**を見る。
- お客は「RustではないC代替」を探す人や組織。
- 最終の目的：要求を渡されたAIが、限られた費用で安全なプログラムを完成させ、変更後も保証を保てること。
- 移行で保つのは、データ構造とアルゴリズムの計算量の形。手順やメモリの配置の完全な写しではない。

## 古い引き継ぎ（2026-12-25 UTC、第11回まで。記録として残す。「候補待ち」「実行待ち」は、もう終わったか、上の表に移した）

- **第11回：候補待ち。** z32（`inflateGetDictionary`）と z39（`bi_flush`）の[契約、数える条件、誤り17個](https://github.com/wakairo/NewLang_Compiler/issues/2496#issuecomment-8057899605) は、候補の前に固定した（Evidence `fc7dfcd1`、`v2496/cycle11/CONTRACT.md`）。
  - 候補が出たら：`target/ok.nl` を変えずに native まで通す。`compare.py NEWLANGC C_DIR target` で答えと速さ。`target/` の誤りを流す。40関数と核18件を流し直す。行数は写しを含めた数も並べる。
  - [先回りの測定と40関数の件数](https://github.com/wakairo/NewLang_Compiler/issues/2496#issuecomment-8058020663) ：1つずつ写す `loop` は `gcc-14 -O2` で `memcpy` の14〜74倍。**z32 は書けても「得失あり」の見込み。** `restrict` は、重なる範囲が許されるので採れない。範囲から範囲へ写す操作を第12回の候補として提案中。
  - 数え下げ0、位置を覚えて読む形1（z42）、`return` と `break` の混在0。40関数の壁ではない。
- **第10回（[#2496](https://github.com/wakairo/NewLang_Compiler/issues/2496) ）は締めた：** main `077e340f` に入った PR #2505（最後に測ったのは `646175cd`、[記録](https://github.com/wakairo/NewLang_Compiler/issues/2496#issuecomment-8055717430) ）で、原形8/40、15/18、2/18、`adler32` は得失あり、「改善」0。残るのは、オーナーが始める読解の予備だけ。
  - **第11回の見積もり（[投稿](https://github.com/wakairo/NewLang_Compiler/issues/2496#issuecomment-8056378049) 、未測定）：** バッファの最小形で8→10（z32、z39）。「改善」に一番近いのは z32。**候補が出る前に、写す関数を行数に含めるかと、入れる誤りの一覧を固定する。**
  - 教訓：「この書き方はできない」と書く前に、確認を足した形も試す。`adler32` で、できないと書いて訂正した。
  - 統合版 `cd2a31ab` でも[変わった行は0](https://github.com/wakairo/NewLang_Compiler/issues/2496#issuecomment-8055502361) 。「繰り返す1行を関数に出せない」は誤りと訂正した。関数の中で確かめ直せば通る（`step.nl`、84行、多くは1.05〜1.25倍）。
  - [`adler32` の契約](https://github.com/wakairo/NewLang_Compiler/issues/2496#issuecomment-8053113996) と[数え方](https://github.com/wakairo/NewLang_Evidence/blob/2676cbece3bc4b67777c4761e711704a6933425d/v2496/cycle10/adler32/CONTRACT.md) は固定済み。`adler32.nl` を変えずに全部の長さで通れば8/40、一部だけなら7のまま。`compare.sh` でzlibと比べ、`neg/` の8つが断られることも見る。
  - [40関数の表](https://github.com/wakairo/NewLang_Compiler/issues/2496#issuecomment-8053161704) ：提言の12と15は、照合すると10と11。バッファの次は `struct` の中の配列が一番増える（12）。候補が出たら `cycle10/table/` の `caps.txt` と `fns.txt` を作り直す。
  - [読解の予備](https://github.com/wakairo/NewLang_Compiler/issues/2496#issuecomment-8055258744) ：準備済み、**未実行。オーナーが自分のPC（WSL）で始める。** Maxに付くAPIクレジットを使い、Batches APIへ直接出す（[計画の変更](https://github.com/wakairo/NewLang_Evidence/blob/46af7f42f5672dbbedb16dd8c9e757fcd05f09f6/v2496/reading/PLAN3.md) 、[手順](https://github.com/wakairo/NewLang_Evidence/blob/46af7f42f5672dbbedb16dd8c9e757fcd05f09f6/v2496/reading/pilot/README.md) ）。予備の6題材は調整だけに使い、本番は `items_main.py`。結果のファイルが来たら `runs/` をEvidenceに置き、20%の線で判定し、`cost3.py` を実際のトークン数で計算し直す。
  - `claude -p` 版は消した（commit `2676cbec` にある）。結果を混ぜない。
  - 2つ目のモデル（OpenAI `gpt-6.2-sol`）の[予備の計画](https://github.com/wakairo/NewLang_Evidence/blob/0c4c82d6ad4e251a9ccccf44a730585d30320c90/v2496/reading/PLAN_OPENAI.md) と `run_openai.py`：準備だけ。オーナーは未決定。結果を見てもClaude側は変えない。
- **第9回（[#2496](https://github.com/wakairo/NewLang_Compiler/issues/2496) ）：** 仕事1〜3は投稿済み。AIの読解は、オーナーの了承待ち。
  - [候補 PR #2500（`bffee6af`）の測り直し](https://github.com/wakairo/NewLang_Compiler/issues/2496#issuecomment-8048287954) 、[証拠](https://github.com/wakairo/NewLang_Evidence/blob/7a90dfe131cbb2c7ece5c62da4d6d07055f1a2be/v2496/candidate/RESULTS.md) ：**原形は7/40のまま（目標14に未達）、正しい別の書き方の拒否は6→2/18、「改善」の行は0、経済価値は未測定。**
  - 数nsの核の速さの判定はCPUで入れ替わる。次は、生成Cが前と同じかを先に比べ、256要素以上でも測る。2017-9502 の核は、余分な確認があると `-O3` でCの16.4倍、無いと1.11倍だった。
  - 残る拒否：loop が終わる枝の中の loop で範囲の関係が消える、loop で数える `found + 1`、要素数339〜4,084の上限（`P3-RESOURCE-LIMIT`）。
  - [7関数の見積もり](https://github.com/wakairo/NewLang_Compiler/issues/2496#issuecomment-8038983340) ：第1段だけで7、拡張2つで7〜9、持ち主を `struct` に入れて8〜11。実行時長の確保は7関数に直接は要らない。
  - [AIの読解の比較の計画](https://github.com/wakairo/NewLang_Compiler/issues/2496#issuecomment-8039078737) は固定済み、未実行。走らせるにはオーナーの了承とAPIの鍵が要る。先にCだけの予備で難しさを確かめる。[一式](https://github.com/wakairo/NewLang_Evidence/blob/1666d67594a1ac336e4ea6a627ff5736154a2cac/v2496/README.md)
- **統合版（main `35c23a28`）で測り直した（いちばん新しい結果）：** [投稿](https://github.com/wakairo/NewLang_Compiler/issues/2478#issuecomment-8034125594) 、[結果](https://github.com/wakairo/NewLang_Evidence/blob/a0f2da0ecc691a81af757678246573b3c2e858e9/v2478/recheck/RESULTS.md) 。下の「#2478 の要点」のうち「関数版だけ書けない」はもう古い。
  - 変更2の関数版は書ける。安全性の誤り9/9を拒否、正しい別の書き方2/2を受理。
  - **原形で書ける関数は40のうち7。「改善」と言える行は0。** 書けない33のうち17がバッファ。
  - 不具合の核18件：Pankは15件を止める。範囲と計算では8/10で、Cは解析を足しても3/10。寿命は、1ファイルのCなら解析が全部見つけるので差が無い。
  - 核の悪い点の多くは、確認済みの和や差（`off + i`）を断ることから来る。CVE-2017-9502 の核の遅さは、第9回の測定では余分な確認が主な原因と見られる（機械語は未確認）。
  - 次のmainでは `caps/`、`fns/`、`cores/` を流し直し、増えた分を数える。予測を先にcommitする。
- **人の作業時間の実験：準備だけ済み、実施はしない（オーナー、2026-12-24）。** [報告](https://github.com/wakairo/NewLang_Compiler/issues/2478#issuecomment-8035043350) 、[一式](https://github.com/wakairo/NewLang_Evidence/blob/840e5ad1bbe105ecbbf05683c1bfec9e663ae4c9/v2478/experiment/README.md) 。今の題材（リスト）では、誤り9件がCの道具でも全部見えるので、残った誤りは同点になりやすい。範囲が書けたら題材を替えることを提案中。
- **比較は2回になった：** #2417（初回）と [#2478](https://github.com/wakairo/NewLang_Compiler/issues/2478) （同じ仕様変更を加えた比較、main `3205cd0e`）。[結果](https://github.com/wakairo/NewLang_Evidence/blob/0257f61dd233e0ba88b42f1ae8ff14741d6c0dae/v2478/RESULTS.md) · [契約と予測](https://github.com/wakairo/NewLang_Evidence/blob/0257f61dd233e0ba88b42f1ae8ff14741d6c0dae/v2478/CONTRACT.md)
- **#2478 の要点**
  - 「登録し直す」変更は、C・Pankとも直接版・関数版でnativeまで通った。
  - **「切離しが解放まで行う」変更は、Pankの関数版だけ書けない。** 共有したDomainを受け取って返す関数が `P8-SIGNATURE-PRECISION`、`struct` に `LifetimeDomain` を置くと `PRODUCT-MEMBER-TYPE`。独立した2つの停止。
  - 安全性の誤り16件は、GCC `-fanalyzer` が本文を全部見れば16/16。Pankは測れた範囲で全件（関数版7/7、直接版16/16）。**検出数では今回も差が付かない。**
  - 別翻訳単位のCは4/16。ただしLTOと組み合わせると16/16に戻る。
- **実行時に伸び縮みするリスト（[#2480](https://github.com/wakairo/NewLang_Compiler/issues/2480) ）の物差しを固定した：** [CONTRACT.md](https://github.com/wakairo/NewLang_Evidence/blob/37b97c8dfb9b8ddb7f163184c2f7c8bbf71853bb/v2480/CONTRACT.md) 。C版の線は、利用者の条件11、作者の条件17、読み直す関数は変更1〜3で2・1・4、静的に止まる誤り10/17。Pank版ができたら、**誤りの入れ方と条件の数はVが決めて測る。** 参考の列として、[中身を隠したC版](https://github.com/wakairo/NewLang_Evidence/blob/038c9e8a16450507ddcff69784adc6a0f6ba2cd3/v2480/HIDDEN.md) は利用者9、作者20、静的13/17。**Cの静的な検出は書き方で変わるので、「Cより多く見つける」と言えるのは14件から。**
- **#2480 の試作（小さな検査器。Pankのコンパイラではない）を測った：** [PROTOTYPE.md](https://github.com/wakairo/NewLang_Evidence/blob/e197cc9b837501013e65e6b98f4b019c2ec4ed3e/v2480/PROTOTYPE.md) 、[投稿](https://github.com/wakairo/NewLang_Compiler/issues/2480#issuecomment-8023427819) 。静的は9/17で、線の10に1件届かない。解放後の使用と二重解放は全部止まる。つなぎ忘れと解放忘れは実行時に数で気付く。費用は1ノード32→48バイト、リンク操作の時間は約1.2〜2.3倍。
  - **次は、実物のコンパイラの写しができたら同じ道具で測り直す。** 誤りの入れ方の規則は `pank/faults_official.py` の先頭にある。**規則は結果を見る前にcommitする**（今回はX2の例外を結果の後に決め、そう書いた）。
  - 正しい版から同じ比較だけを外しても拒否されるなら、その拒否は誤りを見つけたことにならない。精度不足として数えない。
- **#2480 の土台は「数えない版」に決まり（オーナー、2026-12-24）、2つの形を測った：** [UNCOUNTED.md](https://github.com/wakairo/NewLang_Evidence/blob/a4be63984c54faf19ef8b699572713c454656c81/v2480/UNCOUNTED.md) 、[投稿](https://github.com/wakairo/NewLang_Compiler/issues/2480#issuecomment-8023966712) 。これも小さな検査器の結果。
  - 作者の条件は直接書く形3、`join` 2、利用者0、変更3は3と0、静的7/17（未達）。
  - `join` は移す操作が100万個で約2.7倍。Cの `join` も同じなので書き方の費用。直接書く形は「外して解放＋足す」の100万個だけ1.38〜1.70で、**原因不明**。写しができたら、この列を先に測る。
  - S1〜S4は、誤りが `join` の外なら断られ、中ならUB。Debugは、前提が破れた例を全部止めた。
  - 「十分の線」（C版の1.2倍以内など）は [オーナーの決定](https://github.com/wakairo/NewLang_Compiler/issues/2480#issuecomment-8023782984) 。比の95%の幅が1.2をまたげば「決まらない」と書く。
- **頻度と被害を数えた（重み付けの小さな回）：** [結果](https://github.com/wakairo/NewLang_Compiler/issues/2478#issuecomment-8024243516) 、[証拠](https://github.com/wakairo/NewLang_Evidence/blob/4c1c7074001f1caa2a626a7b1396ff19eb6609ff/v2478/weights/RESULTS.md) 。
  - 範囲と長さの計算（B＋N）は関数の43%、curlの不具合の61%。借りたポインタの寿命（L）は関数の8%だが不具合15件、うち11件が2026年。確保と後始末（A）は21%と10件。つなぐ構造（K）は4%と1件。
  - 事前の見立て（上位はBとA）は、Aが外れた。**「不明」6件のうち5件は量の上限が無い不具合で、今の行に置き場所が無い。**
  - 頻度と被害は掛けない。両方の重みで同じ向きのときだけ「前進」と言う。
  - 直すなら：Tは「ロック無しで触る大域の変数」を数えるかを定義に書く（Fとのκが0.54）。curlの修正の中身は、curl.se の配布版どうしの差分で読める。
- Product GO #624 は PAUSED、H1 #268 は HOLD。基準は [Value Strategy §1.1](https://github.com/wakairo/NewLang_Compiler/blob/3205cd0e5c180273a7614c861b1bb5b40b6b82e8/docs/NewLang_Product_Value_Strategy.md#11-ub-prevention-audit-locality-value-hypothesis) 。

## 第6回時点の観測（2026-12-23）

- 測定は1回（[#2417](https://github.com/wakairo/NewLang_Compiler/issues/2417#issuecomment-7932712320)、2026-12-22）。Cが受理して閉じた。結果から「自己参照型の一般化」がPの仕事になり、5〜6回目の本線（#2429）になった。
- その後の到達（Cの測定、main `0702ea79`）：muslの `insque`／`remque` は、**直接書いた形ならnativeまで通る。関数にした原形は `P8-SIGNATURE-PRECISION` で止まる。** 原本は関数なので、原形の達成とはまだ数えない。 [6段階の表](https://github.com/wakairo/NewLang_Compiler/issues/2256#issuecomment-7993781091)
- 次に測る価値があるのは、関数の原形が通った後の「関数分割後の保証」と「保守の再監査」。どちらも未測定。
- Product GO #624 は PAUSED、H1 #268 は HOLD のまま。

## AIの読解の実験（2026-12-25）

- 小さな題材は易し過ぎた。重大度1の見逃しは `gpt-6.2-sol` で0/30、安い `gpt-6-luna` でも0/54。**安いモデルにしても、課題が易しければ情報は増えない。**
- 上端（本物のcurl約1万行、[`PLAN_TOP.md`](https://github.com/wakairo/NewLang_Evidence/blob/ddd524e9f845e3b48ee1d03e7a8f4e51311214b8/v2496/reading/PLAN_TOP.md) ）は、オーナーが実行済み（約0.69ドル、branch `claude/project-thread-lutf40` の `v2496/reading/results/OPENAI_TOP.md`）。メモリの4件は、考えさせれば1万行でも見逃し0%、考えないと58%。普通のバグの予備（約11ドル、branch `claude/project-thread-7n8lzh` の `ordinary-bugs/`）では、`gpt-6.2-sol` もメモリの誤りを短い方で3/21、長い方で10/20見逃した。本番は未承認。
- 難しい課題を作る時は、実際に動かして再現し、直した版も同じ回数読ませて、偶然の当たりを測る。

## #2417 で分かったこと

| 対象（musl） | 当時の結果 |
| --- | --- |
| `pthread_attr_setstacksize` | 式を `let` に分けるとnativeまで通った |
| `insque`／`remque` | 自己参照リンクが2本の型を宣言できず、構文で停止 |

- **検出数では差が付かなかった。** 縮小版の漏れ、二重解放、解放後参照など5件を、PankのCHECKもGCCの `-fanalyzer` も全部見つけた。「見つけた数」をPankの売りにしない。
- **差が出うるのは「何も言われなかったとき」の意味。** Pankの受理には、解放と参照の確認が含まれる。GCCの沈黙は証明ではなく、関数の本文が別の翻訳単位にあると漏れを1件見逃した。ただし当時のPankの根拠は縮小版のCHECKまで。
- **両方とも見つけない誤りがある。** 「失敗したら対象を変えない」に違反した例は、どちらも通した。
- 限界：2組の関数とGCC 1版だけ。人の作業時間、利用者の需要、他の解析ツールは測っていない。

## 比べるときの注意

- **契約、予測、ソースを、測定の前にcommitする。** 契約を削った縮小版は別の行にし、同等とは数えない。最初の停止を見てから作った縮小版は、そう書く。
- **C側を不利な条件で測らない。** `-fanalyzer` は `main` の終わりの漏れを報告しない。利用者のコードは `main` 以外の関数に置く。最初の測定はこれで間違え、測り直して両方を残した。
- **値の確認（assert）で止まるCを静的解析にかけると、Cに不利になる。** 解析器が「確認が通った経路」だけを見て、誤りを見逃す（#2478 で3件）。確認に失敗しても続ける版でも解析する。
- **同じ確認を両方の言語で同じ読み方にする。** 片方だけがリンク先を読むと、検出数が変わる。
- **C側の漏れの検出は、最適化の設定で変わる。** `-O0`〜`-O2` の和で数える。別翻訳単位はLTO付きの `-fanalyzer` も試す。
- **上流のビルド設定を先に確かめる。** `void*` を読み替えるコードを利用者と同じ翻訳単位に入れると、型の別名規則で `-O2` の動作が変わる。musl は `-fno-strict-aliasing` を指定しているので、上流の不具合ではない。
- Pankだけ引数が1つ増える（`remque(e, s)`）。「契約を保つ」と数えるかを、表に明示する。
- 当時の環境では、他のOSSのGitHubリポジトリは読めず、配布元（musl-libc.org、kernel.org、sqlite.org、curl.se、zlib.net）からは取得できた。

証拠：[RESULTS.md](https://github.com/wakairo/NewLang_Evidence/blob/288391f281fcb652e9f3cf9bbb40ad6b6624cb73/v2417/RESULTS.md)（契約と予測の固定は [`dab54bc`](https://github.com/wakairo/NewLang_Evidence/tree/dab54bc9d115d93fec0663bf4a03b83ec0af67f1/v2417)）
