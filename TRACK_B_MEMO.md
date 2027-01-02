# Track B メモ

設計の監査と使い捨ての試作で得た教訓。製品への採否はCが決める。**独立Rは、このメモを読まない。**

## 2027-01-03 02時30分 JST（第36回の #2677 は終わり）

- **採用：`e4b900d9a`**（`cycle36/premise/`、F 可、C 8312334484）。`cycle36/rest/` も採用。
- 言える事：どの証明が、どの前提に頼って、変更で失効したか（P4の失効3/3）。言えない事：人の書いた証拠が全部の入力を見ているか。機械が「根拠がある」と言うのは、コンパイラのP1〜P3だけ。
- 次の回へ：(1) 要らない失効 426/998 の削減（`cycle36/fewer/` は作りかけ。`untouched` が早く戻る原因から）、(2) 引数ごとに両端の値と各ビットが来るかを `--cover` で聞く案、(3) 示し直しを受け取る入口（Mの S3、S5。#2596 の1と2の後）。
- 流し直し方：6組は `runall.sh` で約10分、`stacked.py` は約16分、`mutants.py` は約25分。どれも2つまで同時に。

## 2027-01-03 01時10分 JST（第36回、#2677）

- `9232b3891` は不採用（T 21/32、F 20/31で、狭めた証拠を「全範囲」と言った）。前からの線3/3は達成、`rest/` は採用（C 8309777682）。
- 直した版は `a9ac511c1`、報告は issuecomment-8310998861。FとTの再判定待ち（締切 02:30 JST）。
- 「全範囲」は、検証用の関数が決めた形（`ledger.py` の `byhand`）に合う時だけ。合わない文は行つきで見せ、人が引き受ける。
- Mの5問は 2/5、未達（#2698 issuecomment-8310442208）。次の回へ：`--cover` で入力の両端と各ビットを聞く案（先頭）、要らない失効の削減、`same_nl`。
- 教訓：道具の見張り（CBMCの前に置く物）は、記録先が消えたら止まるようにする。止めた試験の残りが回り続けて、ほかの計測を遅くした。


## 2027-01-02 23時50分 JST：第36回、前提の失効（#2677）

- 開始は #2136 issuecomment-8308060765、裁定は 8308117298。追加の提言への裁定は #2677 issuecomment-8308807089。報告は 8309409401（FとTの再判定待ち）。版は Evidence `9232b3891`。
- `cycle36/premise/`：失効は証明ごと、性質は残った証明で決める。CBMCの引数などは、知っている物だけを許す。Pank 3/3、誤りを重ねた24本と小さい例147本で、誤った「根拠がある」は0。
- `cycle36/rest/`：自分で書いた関数を、名前の一覧より先に見る。
- `cycle36/same_nl/`：Mの5問は不合格（合ったのは2問、誤った「維持」は0）。
- `cycle36/items/`：#2704 の例1つ。来る条件、命題、`usize` の幅が記録に無い。
- `cycle36/fewer/`：作りかけ。次の回。断られた版の行が1つも続かない原因を調べる所から。
- 教訓：代入の左側に空白がある形（配列の要素）を読み違え、要らない「情報不足」が3組に出た。正しい版で「言わない」事も、毎回全部の組で見る。
## 2027-01-02 23時 JST：外の証拠の結果と仮定（試作）、残りの仕事の2つ目の直し

- Evidence `383dfc799` の `cycle36/premise/`（`ledger.py`、#2677 issuecomment-8308062003、FとTの判定待ち）。CBMCの呼出しを横で見て、仮定、置き換え、上限、通らない検査を集め、意味は人が `meaning/*.json` に書く。P7が破れた版ではPankの3組ともP4が「失効」、直した版では言わない。Cは組2だけ失効。**動く事の証拠で、効き目の証拠ではない。**
- 教訓：本物の6組だけでは、仮定の見落とし3種類（1行に2つ、マクロの中、中身の無い関数）が出なかった。証拠を1か所ずつ悪くした小さい例で出た。弱い所は、人が「1つ前の時点」と書けば循環が通る事。
- 残りの仕事の試作は `dc494f39e`（issuecomment-8307860925）。Tは前の `2cca40404` を「採れます」、Fは同じ名前が別の値を指す形で不可、直して再判定待ち。教訓：名前は字ではなく、どの宣言を指すかで見る。


## 2027-01-02 21時 JST：残りの仕事を見せる試作と、比較試験の証拠への当てはめ

- 試作は Evidence `cycle36/rest/` （2cca40404、#2677 issuecomment-8306696698）。最初の版 d061f2c10 は、メモリの書換えが間に入ると「分かっている事」が嘘になり（F）、終わったブロックの名前を使った（T）。直して、FとTの再判定待ち。教訓：条件は、値を使う場所で聞く。乱数には書込みと引数の中の書込みを入れる。
- 比較試験のPankの3組（ `cycle36/premise/` 、issuecomment-8306716559）：流し直した証拠では、P7が赤でもP4が「続く」になる。足りないのは、証拠の結果と、仮定した性質。作者に書かせるだけでなく、 `__CPROVER_assume` から機械が読む案。
- 要らない再検査（線265、今428）：内訳は、断られた版126、ふつうの検査96、assume 206。案は2つ。(1) 断られた版では、自分と下で呼ぶ関数と型が変わらない行だけ「続く」。(2) 呼ぶ側が全部で満たす `assert` を、コンパイラに確かめさせて人の仕事から外す（問いは呼ぶ直前に置く。 `remaining.py` の callers と同じ）。CのコードやメモリがからむT固定の `level` は残るので、265に届くかは未定。

## #2698（v0.1の準備）：差替えの対照（2027-01-02）

- Evidence `1137160fd` の `cycle36/b_reuse/`。答えは `fb1d3bf69` で道具に流す前に固定（#2677 issuecomment-8304039023）、結果は issuecomment-8304056372。
- **今の道具は「動きが同じ」しか見ない。** 欄の意味（使った数から残りへ）が変わると、直し忘れた `grow` の「答え」を「続く」と言う。要約も前と同じなので、要約を見ても分からない。
- 要らない再検査の原因：要約の効果の並び順（並べ直せば `put2` は続く、確かめずみ）、欄の名前、Cとの約束に「結果の範囲」と「メモリを壊さない」の区別が無い事。
- **直した版：Evidence `4a515df29` の `cycle36/b/`**（issuecomment-8304179709、裁定は 8304064406）。「答え」の行は `same behaviour` か `unknown` で、「続く」にならない。同じ型に値を入れる関数が替われば、名前を並べて情報不足。人が書いた証明の引継ぎ（`pin`）にも同じ穴があり、直した。
- 63問は3組ともまだ不合格（A 10/26、B 17/21、C 0/16）。次の候補：効果の並び順と欄の名前で再検査しない、Cの約束を「結果の範囲」と「メモリ」に分ける、約束が消えた時に情報不足と言う。「続く」を広げる物は、Fの審査が要る。
- **その版は不可（F）。今の版は `9de682392`**（issuecomment-8304658408）。値を渡すだけの関数を見落としていた。値を入れる関数と同じ実行で動き得る関数の全部を数える。Fの案（上だけ）では、Cに預けた数を別の入口で使う形が残る。
- 対照は `cases.py`（63問、固定のまま）と `cases2.py`（65問、Cの裁定で証拠を足した物）の両方で数を出す。
- `9de682392` は、F「可」、T「採れます」。残り：欄、直和の場合、再帰する関数の改名と、型の追加で、要らない情報不足が出る（208組で22行。急がない）。

## 第35回（2027-01-02、#2677、完了。Cが `d594f51e` を採用、TとFは可）

- 試作：Evidence `4abe879a` の `cycle35/b/`（READMEが入口）。コンパイラは変えていない（main `755ffe8b`）。投稿は #2677 issuecomment-8298183004。Tは「採れます」、Fは「1か所直してから可」。**直した版は `d594f51e`**（issuecomment-8298916420）。入口への約束の文だけが変わる時に、誤って「続く」と言っていた。変える物の軸に「約束の文だけ」が無かった。
- 次の回：Tの208組で、関係ない変更の24行（fieldの改名、使わない型の追加、再帰の改名）。
- 数（T固定244組）：「続く」の誤り0、関係ない変更0/510、約束136/346、実装426/998（線265は未達。断られた版126と `assume` の待ち160だけで線を超える。次の回の線は「人が読み直す行」を提案）。
- 途中で見つけた誤り：先の呼出しが必ず止まっていた時、後の `assert` を誰も見ていない。戻らないかもしれない関数は、値が流れなくても数える。
- 試験の教訓：道具を壊す試験（mutants.py）は、規則を足すたびに、その規則を壊す1行も足す。今回は25のうち6を見逃していた。
- 設計の1枚（断った時に残りの仕事を見せる）：`FAILURE.md`、issuecomment-8298183304。実装は次の回。始めは `21d542b9`（診断のJSON）を今のmainに合わせる所から。
- T12（#2687 issuecomment-8298183608）：片方の道だけの約束も記録に残る。
- 第36回は「断った時に残りの仕事を見せる」試作から（設計は `FAILURE.md`）。
- 426と136は「要らない失効」の行数で、人が確かめ直す行の数ではない。人が読む分は、426のうち88（断られた版126、待つだけ172、静的な40を除く）。

## 第34回（2027-01-01 21:33 JST〜）：変更で失効した根拠（#2677）

- 道具とコンパイラの差分は Evidence `claude/project-thread-5wjbzu` の `cycle34/b/`（READMEが入口）。直した版は `3c91d4e7`、投稿は #2677 issuecomment-8282165919。
- 最初の版は、TとFが「続く」の誤りを合わせて5種類見つけた。自分の `check.py` は、正解の決め方が道具と同じ見落としをしていたので気付けなかった。**正解は、道具と違う考え方から作る。**
- 見落とした5種類：Cを通ってつながる入口、`assume` で先に走る `assert`、要約が同じ別の関数への差し替え、言語の語や要約の語と同じ局所の名前、証明のファイルそのものの書き換え。
- コンパイラの差分は、判定の後に新しいbranchでPRにする（`claude/project-thread-5wjbzu` には mainに無い `21d542b9` が残るので、force-pushしない）。

## 2027-01-01 JST 第33回：最後の版（main `5b1a13b0`）の表（#2568 issuecomment-8275697853）

- `HeapArray` は `struct` も `sum` も、本線、要約、保証状態の3つで同じ事実を使える。`ptr` は本線だけ。要約と保証状態は第34回。
- 道具は Evidence `cea7f885` の `cycle33/b/choose/`。`variants.py NEWLANGC OUTDIR [struct|sum|ptr]`。手で書いた記録の試作は消した（`8d86ff8a` にある）。
- 第34回で `ptr` の要約が入ったら、`variants.py … ptr` を流し、`changes-ptr.txt` と比べる。
- 未達を1つ見つけた：`ptr` を持つ `sum` と、`ref` か `span` を一緒に受け取る関数は、`P8-SIGNATURE-PRECISION` で断られる。
- `grounds.py` の失効は多めに出る（呼ぶ側が使わない範囲が消えても「変わった」と出す）。Fの審査はまだ。

## 2027-01-01 JST 第33回：要約の出力だけから根拠の続きを出す（#2568 issuecomment-8271312765）

- 道具は `cycle33/b/choose/grounds.py`（`8d86ff8a`）。PR 2668 の `01e8092b` と要約の差分（#2596 issuecomment-8271220097）で、`HeapArray` の変更11通りを流した。Fの審査はまだ。
- 考え方：呼ぶ側が要約だけで決まり、呼ぶ先の要約が前と同じか多くを言えば、根拠は続く。`if` の合流の記録は要らなかった。`follow.py`（手で書いた記録）は、もう主役ではない。
- 落とし穴：要約は引数を名前で言う。名前を入れ替えると、同じ文が別の意味になる。署名も比べる。
- 残り：`sum` を受け渡す `choose` は、中身の事実が要約に出ず、本体を開く。`ptr` は、`whole` と `domain` が要約に入ってから流す。

## 2027-01-01 JST 第33回：`choose` の共通の欄（#2568 issuecomment-8270122787）

- **訂正**：最初の6つには、`unchanged`（中身を書き換えていない。Mが指摘）と `domain`（外のDomainへの所属。Fが指摘）が抜けていた。無いと誤受理になる。今は8つ。教訓：値で受けた物への書込みは `effects` に出ない。「移した」と「変えていない」は別の事実。
- 8つの欄は、リンクを持たない型の持ち主だけに使う。リンクの先への書込みは、どの欄にも出ないため、型で決めて本体を開く（Fの反例、Cの裁定 #2596 issuecomment-8270451017）。
- 8つの欄（`from`、`whole`、`rest`、`facts`、`unchanged`、`domain`、`effects`、`unknown`）を、本線、要約、保証状態で共有する提案。条件は運ばない。合流の所で、ひとそろいの新しい所有者として発行し直す。採否はPとC。Fの審査はまだ。
- 測定と道具は `claude/project-thread-5wjbzu` の `cycle33/b/choose/`（`332cf89d`）。`follow.py` は手で書いた記録28通りで試しただけ。Pの記録が出たら、コンパイラの出力だけで流す。
- `HeapArray` の合流は、新しい番号と、範囲と長さの幅だけを持つ（`join_copy_packages`、`join_bounds`）。生かしたままの選択8個が0.02秒。`ptr` は2個で断る（main `a674fc06`）。
- 落とし穴：ptr、Allocation、Domainを欄ごとに合流すると、別々の元の組合せが通りうる。
## 開発主体の移動に伴う引き継ぎ（第32回）

- レビューの次の基点は実main `a674fc068420426734ee92a248e8a60274f27a66`。#2660の直接端末消費と#2661の通常列末尾の明示Returnを部分採用し、関数を越えるd4/s5は残った。次の候補では条件・実元/現世代・結果投影・相方の終了・残る状態を同じ正常退出で照合し、貸出し・外部書込み後の旧前提の失効を確認する。選択された実値をcalleeとcallerの境界で維持できるかがレビュー点。通常のraw要約は公開5本で `answered=0`。 [Bの固定証拠](https://github.com/wakairo/NewLang_Evidence/blob/2a338a9e657484fc668f68671d7ec0e97637cdca/cycle32/b/assurance-state/README.md) · [正式な締め](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8269486499)
- 比較パイロットの採点を完了。直接SNAPSHOTの失敗時保存を落としたケース `1c.5` は、`__wrap_free` がエントリ終端の後片付けを最後の操作へ帰属する問題。最後にSTATEを加えた診断は同一C候補で8/8成功。次の基盤レビューでは `pilot_out` までの操作内の資源と終了時の解放を区別し、途中失敗時の旧資源解放を検知する陰性と、正しい後片付けを許可する陽性を両言語で固定する。 [採点報告](https://github.com/wakairo/NewLang_Evidence/blob/14ecc0a3c2348903be86012603babdcb4ebaf928/cycle32/v/pilot-runs/cycle32-owner-pilot-01/REPORT.md) · [追試と再現手順](https://github.com/wakairo/NewLang_Evidence/tree/14ecc0a3c2348903be86012603babdcb4ebaf928/cycle32/v/pilot-runs/cycle32-owner-pilot-01/audit)
- G3を裁定するときは実書込みと公開状態を別々に確認する。C変更版ではマーカー前故障の指定を無視するRETIREが旧世代を失うソース反例。Pank変更版には比較対象の世代保存処理がなく、静的検査の成功はG3の代用にできない。 [独立採点の記録](https://github.com/wakairo/NewLang_Evidence/tree/14ecc0a3c2348903be86012603babdcb4ebaf928/cycle32/v/pilot-runs/cycle32-owner-pilot-01/audit)

## 第32回 · 一つの所有者の事実を保証状態・通常検査・要約で照合

- 固定実main `e3295614` を新規にビルド。公開6本の実測はptr外部u8の合流結果を `let` で使う形3/3（P13）、各腕で閉じる形0/0、ptrループ内呼出し0/3（P13）。値は通常CHECK/C17の終了値。HeapArray対照3本は0/0。拒否時は既存出力保持・新規出力なし。3本の外部入力対照で条件両辺×二確保の成否4配分×厳格C17とASan/UBSanの実行48/48、値と実解放順が一致。拒否した候補のnativeは観測不能。 [固定証拠](https://github.com/wakairo/NewLang_Evidence/blob/2a338a9e657484fc668f68671d7ec0e97637cdca/cycle32/b/assurance-state/README.md)
- 一つの到達辺で条件・実元と現世代・結果投影・他方の終了・残る状態を対応させる。確保失敗に所有責務を与えない。状態は命題・前提・旧証拠・解析・観測の独立した欄を持ち、旧証拠の失効と精度不足を両方記録できる。現行 `--audit-summaries` は公開5本で `answered=0`。外部証拠には実版・仕様・ABI・適用範囲と別の照合手段が要る。この調査で通常コンパイラの実装は変更していない。
- Vの第32回比較設計を独立レビュー。両言語の自然な構造と二停止条件・二独立採点・著者提出物のみを採点する扱いを確認。実書込みはACSL `assigns` の終了状態だけから認めず各store・calleeの対応を求める。両側で論理確保と実割当てを照合する。採用版で二世代の所有状態を正規入口から検査することは、実施前の条件。

- 同等保証比較のパイロット用に共通C ABI、動的な資源・永続列事象の観測、厳格C17/ASan/UBSanの機械採点を実装。sealed seedと期待値は採点ホストに保持し、ケース入力だけを隔離workerへ順次渡す。依存欠落・直接不一致・観測不能を個別に保存。独立C小片のOCI実行、PankのCHECK/生成と両ネイティブ構成、構文誤りの100分母維持を鍵なしで確認。 [ドライバと採点器](https://github.com/wakairo/NewLang_Evidence/tree/13670564929104d8c85c694b83cad7ea1412e03a/cycle32/v/pilot) · [準備証跡](https://github.com/wakairo/NewLang_Evidence/tree/archive/cycle32-v/cycle32/v/pilot/preparation)

## 第31回 · 選択した所有者の証拠を通常CHECK・C17・要約で使う案

- **実main `677dd17f` の公開対照。** 選択を `let` で受けて閉じる n1/n2 と、実行時条件の v9 は通常CHECK 0、名前付きC17 3（`P13-JOIN-PRECISION`）。関数内で二つ開いて選択を戻す n3 は両方3、着目するIFをヘルパーに置いた n4 は両方0。n5の `f` は未呼出しなのでC17本体の対照から外す。n1–n5のHeapArray版は両方0。公開例を開発用対照とし、暫定の範囲判断はMの裁定に従う。 [オーナー指示 §§1・4](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8241379955) · [原本と派生](https://github.com/wakairo/NewLang_Evidence/tree/0de5b3211d337cfe7bde315388e2d8793c223b55/advisor-probes/compiler-677dd17f) · [公開結果](https://github.com/wakairo/NewLang_Evidence/blob/0de5b3211d337cfe7bde315388e2d8793c223b55/advisor-probes/compiler-677dd17f/results.txt)
- **合流で落ちる証拠。** 二つとも確保できた場合、真辺は元Aを結果へ移してBを閉じ、偽辺は元Bを結果へ移してAを閉じる。成功しなかった確保には終了責務がない。通常IFの汎用合流は非Copy結果に同じ分岐前の値IDを求める。`choose_owner` による再検査は各辺に後続を適用できるが、個々の試行を破棄して一つの道筋のartifactを再作成する。再度の所有者選択は `CONTROL-PATH-LIMIT`。通常CHECKとC17は意味検査入口を共有し、C17では封印済みの辺と結果を検証する。`P13` は意味検査の診断。公開診断がどの再読取り・要約迂回から選ばれたかはソース照合の範囲外。 [通常合流](https://github.com/wakairo/NewLang_Compiler/blob/677dd17f97d34cbd6e2dc51e4d7571594906e103/src/semantic_check.c#L14479-L14575) · [再試行](https://github.com/wakairo/NewLang_Compiler/blob/677dd17f97d34cbd6e2dc51e4d7571594906e103/src/semantic_check.c#L22992-L23019) · [CLIの読取り](https://github.com/wakairo/NewLang_Compiler/blob/677dd17f97d34cbd6e2dc51e4d7571594906e103/src/main.c#L7084-L7139) · [診断選択](https://github.com/wakairo/NewLang_Compiler/blob/677dd17f97d34cbd6e2dc51e4d7571594906e103/src/main.c#L7458-L7535)
- **n4の対照。** 通常の `custody_outcome_signature` では元を追跡でき、二つの所有者を返し得るIFの各辺について、結果に残る元と他方の終了を検査する。実呼出しで確定したBoolと同じ辺を再生し、C17側は選択値、タグ、payloadの元を再照合して両辺を検査する。本体が元を受け取るこの経路は、二字段の根を要求する旧 `nl_owner_choice_signature` と区別する。 [署名と通常の選択](https://github.com/wakairo/NewLang_Compiler/blob/677dd17f97d34cbd6e2dc51e4d7571594906e103/src/semantic_check.c#L1576-L1593) · [辺の選別](https://github.com/wakairo/NewLang_Compiler/blob/677dd17f97d34cbd6e2dc51e4d7571594906e103/src/semantic_check.c#L14423-L14476) · [元と終了](https://github.com/wakairo/NewLang_Compiler/blob/677dd17f97d34cbd6e2dc51e4d7571594906e103/src/semantic_check.c#L1906-L1953) · [C17の証拠](https://github.com/wakairo/NewLang_Compiler/blob/677dd17f97d34cbd6e2dc51e4d7571594906e103/src/c17_copy_call_internal.h#L2113-L2167) · [旧経路の適用条件](https://github.com/wakairo/NewLang_Compiler/blob/677dd17f97d34cbd6e2dc51e4d7571594906e103/src/allocated_node.c#L165-L207)
- **最小の規則と確認。** 認証済みの正常辺ごとに、評価済み条件、結果の投影先と元の現行世代、移した権利、閉じた責務、残るframeを一組で運ぶ。後続の `let`、呼出し、MATCHにも同じ経路の証拠を渡し、Returnは関数退出へ渡す。全到達辺でcloseまたは移送が一度であることを確かめ、残るframeと証拠が一致した辺をまとめる。CHECKとC17で同じ事実を検証する。直接、ヘルパー、入れ子と短絡、MATCH内外を公開対照で比較し、厳格C17の正常実行では二確保の各成功・失敗組の確保・解放対応を数える。仕様負対照はCHECK／名前付きC17の拒否と既存出力保全を照合する。MのDeferredは個別に記録し、採否は固定候補に対する独立試験で判断する。
- **副線2。** 現行の `Relation` は区間・同値・順序・tagを収集する。条件付きの元、世代、長さの欄がない。IFと同じ証拠を公開可能な引数・結果の投影へ写し、世代を呼出し側で照合する。効果の完全性も検証し、情報の欠けた要約は証明に使わない。別processの本体なし通常CHECKとC17、入れ子の呼出しと再帰が確認点。条件1・2・4・8で独立な条件と同じ所有者に絡む条件を分け、保存バイト数と情報不足で証明できない呼出し数を測る。第30回のfixture専用射影には通常コンパイラの別process読込みの実証がない。 [Relation](https://github.com/wakairo/NewLang_Compiler/blob/677dd17f97d34cbd6e2dc51e4d7571594906e103/src/function_summary_internal.h#L21-L31) · [抽出](https://github.com/wakairo/NewLang_Compiler/blob/677dd17f97d34cbd6e2dc51e4d7571594906e103/src/function_summary_internal.h#L475-L517) · [既存射影の境界](https://github.com/wakairo/NewLang_Evidence/blob/77f7c921d7a1a951d3115329e7d8c82d4bfdaa78/cycle30_m/projection/compiler-bridge/README.md)
- **比較試験のC側。** 同じ対象入力・ABI・失敗条件・保証を両側で固定し、実装前に正の参照で証明手段を確かめる。各前提を共通契約または呼出し元から導出し、証明不能な前提追加は要件未達として記録する。静的証明・境界の全列挙・動的試験は、各結果が保証できる範囲を明記する。

今回のBは公開入力・結果と固定ソースの読取り。コンパイラの変更や再実行はしていない。

## 第31回副線1 · 区間台帳の実変更での個別保証

- 公開保全から復元したPank試行27・28・29・52は、候補バイトと両記録のSHA-256が一致。27→28のヘルパー抽出では、二つの用途が共有する加算の `arg` の上限が通常CHECKで使えなくなった。28は `USIZE-ADDITION-PRECISION` でCHECK・Cライブラリ生成ともに3。両用途のレコード範囲は元のガードから個別に維持できた。29は `arg < 256` を明示して両用途を再証明し、52も保持。10義務は維持5、再証明2、失効2、不明1。誤維持は0/2用途（共有式1箇所）。不明は28のnative観測。 [公開保全](https://github.com/wakairo/NewLang_Evidence/tree/da4bb543a3db8a3dedcf058b48ce3db2e555cf03/cycle31/c/experiments/cycle30/recovery-ledger)
- 実験時WSLの実行ファイルとSHAが異なる、同じ `e165edcd` の公開較正版で再実行。27・29・52は厳格C17とASan＋UBSanの各構成で公開21/21（27シナリオ、1,974観測）。契約から手で期待を定めた18実行・204観測も一致した。28の生成拒否では既存C・ヘッダーをバイト単位で保全し、新規先を作らなかった。個別のソース照合と実行をCへ共有した。 [較正版の根拠](https://github.com/wakairo/NewLang_Evidence/blob/da4bb543a3db8a3dedcf058b48ce3db2e555cf03/cycle31/c/experiments/cycle30/recovery-ledger/kit/VALIDATION.md)

## 第30回 · 通常Boolの合流で所有者と長さを結ぶ案

- 固定 main `e165edcd` の公開A2・B4を読取り。A2は `keep(Two{a,b},false)` の戻り、B4は `grow` の通常MATCHの `Grown{data,ok}` が対象。`join_bounds` は長さを区間の包に広げ、積の字段を別々に合流する。`keep_common_length` は分岐前の同由来の長さだけを残す。B4の `try_heap_array` はSomeのpayloadへ `length_value` を積む。`function_match` → `checked_match` → `join_normal_arms` と進み、`join_copy_packages` と `unknown_product_member + join_bounds` の両経路がある。既存のframe照合を通した後、`keep_common_length` に隣接する結果合流が両経路を覆う。 [長さの合流](https://github.com/wakairo/NewLang_Compiler/blob/e165edcdaee105632f821ff88d74baec78dddc5b/src/semantic_check.c#L12280-L12324) · [通常MATCHの結果合流](https://github.com/wakairo/NewLang_Compiler/blob/e165edcdaee105632f821ff88d74baec78dddc5b/src/semantic_check.c#L19070-L19109)
- **Pへの案。** A2は実引数で真偽が確かめられたIFの正常結果だけを選び、両腕の所有者・退出検査とC17の実行時分岐を保つ。B4は同じ入口・正常辺から、結果Boolの投影先と真偽、結果ownerの投影先・実元・世代、対応する長さ、終了責務を結び付ける。`Grown` の分解と正規の移送を越えて対応を保ち、同じBool値のガード下で、その値を取り得る全辺が証明した共通下限だけを使用する。別のBool、置換したowner、終了した貸出し、root世代の不一致では旧証拠を使わない。全長spanはrootの `length_value` を引き継ぎ、subspanには独自の範囲を使う。C17も `nl_integer_replay_span_element_range` から通常CHECKと同じ問合せを使うため、実際のガードとownerの対応をそこで再照合する案。 [IF結果](https://github.com/wakairo/NewLang_Compiler/blob/e165edcdaee105632f821ff88d74baec78dddc5b/src/semantic_check.c#L14606-L14628) · [全長span](https://github.com/wakairo/NewLang_Compiler/blob/e165edcdaee105632f821ff88d74baec78dddc5b/src/semantic_check.c#L7432-L7453) · [C17の再照合](https://github.com/wakairo/NewLang_Compiler/blob/e165edcdaee105632f821ff88d74baec78dddc5b/src/c17_copy_call_internal.h#L3232-L3266)
- **既存の線形検査を使う代案は未実測。** `linear_truth`、`linear_choice` は同じ合流の複数の値を辺ごとに扱う。`ValuePart` が辿るCopy積の字段に加え、認証済みの積・HeapArrayから長さへの投影を `find_part` と `linear_given` で往復できれば、同じ対応をCHECKとC17で使える可能性がある。要約は引数・戻りの公開可能な投影と条件へ写す。負対照はA2の `true`、B4の失敗腕、成功腕の長さが4、Boolの再束縛、別owner、短いsubspan。添字6はどれも境界を越える設定にし、通常CHECKと名前付きC17の拒否・出力保全を照合する。確保失敗時は元ownerだけが終わる経路をnativeで数える。 [字段経路](https://github.com/wakairo/NewLang_Compiler/blob/e165edcdaee105632f821ff88d74baec78dddc5b/src/integer_guard.c#L279-L304) · [線形検査の共通入口](https://github.com/wakairo/NewLang_Compiler/blob/e165edcdaee105632f821ff88d74baec78dddc5b/src/integer_guard.c#L4670-L4709)
- **所有者直和の読取り。** m3の同型relayは `transport_relay_source` がMATCHを弾く。m4は異名義のため同型relayにも `custody_outcome_formal` の同型条件にも入らない。両例は実payloadのAllocation・root世代・Backing・Domainを出力tagへ一度移し、空腕では発行しない形として、各入力tagと実引数で照合する案。h07は `Opened` の移送に加え、`NoRoom` と早期 `Rejected(v)` を別々に保持する必要がある。現行の `join_custody_returns` は早期Returnが同じpayloadなしtagの場合に限る。提案はいずれも未実測。 [relayの定義](https://github.com/wakairo/NewLang_Compiler/blob/e165edcdaee105632f821ff88d74baec78dddc5b/src/semantic_check.c#L23569-L23623) · [出力型の資格](https://github.com/wakairo/NewLang_Compiler/blob/e165edcdaee105632f821ff88d74baec78dddc5b/src/semantic_check.c#L1573-L1585) · [Returnの合流](https://github.com/wakairo/NewLang_Compiler/blob/e165edcdaee105632f821ff88d74baec78dddc5b/src/semantic_check.c#L15017-L15076)

## 第29回 · 配列アクセスの保証根拠と条件付き所有者の保存要約

- **監査保証の段階Cは、固定 main `4b8cfdd8` の `sample` の配列アクセス1件で観測した。** 読取り計装は範囲問合せ、真の腕のガード、値・参照元・世代を記録した。ガードを `true` にした別対照では同じアクセスが拒否された。6変更では、無関係な関数と同値なガードは再CHECKで維持（0/0）、添字・配列・境界の変更は `SPAN-ELEMENT-BOUNDS` で失効（3/3）、C側の契約ファイル変更は `unknown`（0/0）。基線ログだけを欠落させた分類対照も `unknown`（基線の0/0を使用）。各組は通常CHECK／名前付きC17公開。公開成功版は厳格C17でコンパイルした。保存根拠の再利用、一般の依存抽出、C呼出者の初期化の検証は今後の確認範囲。 [Cの報告](https://github.com/wakairo/NewLang_Evidence/blob/d840e66a4e5b9f256e387f26b43e4cfabb969549/cycle29/c/assurance/REPORT.md) · [判定原表](https://github.com/wakairo/NewLang_Evidence/blob/d840e66a4e5b9f256e387f26b43e4cfabb969549/cycle29/c/assurance/results/outcomes.tsv)
- **保存要約は専用の単一確保 `HeapArray<u8>` プロファイルで段階1〜6。** 通常CHECKを通った定義から専用試作器が525バイトのJSONを保存した。`Same` は元の長さ4、`More` は新規の長さ8で旧所有者を終了し、両腕とも返した所有者の終了責務を持つ。本体とコンパイラのない別プロセスで、添字6を `More` で受理し `Same` で拒否した。通常 `--audit-summaries` の `grow` 行にはこの相関が出ず、通常CHECKには保存要約を読む入口がない。 [Cの報告](https://github.com/wakairo/NewLang_Evidence/blob/d840e66a4e5b9f256e387f26b43e4cfabb969549/cycle29/c/summary/REPORT.md) · [隔離結果](https://github.com/wakairo/NewLang_Evidence/blob/d840e66a4e5b9f256e387f26b43e4cfabb969549/cycle29/c/summary/results/isolated.tsv)
- **要約を用いた段階7・8は未検証。** 厳格C17、確保失敗注入時の解放、負例の名前付き出力保全は通常の本体あり経路の結果。通常CHECKでは `sum` と `guard_len` が受理、A2のインライン形、B4の `bool` 形と呼出しなし版、`BAD_sum` が境界診断で拒否された。525バイトの要約試作がA2/B4を通した証拠や、別実装への差替え結果はまだない。9回の中央値3.572／72.690 msは別プロセスの壁時計で、専用側はPython起動を含む。 [通常CHECK](https://github.com/wakairo/NewLang_Evidence/blob/d840e66a4e5b9f256e387f26b43e4cfabb969549/cycle29/c/summary/results/ordinary.tsv) · [実行列](https://github.com/wakairo/NewLang_Evidence/blob/d840e66a4e5b9f256e387f26b43e4cfabb969549/cycle29/c/summary/results/native.tsv) · [計時](https://github.com/wakairo/NewLang_Evidence/blob/d840e66a4e5b9f256e387f26b43e4cfabb969549/cycle29/c/summary/results/elapsed.tsv)

## 第28回 · 監査保証の試行 A・B

### C の実測

- 固定 main `0a4864c9` のセンサー例（約20行）。試行Aの基線は約6.3 KB・壁時計0.27秒、試行Bの変更版は約7.4 KB・0.26秒（基線キャッシュあり）。旧18〜21分・約15 KBとの比較は保留。固定版の照合は変更入力なし。差分対照は `sample` の空判定を除くソース変更1点で、両版とも同じ外部契約を使用した。`put` の停止項目は再確認に戻り、`extern sensor_read` の要確認は `fill` から `sample` まで伝播した。固定した基線記録から1項目欠落させると終了2・`unknown`・再利用対象0。 [固定報告・再現](https://github.com/wakairo/NewLang_Evidence/blob/95ad51c3bcea6024895511eaaad66237375d7251/cycle28/c/assurance/REPORT.md) · [実測JSON](https://github.com/wakairo/NewLang_Evidence/tree/95ad51c3bcea6024895511eaaad66237375d7251/cycle28/c/assurance/results)

### B の裁定

- A・Bは小対照で観測できた。段階Cへの判定は保留。同じコンパイラ実体の通常 `--check` は両版とも終了0。`--audit-summaries` は関数の前提・効果・関係と呼出しの照合、`--trace-definition-proofs` は定義ごとの試行を出す。個々の保証項目が実際に使った事実と、その供給元を公開CLIから取得する証拠が足りない。版の一致、関数の不変、再CHECKの成功はそれぞれ観測として記録する。 [通常CLI](https://github.com/wakairo/NewLang_Compiler/blob/0a4864c91a5b9d7176f55df9ffaa9de554be9e1d/src/main.c#L49-L85) · [段階の定義](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8213466957)
- 範囲保証1件に、操作位置と対象、長さ・添字の供給元、成立する分岐／正常出口、実呼出しと仮引数の対応、途中効果と別置・貸出し・領域世代を結ぶ。実行時 `assert`、作者の `unchecked`、C呼出者の生存・初期化・必要長は残る条件として示す。固定したソース、コンパイラ実体・SHA、仕様とErrata、外部契約、設定・道具に結び付け、供給元の欠落・変更を解決できなければ該当保証を未確定に戻す。 [供給元の公開例](https://github.com/wakairo/NewLang_Compiler/issues/2568#issuecomment-8171629657)
- 次の最小対照は、静的な添字アクセス1件と無関係な項目1件。版と設定を固定して、同じ上限を保つ変更と、使った上限だけを `< len` から `<= len` に弱める変更を比べる。前者では保存した根拠を照合して維持、後者では依存する保証を失効させる。別にその根拠の記録だけを欠落させ、コンパイラが受理しても独立照合は `unknown` とする。結果は保証項目単位で照合し、通常CHECK、コンパイラが出した根拠、独立照合の判定を記録する。今回のBの実行は固定2入力のCLI確認まで。

## 第27回 · 未確定所有者を運ぶ通常の直和

- 固定main `c7881021` の公表18組は、Mの裁定でptr側18本が版内、HeapArray側は15番の直和のwhole loan／replaceを除く17本。基線はptr 6/18、HeapArray 17/18。Pの固定 `dfcf765` とその子 `814708be` の記録では、後者のptr側は両入口11/18。残る合法例は04・07・08・09・12・14・16。同条件の17組では10/17対17/17。BはソースとPの記録を読み合わせた。独立判定は別。 [Mの個票](https://github.com/wakairo/NewLang_Evidence/blob/1262dcebdb18302bdf9ef4147f77d9d3fcee59fc/cycle27_m/pair-scope.tsv) · [全体移転](https://github.com/wakairo/NewLang_Compiler/commit/dfcf765875000346950dad134c30d3ecf0426c5f) · [消費MATCH](https://github.com/wakairo/NewLang_Compiler/commit/814708be91fd515ece890a2a943313bf0f3f2136)
- HeapArrayは全体を一度移し、`try_heap_array` の長さと合流のpayload factsをtag別に保存し、消費MATCHで選択した実payloadを使う。ptr側もこの通常の直和の流れを再利用し、成功tagに発行元・Allocation／BackingRegionと全範囲、live rootと世代、governing Domain、貸出し・依存・終了責務を一緒に持たせる。失敗の `Failed(u8)` は実Copy値を保持し、新しいownerの責務は持たない。型から作った値や同じ数値IDで実元を代用しない。C17は同じ検査済みtag/arm/payloadを下ろす。 [HeapArrayの発行](https://github.com/wakairo/NewLang_Compiler/blob/c7881021ab61c7154c15f9a3f8b850da4ad28a8e/src/semantic_check.c#L4507-L4549) · [tag別の事実](https://github.com/wakairo/NewLang_Compiler/blob/c7881021ab61c7154c15f9a3f8b850da4ad28a8e/src/semantic_check.c#L12144-L12176) · [実元の照合](https://github.com/wakairo/NewLang_Compiler/blob/814708be91fd515ece890a2a943313bf0f3f2136/src/typed_owner.c#L358-L431)
- `dfcf765` のように今回の発行だけを比較から投影し、外側のownerとframeを照合する。独立が証明できる間は結果ごとに保持し、相互作用する操作でだけ辺を突き合わせる。07はtag別payloadの一般則、04は入口・全退出で反復内の実ownerが閉じてCopyカウンタだけが後退する既存のframe検査。08・09・16は通常合流とReturnを分け、16の先行解放は実効果として残す。12・14は実引数と出口に基づき、追加Copy引数、元ownerの全体返却と終了を照合する。現在の空variant、ループ外、単一引数の形への依存を、この証拠に置き換える案。 [現行の失敗側と投影](https://github.com/wakairo/NewLang_Compiler/blob/814708be91fd515ece890a2a943313bf0f3f2136/src/semantic_check.c#L18737-L18801) · [ループなどの入口制約](https://github.com/wakairo/NewLang_Compiler/blob/814708be91fd515ece890a2a943313bf0f3f2136/src/semantic_check.c#L19168-L19199) · [終端の署名](https://github.com/wakairo/NewLang_Compiler/blob/814708be91fd515ece890a2a943313bf0f3f2136/src/semantic_check.c#L1534-L1542)
- 受入れの対照は固定18組の通常CHECK・C17・値と確保失敗各位置の実owner終了、同時／逐次1〜3の時間とメモリ。旧13の実行時条件は公開14番の真固定と別に見る。反復を越える未確定ownerや別originのlive-root結果は別の判定範囲として残る。 [オーナー方針](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8209664190) · [Mの台帳](https://github.com/wakairo/NewLang_Evidence/blob/1262dcebdb18302bdf9ef4147f77d9d3fcee59fc/cycle27_m/README.md)

### 第27回追記 · 片腕だけReturnする直接MATCH

Mは `inline-return-one.nl` を実装下限内と裁定し、Cは旧09の直接MATCHに属する退出別の残件として受理した。固定 `557e8443` では通常CHECK・名前付きC17とも `CUSTODY-MATCH-CONTINUATION`、既存出力は保持。18組の集計は従前の分母。今回のB作業は固定ソースの読取り助言で、コンパイラのソース変更はなし。 [M裁定](https://github.com/wakairo/NewLang_Evidence/blob/9c9581d66e2711dcf87f58f6e26dd9ed2c8d765e/cycle27_m/supplement/README.md) · [Cの残件と採用条件](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8211175317)

- `checked_match` はscrutineeを一度消費し、選んだtagの実payloadと責務を腕へ渡す。FullのReturnでは元のroot・Domain・backingの一度の終了を、保存した退出状態で照合する。 [腕ごとの責務検査](https://github.com/wakairo/NewLang_Compiler/blob/557e84431a1cc651b0e451183433fa53c7e5d4ed/src/semantic_check.c#L20480-L20515)
- `join_normal_arms` は正常辺だけの値・外側状態を運ぶ。唯一の正常辺にもavailability、frame、現在値の照合を適用する。この入力のMATCH結果はEmpty腕の `u8(0)`。 [正常辺の合流](https://github.com/wakairo/NewLang_Compiler/blob/557e84431a1cc651b0e451183433fa53c7e5d4ed/src/semantic_check.c#L18975-L19075)
- Returnは認証済みの腕から対象関数の退出へ一度投影し、結果型・依存・呼出し元への効果を確認する。`branch_exit_evidence` の現行のCopy sum側の入口と、C17側の正常合流・退出の検証を一緒に照合する。 [関数退出](https://github.com/wakairo/NewLang_Compiler/blob/557e84431a1cc651b0e451183433fa53c7e5d4ed/src/semantic_check.c#L14820-L14887) · [C17検証](https://github.com/wakairo/NewLang_Compiler/blob/557e84431a1cc651b0e451183433fa53c7e5d4ed/src/c17_copy_call_internal.h#L2432-L2457)

## 第25回 · 特殊ループの先行走査と除算の注意

- 実main `34a0c9ef` で、登録済みbodyを関数単位の判定前に揃え、`may_specialize` が構文全体を走査することを確認。実呼出しで選ばれるbodyはその登録済みbodyか、循環用・呼出し要約用のループを含まない合成body。実選択3種の局所条件は候補を減らし、stutter内の合成Breakはstutter選択後。固定版で先行走査外から特殊経路を通常判定へ入れる呼出しは見つからなかった。表の48比較を再集計し、特殊経路98回・判定中の突入と特殊経路起因の取消し各0回を確認。広い探索を伴う拒否の取消しは別に維持する。特殊経路廃止の条件は通常経路による実発行・退出、所有権、失敗時の状態、費用の照合。 [B短報 #2628](https://github.com/wakairo/NewLang_Compiler/issues/2628#issuecomment-8188328504)
- `h1` の最初の棄却試行ではcallback一度、条件への帰属なし。除算の前提を満たした3照会は `fits=1, contradicts=0, unentered=0`。callback登録と実行、算術証明と到達性を分ける。定義の棄却試行から通知を拾わない。原本・除数ガード対照は定義CHECK成功で、mainのないファイルのC17は入口で拒否。main付き原本のC17成功と、到達可能にした対照の両入口での除算拒否を確認した。演算位置の注意を選ぶなら、閉じたloopの初期状態・全後退辺を覆う到達証拠を採用した演算に結び付ける。 [B短報 #2611](https://github.com/wakairo/NewLang_Compiler/issues/2611#issuecomment-8188337570)
- C RELEASE範囲でソースと公開観測の読み合わせを実施。ビルドは再実行していない。 [観測差分と原ログ](https://github.com/wakairo/NewLang_Evidence/tree/6d8c539a633f6350e4539982e34d5186336d5145/cycle25/c-open)

## 第24回 · 到達しない計算の注意（#2611）

- 固定 `a7d6f11a` の `h1` は通常の定義／ループ検査。初回 `break` 後は除算に達せず、CのCHECKと通常C17は注意なし、厳格GCC O0/O2で引数0・5ともに1。#2612は矛盾するガードを特定できないときに直近の条件を指す処理を外した。 [Cの固定結果](https://github.com/wakairo/NewLang_Compiler/issues/2611#issuecomment-8182444541)
- Cの追観測では本文3試行とも `/` の初期評価は `UNPROVEN`、早期受理と区間は偽、線形検査は `fits=1`。通知は最初の棄却試行だけ（`loop=1, found=NULL`）。最後に使った関係が通常事実か到達不能由来かは未確定。位置つき通知は採用回で到達不能による前提免除が確認できる場合に限る。最初の通知へのspan追加だけでは原本を直せない。 [根拠と通常対照](https://github.com/wakairo/NewLang_Evidence/blob/d32775bfcec4ca422bd79c9778b8fd2f0ff44ff4/cycle24/b-unentered/README.md) · [短報](https://github.com/wakairo/NewLang_Compiler/issues/2611#issuecomment-8182672564)
- #2628では通常経路の正例12本と先頭拒否4本が一致。全経路の実発行・退出と所有権・失敗時・費用、および事前判定後の取消しの通常対照は未確定。二つの守りを維持する。 [Cの実測](https://github.com/wakairo/NewLang_Compiler/issues/2628#issuecomment-8182441816)

## 第23回 · 所有者入りの積を返すループの合流（Cによる引き継ぎ）

- Bは #2630 の初回固定 `5eca7408` で、組み直した積を返すBreakが通常の `join_copy_changes` を迂回し、外側のraw backingの同一性だけでは内容の合流を代替できないと指摘。Cはその候補をHOLDにした。実行での不一致は未確認。 [保留の裁定](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8176810584)
- Pは共通の合流経路を復帰。実Domainと退出責務の照合を維持し、書いた値をBreak後に読む対照を恒久化した。Cの修正版 `0c37dfa921fb46b129a5527a30c63719168f0b2b`／tree `e195562450c03191ed10649228ffbf0c73ebf5d6` は重点7/7と通常のエラー経路を確認。修正版の独立審査はFへ再依頼。 [修復の固定証拠](https://github.com/wakairo/NewLang_Evidence/tree/8a626630d88b887a6805ba2722a5a1b5e757cef2/cycle23/p-conformance/owner-raw-break) · [再開条件](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8177003603)
- Bの追確認は実行環境の認証が必要となったため、Cが公開の根拠と引き継ぎを記録した。初回候補と修正版の判断は別に扱う。

## 第22回 · 添字の供給元と保証差分（固定 main `fb131b48`）

- V の `lookup` では、空判定を抜けた辺の `0 < Lcall`、`last_index` の正常出口の `upper < Lcall`、読取りに入る辺の `index <= upper`、途中の `record_index` の完全な効果と実引数の別置を使う。最後の行は同じ貸出し、root の世代、span の範囲と長さが読取りまで続くことに結び付ける。長さや内容が戻った場合も、生存と世代は別に証明する。M の `choose` では戻りの関係を `Some` の出口に限る。 [M](https://github.com/wakairo/NewLang_Compiler/issues/2596#issuecomment-8171296211) · [V の小例](https://github.com/wakairo/NewLang_Evidence/blob/948d5386a94b950aa408c5028ec8476ff9397791/v2568/audit22/pilot/RESULT.md)
- 欠けた相対上限なら `last_index`、欠けた途中効果なら `record_index` の実呼出しを開く。保証差分にも、アクセス、供給元と定義版、実仮引数・別置、分岐と正常出口、貸出し・root 世代・範囲、成立に使った前提を結び付ける。変更した効果が同じ別局所に限られると確認できれば、無関係な依存を再利用する。上限が `len` へ変わったら読取りの保証は失効し、効果が欠落したら該当 call と読取りを未確定に戻す。外部の生存・初期化契約は残す。既存 `assurance.py::compare` の本文と到達関係の照合から、成立に使った事実の照合へ狭めるための一例。 [Compiler 側](https://github.com/wakairo/NewLang_Compiler/issues/2596#issuecomment-8171618136) · [監査差分](https://github.com/wakairo/NewLang_Compiler/issues/2568#issuecomment-8171629657)
- `SUMMARY-PREMISE` は合成本体の引数束縛後、要約効果の適用前に出る。局所再検査で元 call の実体を適用するなら、実引数の二重評価を避け、checked node・world・再利用結果が試行と混じらない状態を確保する。供給辺が不明な後段診断や局所で戻せない試行は従来の実体検査に委ねる。終了値は累積値表に残るため、V07 の最大保持値数、実体を開く call と理由、取消し・展開の予算を別に測る。V07 原本の CHECK・通常 C17・native 実値と B19 の本来の拒否で判定する。 [前提照合](https://github.com/wakairo/NewLang_Compiler/blob/fb131b48afbc9c6a2be9b7e0b4d6024c307fbc79/src/told_call_internal.h#L145-L167) · [値の終了](https://github.com/wakairo/NewLang_Compiler/blob/fb131b48afbc9c6a2be9b7e0b4d6024c307fbc79/src/semantic.c#L1047-L1060)
- B は固定ソースと公表実例を照合した。V の2,195行候補は帳票と 265,440 セントを確認済み。汎用の依存抽出、同契約の独立 C・形式検証、4条件の評価、局所化による費用差はこの調査では未測定。 [題材](https://github.com/wakairo/NewLang_Evidence/blob/948d5386a94b950aa408c5028ec8476ff9397791/v2568/audit22/candidate/README.md)

## 第21回終了時の引き継ぎ（2026-12-29、開発主体の移動）

**状態**：Track Bの作業は全部終わった所で止めた。途中の変更、push していない物、開いているPRは無い。mainは `fb131b48`。第22回はオーナーの指示待ち（Cの提案は #2136 issuecomment-8168662629）。

**道具と結果の場所**：NewLang_Evidence の branch `claude/project-thread-5wjbzu`（`6f30c0248009395c568e0e9969c72d467473ee5d`）。mainへは入れていない。それぞれのREADMEが入口。

| 場所 | 中身 | 状態 |
| --- | --- | --- |
| `b2568_assurance/` | 保証の情報を1枚に出す試作（`assurance.py`、短い文は `brief.py`、確かめは `checks/relies.py`） | 動く。Fの審査はまだ |
| `b2596_uses/` | 呼ぶ側が使った事実の記録と、入替えの試し（`swap.py`、`product.py`、`final_check.py`、`stops.py`） | 試作。Fの審査はまだ |
| `b2596_premise/` | 前提を呼ぶ所で照合する部品の比較 | 済み。案アだけ採用、製品化は急がない |
| `b2567_swap/` | 約束だけ守る別の実装に替える試し | 済み |

**次にやる候補（この順。始める時期はCが決める）**

1. **保証の1枚を、今回の変更で本当に揺らぐ物だけに絞る**（#2568）。Vの比較では、読む行は通常の87%で、線の50%に届かなかった。示せていない `assert` 27の多くに、変わった関数のほぼ全部が「原因の候補」として並ぶためだと、Vは見ている（未確認の推測）。
   - 着手点は `assurance.py` の `compare`。今は「前に走る関数のどれかの文が変わった」だけで `expired` にする。案：変わった関数の要約（書く場所、結果の範囲）が前の版と同じで、`assert` の中の値がそこから来ないなら、外す。まだ試していない。
   - 絞ると見落としが出る。わざと落とす版と、欠陥5、7、8の題材で、必要な行が残るかを確かめる。
   - 遅い問題は、`fb131b48` でほぼ解けた（1枚が14〜75秒。前は12〜21分。Vの測定、issuecomment-8166095826）。
   - 絞ってから、2,000行以上の題材で測り直す（Vの勧め）。
2. **「添字が長さより小さい」の `assert` を、コンパイラが示せるようにする**（Vの注文）。Pank側の `assert` 27は、ここが多い。設計はまだ。
3. **段B（#2596）**：段Cはmainに入ったが、選んだ事実を外して検査する口は、`fb131b48` の `--help` には無い。口ができたら、`swap.py`、`overlap_swap.py`、`rewrites/` を製品の答えで流す。守る決まりは、最後に、保存した依存だけで検査し直す事（必須）と、事実を今は足さない事（Cの裁定 issuecomment-8137892883）。下限、引数以上、引数以下に頼る題材は、手で足す。

**落とし穴**

- 「コンパイラが通した」を「確かめた」と読む道具は、受理が広がると黙って言い過ぎになる。mainが変わったら `checks/relies.py` を流し、`unchecked` の扱いを見直す。`4f57267a` までの版は今のmainで使わない。
- 1枚の中身は、正常な変更と欠陥のある変更でほぼ同じ。良し悪しは判定しない。`contracts` の設定を必ず渡す。
- 4コアの機械で、重い検査を3つ以上並べると、メモリ不足で止められる。止まった検査は「通らない」と数えるので、前提が多めに出る。
- 手元の組み立ては `-DNEWLANG_FRONTEND_ONLY=ON` と、`gcc-14`、`g++-14`。証明の道具だけならこれで足り、約1分。
- Track Tの非公開の集合は開かない。独立R（#2614）の原本は、第21回の締めで公開になった。

下の節は、新しい順の記録。「段Cの切替え待ち」と「Rの原本は見ない」は、書いた時点の話。

## 2026-12-29 JST 保証の試作の誤りと直し（#2568 issuecomment-8166095964）

- `unchecked ref_from_ptr` に頼る呼出しを数えていなかった。直した版は `6f30c024`。生成Cの先頭の記録（PR 2622）を読む。確かめは `checks/relies.py`。
- 教訓: コンパイラの受理が広がると、「コンパイラが通した＝確かめた」と読む道具は、黙って言い過ぎになる。mainが変わったら、`unchecked` の扱いから見直す。
- Vの比較（issuecomment-8162411833）では、読む量は小さくなったと言えなかった。次の候補: 変更で本当に揺らぐ前提だけを名指しする。1枚に18〜21分かかるのも直す。始める時期はC。

## 2026-12-29 JST 第21回：保証の情報を機械が読める形で出す試作（#2568）

- 結果は #2568 issuecomment-8151741186、道具は `claude/project-thread-5wjbzu` の `b2568_assurance/`（コミット `4f57267a2d84848051d05901e3aaaa12a91f4fe2`）。コンパイラは main `8df83439` のまま。
- Vが12-29 9:00 JSTに手順を固定し、4条件の比較に使う。監査役には `brief.py` の短い文を渡すよう勧めた。
- 欠陥を見つける道具ではない。正常な変更でも欠陥のある変更でも、ほぼ同じ中身が出る。
- 残り: Fの審査、800行を超える題材、操作ごとの前提。段B（#2596）は段Cの切替え待ち。
- Vの本番の題材と、Rの原本（#2614）は、最後の候補が決まるまで見ない。

## 2026-12-28（第20回）Vの `more <= 256` の例（#2596 issuecomment-8138455478）

- 結果の範囲は要約にもう入っている。引数の範囲は、要約の前提に数を書かない決まりなので消えない。引数の型を小さくすれば（`u16`）、今のPankで分岐も `assert` も要らない。題材は `b2596_uses/shelf20/`。

## 2026-12-28（第20回）1種類ずつ落とす9つの版（#2596 issuecomment-8138143884）

- 重なりを直した版でも9つとも見つかる。下限、引数以上、引数以下は見つける力が薄いので、製品の段Bでは、これに頼る題材を手で足す。
- 待ち：段Cの切替えと、事実を外す口。

## 2026-12-28（第20回）製品の要約と突き合わせた（#2596 issuecomment-8137879849）

- 道具：`b2596_uses/` の `product.py`（要約だけに替えて呼ぶ側を見る）、`overlap_all.py`（Fの場所の組）、`final_check.py`（保存した記録だけで再検査）。
- 普通のプログラムの呼ぶ側399個は、要約の事実だけで全部通った。ただし事実を使う物は9個だけ。事実に頼る乱数では538個のうち14個が足りず、一番多いのは「書いた後の値の範囲」。
- 製品の段Bの決まり：最後に、保存した依存だけで検査し直す。別々に外して通った物を一度に外すと、2,990件中1,978件で壊れた。
- 残り：`book` の `change` は、呼ばれる側から検査する回で断られ、要約が無い。直した版での「1種類ずつ落とす」試し。段Cの切替えができたら、製品の答えで `swap.py` を流す。

## 2026-12-28（第20回）段Bの線と、重なりの穴（#2596 issuecomment-8137079229）

- Fが段Bと段Cの線を固定（issuecomment-8136507819、Cが採用）。段Bで足された物：検査し直しの間は復帰を止める、使い回しの鍵に外した事実の組を入れる、前提は外さず全部残す、重なりでも外れ0。
- 試作は、structとその欄のような重なりで外れを出した。「本体を見た」と記録して直した。前の「外れ0」はこの形を含まない。
- 残り：Fの `overlap.py`、`ownoverlap.py` の全部の組と、`book`、乱数1,000本を、直した版で流していない。

## 2026-12-28（第20回）入口の `assert` を呼ぶ所で照合する試作（#2596 issuecomment-8136176018）

- Cが案アを採用（試作まで。issuecomment-8135876347）。道具は `b2596_uses/stops.py`、乱数は `gen_stops.py`。
- 乱数1,000本、入替え13,969回で外れ0。普通のプログラム76本では、入口の前提が2個しか無く、効く所がほとんど無い。製品化は急がないと提案した。
- 落とし穴：替えた実装が途中の関数の安全の証明を壊すと、問いの前に断られ、外れに見える。問いを抜いた版も聞いて分ける。
- 次：段Aの要約が来たら段B。`swap.py --with rewrites/…` を製品の答えで流す。

## 2026-12-28（第20回）前提を呼ぶ所で照合する部品の比較（#2596 issuecomment-8135865154）

- 公開の12か所のうち10か所は、呼ぶ側がCなので消えない。消えるのは25と36だけ。呼ぶ側もPankなら11か所を示せる。
- 「棚の札」の `assert` 24個のうち、人が読む物は11個に減る。
- 提案は案ア（入口の `assert` を照合して知らせる。構文なし）。要約の「前提」には入れず、別の欄「止まらない条件」にする。段Bの記録も、安全の分と分ける。
- 道具は Evidence の `b2596_premise/`。Cの採否待ち。

## 2026-12-28（続き）AIが書き直した実装での入替え（#2596 issuecomment-8135677924）

- 決まりで選んだ58個：届く証明167件、やり直し5件、外れ0。5件は、持ち主を返す関数を道具が弱められないための、要らないやり直し。事実を使う所を狙った14通りも、外れ0。
- 見つけた物：結果を `return` で返すと「結果 <= 引数」が呼ぶ側へ届かない（`rewrites/minimum.py`）。直接の呼ぶ側は通るのに、さらに外の関数から呼ぶと断られる物が2通り（`book` の `least`、`days_in_month`）。後の方の正確な場所は未確認。
- 使い方：`swap.py --with rewrites/<組>`。段Aの要約が来たら、同じ組を製品で流す。

## 2026-12-28（第20回の先行）呼ぶ側が使った事実の記録（#2596）

- 投稿は #2596 issuecomment-8135340450。道具と結果は branch `claude/project-thread-5wjbzu` の `b2596_uses/`（`55be57d8`）。
- 求め方：証明の途中で印を付けない。一番弱い約束で検査し直し、通れば何も使っていない。通らない時だけ、事実を戻して1つずつ外す。
- 記録の単位は「関数と、同じ場所を指す引数の組」。関数だけにすると、`w(t, t)` の形で外れが出る。
- 34,154回の入替えで外れ0（製品の要約ではなく、Pankのソースで作った弱い約束での数）。
- 次：段Aの要約ができたら、事実を選んで外せる口を使い、`swap.py` の答えの部分を製品に替えて流し直す。
- 落とし穴：外れの自動の仕分けに記録そのものを使うと、記録と同じ欠陥で外れを隠す。わざと落とす版で確かめる。

## 2026-12-28（第19回）約束を守る別の実装に替えた時に、呼ぶ側で省ける物の表（#2567）

- 投稿は #2567 issuecomment-8125282439。道具と結果は branch `claude/project-thread-5wjbzu` の `b2567_swap/`（`b61eb180a`）。
- 1つの関数だけ本体を残し、ほかを署名しか守らない実装にする測り方で、482個のうち478個が通る（配列を入れ替えない時）。残り4個が要ったのは、結果の上限だけ。
- 次：要約の実装の後に `alone.py` を流し直し、検査し直した関数の数を測る。使った事実の記録は、まだ無い。
- 落とし穴：1つずつ替える測り方だけだと、2つの呼ぶ先のどちらかの事実で足りる所（`web` の `decode`）と、作業の上限で断られた物（`book` の `account_of`）を取り違える。
## 第18回 #2584 診断をJSONでも出す着手点（2026-12-27）

- 版: compiler の `claude/project-thread-5wjbzu` の `21d542b9`（土台は `5c4acd41`）。mainには入れていない。結果と次の判断は #2584 issuecomment-8121622578。
- 作り: `src/report.c` が1つのデータから文とJSONを書く。欄は `docs/diagnostic-json.md`。渡せない情報は `null`。
- 次: 証明済みの事実。`INTEGER-ARITHMETIC-PRECISION` を出す所で `nl_integer_expression_range` を聞くのが入口。
- 教訓: 見せる直しは、機械で当てて検査し直すまで信じない。変数で割った結果は、2か所に書くと検査器が同じ値と見ない。名前を付ける。

## 第18回の準備 #2584 1回の検査で誤りをまとめて出す（2026-12-27）

- 版: compiler の `claude/project-thread-5wjbzu` の `5ae06d51`。PRは第18回の開始の後。結果は #2584 issuecomment-8119728434。
- 作り: 合否を決めた後、子プロセスでソースの写しを直しながら検査し直す。検査器は変えない。9秒で alarm が止める。
- 数: 合否の違い0（22,378本）、試験A 16／16、Tの公開 56／60、消した確かめ 827／827。
- 残り: 並べる順番と、同じ原因をまとめること。`a + b << s` の先の検査。
- 道具: `claude/project-thread-5wjbzu` の `b2584/`。
- 落とし穴: 検査の間でだけ時間を見ても、1回の検査が18秒かかると止まらない。プロセスを分けて止める。

## 第17回 #2576 生のバイトの操作の実装（2026-12-27）
- PR 2578。表は #2576 issuecomment-8111615958。道具はEvidenceの branch claude/project-thread-5wjbzu の `b2576/`。
- 意味の核（ `nl_raw_apply` ）は定数の範囲だけなら前からあった。足したのは、ソースの入口、変数の offset、合流、C。
- 事実は「バイトごとの Defined」と「この値の offset は書いた」の2つで足りた。§34.1の下限はこれで届く。
- 届かないのは、くり返しで全部書いた後の読み。「iより前は全部書いた」が要る。
- 表に書いた `into_slot` と `erase_slot` の行を1つ誤り、実装して気づいて直した。値を作らない限り、バイトは残る。
- 故障の注入で、試験の弱さが見つかった。`work(定数)` を呼ぶと、呼出しの時の再検査が誤りを拾い、定義の検査の穴を隠す。
- 1回目のmergeの統合版（PR 2579）とは2か所、PR 2577 とは1か所重なる。どれも両方の行を残せば済み、合わせた構造体の大きさは `NLRawRegionEntry` 200、`NLSemanticContext` 216。

## 第17回 #2567（イ）検査のメモリの原因（2026-12-27）
- 結果は #2567 issuecomment-8111503424。道具と表はEvidenceの branch claude/project-thread-5wjbzu の `b2567/`（4b9b7ded）。直すのはP2。答えの使い回しの比較は、Cの裁定で途中で終えた。
- Cにする時の約3.6倍は、公開関数の証拠を最後まで全部持つこと（約半分）と、1つの世界に足しながら検査して写しが大きくなること（約半分）。
- 封印の78%は、関数の表と構文木。写さない「もしも」の版で、`web` のCHECKは1,979 MBから993 MB。
- `book` の12 GBは、`report` の定義の検査で、呼び先の証拠を全部残すこと。封印は0.1%。値の表の99%以上が同じ中身の重複。
- 133行の例は、再検査ではなく64腕の上限で止まる。
- 使い回しの試作Aは `calls-2x8` に効き、`calls-3x5` と `book` に効かない。経路の1つが通っただけで「検査ずみ」にすると、診断が変わる。
- 次に聞かれそうなこと: P2の直しの後に、同じ道具で内わけを取り直す。

## 第16回 #2559 C1に上流の後の8件を当てた（2026-12-26）

- 8件とも初稿で通過、直し直し0。メモリの誤りの修正は8件に無く、その効果は判定保留。
- **変更は、前の契約を静かに壊す。** 変更2で「どこで切って渡しても同じ」が成り立たなくなった。点検役へ渡す契約は、変更ごとに直す。
- **固定した試験器も、変更で力を失う。** `four.c` は、変更前のヘッダを読む、100 KBの線に届かない、LFだけの改行が多く早く断られる、の3つ。変更ごとに、境目の誤りを入れて見つかるかを見る。

[結果](https://github.com/wakairo/NewLang_Compiler/issues/2559#issuecomment-8097254663) · [差分と道具](https://github.com/wakairo/NewLang_Evidence/tree/68f94c41ba5f760b064a7fb563004bf0139b91e9/b2559_c1_changes)

## 第16回 #2558 持ち主を運ぶ直和の検査の時間、#2559 整理したC（2026-12-26）

- **「3倍遅い」の原因は持ち主ではなく、`main` の呼出しの数。** 呼出しごとに中身を検査し直し、そのたびに世界の全部を写して封印する。時間は「検査した中身1つあたり」（約0.6ミリ秒）で追う。効くのは、封印で関数の中身を1度だけ写すこと（最大44%減、急がない）。
- C1（整理した picohttpparser）は、`NULL` と `*ret` を1つの返す値に、改行を読む5か所を1か所に、chunked の `goto` をなくした形。C0 との差は0件。
- **上流の試験は、見出しの数の上限の確認を消しても通る。** 合格の印には差の試験（`differ.c`）を使う。
- 比べる相手のCを遅く書くと、Pankが得に見える。初稿は長い要求で2.3倍遅く、文字の判定を1回の比較にして1.2倍まで戻した。残りは8回の展開の分。
- 小さい塊の復号は、コードの配置だけで1.4倍動く。1つの組み立ての差で結論を出さない。

[#2558 の結果](https://github.com/wakairo/NewLang_Compiler/issues/2558#issuecomment-8096066694) · [C1](https://github.com/wakairo/NewLang_Compiler/issues/2559#issuecomment-8096273064) · [道具](https://github.com/wakairo/NewLang_Evidence/tree/9a098e81247822ec9447d09f2491daf1b7db1285/b2559_c1)

## 引き継ぎ（2026-12-26、#2545 証明の答えを覚える直しへの助言、第15回）

- 結果は [#2545 のコメント](https://github.com/wakairo/NewLang_Compiler/issues/2545#issuecomment-8092974185) 、道具は `claude/project-thread-5wjbzu` の `b2545/`（ `0dfd02dd` ）。実装はTrack P（PR 2552）。
- `linear_facts.c` の3つの入口で覚えれば、答えは渡された物（入口、問い、事実の並び、型の最大値）だけで決まる。上の段で覚えるのは勧めない。
- 1つの問いの中だけだと合計は約2%減、検査の全体なら約2割減（記憶は2 MBの上限で足りる）。関数の中までは効かない。
- **教訓：** 公開の集合15,535本でも、鍵から型の最大値、入口の種類、順番を抜いた誤りは見つからない。乱数の並びで、入口を直接比べる試験が要る。
- **教訓：** 上限に当たった `agreed` は「はい」に倒れる。小さい上限で先に試す時は、当たったら未決とする。mainの20,000にも同じ形がある（Cが #2538 に置いた）。

## 引き継ぎ（2026-12-26、#2534 検査が遅くなる原因）

- 結果は [#2534 のコメント](https://github.com/wakairo/NewLang_Compiler/issues/2534#issuecomment-8087922442) 、道具は `claude/project-thread-5wjbzu` の `b2534/`（ `0883c71d` ）。基点は main `926f45df`。
- 重いのは `linear_facts.c` の探索。最長の例の入口は、くり返しの関係ではなく腕の合流で、約11秒の例は受理。拒否の最長は封印の写しが原因。
- 状態の72%は同じ問いのやり直し、99.86%は失敗する探索。証明が見つかった探索は935状態以内（上限20,000）。
- 勧めは「同じ問いの答えを覚える」だけ。上限を下げる案は勧めない。CIの長さは `rollback` の試験が主で、検査の速さではない。
- 持ち主を運ぶ直和（PR 2541 の `50f36df8` ）も測った。[結果](https://github.com/wakairo/NewLang_Compiler/issues/2534#issuecomment-8088139633) 。16個までほぼ2乗、32個で2乗を少し超える。前からある `Option` と同じ伸びで、原因は探索ではなく写し（封印と世界）。止める理由は無い。
- 1つの関数の分かれ道は32個まで（ `save_arm` の64腕）。前からある上限で、速さより先に利用者に当たる。
- **教訓：** 「どの集合の、受理か拒否か」を先に確かめる。約11秒の例は、拒否と伝わっていたが受理だった。CIの前後比較は、作業ごとの実行機の差（0.67〜1.45倍）をならしてから見る。

## 引き継ぎ（2026-12-26、#2531 structの欄を補助関数で読み書きする費用）

- 結果は [#2531 のコメント](https://github.com/wakairo/NewLang_Compiler/issues/2531#issuecomment-8082972585) 、道具は `claude/project-thread-5wjbzu` の `b2531_fields/`。試作は `a3e7f9f0`。
- 今の2ファイルの形は、くり返しの中で欄を触るとCの約2.5〜3倍（GCC）。Cも補助関数を別ファイルに置けば同じ。くり返しの外なら0。生成した2つのCをつなげば、中でも0。
- **教訓：** 本体に書いた `assert` は、既定の `check` だと、まとめて計算する命令を妨げて約2倍になる。補助関数の費用と混ぜず、`assume` の版でも測る。

## 引き継ぎ（2026-12-26、#2529 1文字ずつCから呼ぶ形の費用）

- 結果は [#2529 のコメント](https://github.com/wakairo/NewLang_Compiler/issues/2529#issuecomment-8082491656) 、道具は `claude/project-thread-5wjbzu` の `b2529/`。基点は main `fb4fdf46`。
- `wc -Lmw` の余分は、3分の2がくり返される境目の検査（重なりがいちばん高い）、3分の1が別ファイルに分かれたこと。生成Cの出し方は0。`fold` は、別ファイルに分かれたことがいちばん大きい。
- 同じ翻訳単位に入れても検査は消えない。範囲で渡せば、今の仕様のままで `wc` 1.04倍、`fold` は同じ形のCと同じ。
- 仕様は変えないことを勧めた。採否はCが決める。範囲の形の `fold` では、不具合のあった処理がCに残る。
- **教訓：** 時間は1割ほど揺れる。原因を1つずつ外した版を作り、命令数で分けると、足し算が合う。

## 引き継ぎ（2026-12-25、#2520 の3：C相当まで削れるか）

- **添字と計算は `assert` と `--contracts=assume` で、確認の無いCと同じ速さになる。** 足りないのは、約束を場所ごとに選ぶ書き方と、埋めない確保。 [報告](https://github.com/wakairo/NewLang_Compiler/issues/2520#issuecomment-8067275075) · [例と道具](https://github.com/wakairo/NewLang_Evidence/tree/2469e8a4875c972f442d984c1a602cdd537ed6f0/b2520)
- 確認を残した `loop` は、ベクトル化が止まって9〜30倍遅い例がある。逆に、確認を消すとClangで遅くなる例もある（Cでも同じ）。
- 生成Cは32ビットの割り算を64ビットで行う（GCCで約1.67倍）。仕様ではなく出力の問題。
- 教訓：確保の比較では、C版も `malloc` を `volatile` の関数ポインタで呼ぶ。直接呼ぶとコンパイラが確保ごと消し、差が数百倍に見えた。小さな個数の1〜3割の差は、同じ組み方のCを足して切り分ける。

## 引き継ぎ（2026-12-24、#2480 動的に伸び縮みするリスト）

- **`loop` の検査は「この値は、この集合の生きたノードを指す」だけで済んだ。** 小さな検査器でVのS1〜S4と変更3種が全件一致。 [報告](https://github.com/wakairo/NewLang_Compiler/issues/2480#issuecomment-8023258944) · [試作](https://github.com/wakairo/NewLang_Evidence/tree/c89eee13100adf50b5b29fcec7a6948d4524358a/b2480)
- **静的に止まる誤りは基本17件中8件（線は10）。** 切離しの誤り4件は解放を断る形、漏れ4件は終わりの残り数に回る。`loop` の規則の改良では動かない。
- 費用は、数えると追加・削除が約4割増、100万個の走査が約45%増。数えなければC版との差は1割前後。
- **解放したら全部の事実を消し、残すものを並べる書き方にする。** Fの反例1、6、7は、特別な文なしで拒否された。
- **本物のコンパイラの写し（+1,194行、mainには入れない）でも、S1〜S3と変更3種が全件一致した。** 既存の2,401件は無変化。 [報告](https://github.com/wakairo/NewLang_Compiler/issues/2480#issuecomment-8031173850) · [差分と道具](https://github.com/wakairo/NewLang_Evidence/tree/9883d2e117e6cdaf4f090548b4e0ee9ed0db1a0c/b2480/compiler)
- **速さを決めるのは規則ではなく `Option<ptr<T>>` の大きさ。** 今の2語だと「外して解放＋足す」がC版の約2.5倍。1語に書き直したCなら1.09 [0.99-1.17] で線の中。1語にする作業は、独立の課題 #2486（第9回の前半）になった。#2480 のBの担当はここで一区切り。
- **規則の表に足りない行が1つ：** 誰も来ない腕の値は、合流で数えない。無いと、`None` で始めて `loop` で運ぶ `best` が使えない。MとFの確認待ち。
- 教訓：速さの表が不自然なら、先に測る道具を疑う。全解放の「約3.5倍」は、別の関数を測っていただけだった。名前の並び順で関数を対応させず、中身で確かめる。
- 教訓：受理させたい検査器自身で例を直しながら作ると、受理される乱数の例が数件から数千件に増えた。それでも、壊した検査器10種のうち2種は乱数で見つからない。**壊した検査器ごとに、手書きの例を1つ持つ。**

## 引き継ぎ（2026-12-24、第8回 #2474）

- **担当分は終わり、Cが採用した（#2474 は完了）。** 残る原因の1と2は #2475 に入り、次の測定用の集合はTの担当になった。 早報はCが採用し、本線 #2475 の順序になった（先に候補の集合で合流、次に世界を分ける）。 [早報](https://github.com/wakairo/NewLang_Compiler/issues/2474#issuecomment-8021420271) · [分類表と上位3つ](https://github.com/wakairo/NewLang_Compiler/issues/2474#issuecomment-8021775164) · [試作と道具](https://github.com/wakairo/NewLang_Evidence/tree/acdd4ad20b5bed92e585cdf34cfff5690e45e55a/b2474)
- 固定4,000行の正例2,638件は、無変更805、24行の試作2,399、さらに「異なるDomainの候補を持つ」と「選んだ `ptr` からリンクを読む」を足すと2,638。危険な1,199件の受理はどれも0。全CTestとASanは流していない。
- **固定4,000行は、次の順序を決める物差しとしては使い切った。** 関数、`loop`、選んだ `ptr` を通す書込み、条件の相関を1件も含まない。次は、これらを含む集合が要る。
- `loop` で残る形は2つ。リストの走査（`P3-UNKNOWN-PROVENANCE`）と、`ptr` の持ち回り（`P14-LOOP-CARRY`）。
- 終わったノードが合流で「不明」になる件（危険645件）は、診断だけの問題。3つに分ける案（下の #2456）の2番目が答えになるが、試作していない。

### 第8回の教訓

- **無変更のコンパイラだけで、合流の損失を切り分けられる。** IFを片方の腕に固定した版を全部作って検査する。全部の経路で通るのに元の形で止まるなら、失われたのは合流の事実。
- **原因は、前にある1か所だけを変えて、同じ停止が消えるかで確かめる。** 最初の停止を直すと、次の停止が見える。無変更で「同じDomainの選択」に見えた1,642件のうち81件は、後ろに別の原因があった。
- **残りが数件になったら縮小する。** 最後の6件は言語や設計の問題ではなく、試作の誤りだった。
- **「候補の集合」と「世界を分ける」は代わりにならない。** 条件付き挿入は後者が要る。「同じブロックの残りだけ」を分けると、貸出や関数の中に置いただけで止まる。

## 第7回の引き継ぎ（2026-12-24 UTC）

- **#2465 の基線と段階B照合は報告済み。** 再構築4,000行のうち、ソースあり3,837行には正例2,638と拒否期待1,199があり、上限超過163行はソースなし。基線 `103c058d` と段階Bの固定版は全20列・4,000行が一致した。旧集計の拒否期待1,159と目的診断134に対し、再構築基線は1,199と137。差の照合には旧台帳・集計条件が必要。 [B の基線](https://github.com/wakairo/NewLang_Evidence/tree/82866f5257be505ab76801de422431f0ab9525e6/archive/cycle7/b-join-baseline) · [段階Bの再測定](https://github.com/wakairo/NewLang_Evidence/tree/199333f667439bc52f6c4f46d79d174b97971c24/archive/cycle7/b-stage-b-replay)
- **提案した段階Cの最初の単位は #2471 で採用済み。** 同じ Domain 内の有限な read-only IF／値 MATCH の合流が対象。C・P が同じ再構築4,000行を照合し、native は670→805、目的診断は137→187、誤受理は0/1,199。統合候補 `9a483d43` の結果は先行段階Cと全列一致。入力と期待値を再利用するときはこの固定版を使う。 [固定入力・台帳](https://github.com/wakairo/NewLang_Evidence/tree/664c808a9d84656e5e6293020bce83608b7eb42a/archive/cycle7/b-frozen-inputs) · [採用と観測](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8015160670)
- **旧 C17 経路の撤去は保留。** 抑止比較で全1,710登録のうち30件に差があり、19件は C17 生成、11件は生成形式・observer で停止した。追跡35件で生成が止まり、生成が変わって成功した12件の実行216対は一致。35件の一般経路への移行と実値・解放・observer の照合が C の撤去条件。 [C の裁定](https://github.com/wakairo/NewLang_Compiler/issues/2469#issuecomment-8014912737) · [P の比較資料](https://github.com/wakairo/NewLang_Evidence/tree/19a3ee6b483dc8a8eab214eb1181a1d433ed9f9d/cycle7/track-p/fallback-comparison)
- この測定の採用先は `8b52bf68`。現行 main `3205cd0e` には #2472 の E1b／E4b 追補も入った。書込み、loop・関数をまたぐリンク、候補上限の費用に関する欄は今後の調査候補。新しい調査範囲は C の依頼で固定する。 [追補の採用](https://github.com/wakairo/NewLang_Compiler/issues/2416#issuecomment-8019063600)

## 段階Cの提案時点（2026-12-23）

- 担当分は全部終わり、Cが受理した：#2424、#2431、#2432、#2441、#2456。
- 段階Cの最初の単位は決まっている：**IFとMATCHの合流で、腕の中のリンクの行き先を3つに分け、全候補を調べてから読む。** 読取りだけ。試験を除いて400〜600行と見るが、推定。 [提案](https://github.com/wakairo/NewLang_Compiler/issues/2456#issuecomment-7987662700) · [patchと入力](https://github.com/wakairo/NewLang_Evidence/tree/a928db39fdfbd81a696ef63e5a6fb6175ccdae4b/b2456)
- 「`None` と分かっているリンクの `Some` の腕」は、Mが「可」と答え、段階B（#2458）で入った。
- まだ示していないこと：候補が複数の `ptr` を通す書込み、loopでの持ち回り、関数を経るリンクの更新、責務をsumに入れて片腕だけで解放する形、候補の上限（16個）が検査時間に与える影響。

## #2465 固定 main の実装経路（第7回）

基点 `103c058dc362e74732f79d1f86017387973bcdb5`。公開縮小の正例とコンパイラのソースを照合した。 [B の報告](https://github.com/wakairo/NewLang_Compiler/issues/2465#issuecomment-8009211117) · [M の裁定](https://github.com/wakairo/NewLang_Compiler/issues/2464#issuecomment-8008901267)

- **R1。** 式の CHECK は確保結果を直接 consuming MATCH に限定する。発行器は実 success 世界だけで対応する Allocation と全範囲の Storage を束ねる。通常の affine 値使用は元の束縛を消費して同じ package を移せる。再利用には、確保時の実結果・元の発行 site と、後続の consuming MATCH を、束縛・全体 move を越えて対応させる必要がある。現在の所有検証と C17 の確保は直接 MATCH に結び付いている。 [CHECK の入口](https://github.com/wakairo/NewLang_Compiler/blob/103c058dc362e74732f79d1f86017387973bcdb5/src/semantic_check.c#L6121-L6125) · [値使用](https://github.com/wakairo/NewLang_Compiler/blob/103c058dc362e74732f79d1f86017387973bcdb5/src/semantic_check.c#L814-L890) · [確保結果の発行](https://github.com/wakairo/NewLang_Compiler/blob/103c058dc362e74732f79d1f86017387973bcdb5/src/allocated_node.c#L240-L303) · [所有検証](https://github.com/wakairo/NewLang_Compiler/blob/103c058dc362e74732f79d1f86017387973bcdb5/src/h_origin_internal.c#L1283-L1335) · [C17](https://github.com/wakairo/NewLang_Compiler/blob/103c058dc362e74732f79d1f86017387973bcdb5/src/c17_copy_call_internal.h#L3781-L3827)
- **R4。** source 宣言は Domain 型を解決した後、sum の Copy 専用 payload layout 判定で止まる。完結処理は Copy／Discardable を現在は固定している。C17 の Domain 値には既存の `uint8_t` 表現がある。構築側は実 payload の value ID を所有し、consuming arm は実 payload を束縛に受ける。直接 call については exact formal と戻り値の照合を再利用する候補があり、現行の引数・signature・C17 admission は個別に照合が要る。 [layout と型の完結](https://github.com/wakairo/NewLang_Compiler/blob/103c058dc362e74732f79d1f86017387973bcdb5/src/semantic.c#L1484-L1578) · [構築](https://github.com/wakairo/NewLang_Compiler/blob/103c058dc362e74732f79d1f86017387973bcdb5/src/semantic_check.c#L8393-L8442) · [consuming arm](https://github.com/wakairo/NewLang_Compiler/blob/103c058dc362e74732f79d1f86017387973bcdb5/src/semantic_check.c#L13305-L13362) · [C17 の Domain carrier](https://github.com/wakairo/NewLang_Compiler/blob/103c058dc362e74732f79d1f86017387973bcdb5/src/c17_copy_call_internal.h#L2944-L2970)
- **段階C単位1。** 通常の Copy 合流は、現在は全辺で一致する共通 world の link target だけを保持する。IF と MATCH はこの合流を共有する。現在の CHECK と C17 admission は checked 再貸出を単一の実 target に結び付ける。拡張する場合は、正規の parent／arm／world が発行した候補と、使用時点の各 Some 候補の元・read access・Domain stability を対応させる。C17 側の実値は実行した辺の carrier を引き継ぐ。 [Copy 合流](https://github.com/wakairo/NewLang_Compiler/blob/103c058dc362e74732f79d1f86017387973bcdb5/src/semantic_check.c#L8933-L9026) · [IF](https://github.com/wakairo/NewLang_Compiler/blob/103c058dc362e74732f79d1f86017387973bcdb5/src/semantic_check.c#L10475-L10499) · [MATCH](https://github.com/wakairo/NewLang_Compiler/blob/103c058dc362e74732f79d1f86017387973bcdb5/src/semantic_check.c#L14368-L14436) · [CHECK の再貸出](https://github.com/wakairo/NewLang_Compiler/blob/103c058dc362e74732f79d1f86017387973bcdb5/src/semantic_check.c#L17555-L17659) · [C17 admission](https://github.com/wakairo/NewLang_Compiler/blob/103c058dc362e74732f79d1f86017387973bcdb5/src/c17_copy_call_internal.h#L2631-L2655)

## #2456／#2441 合流したリンク（2026-12-22〜23）

### リンクを持つ条件と、たどる条件は別

コピーは参照先の生死に関係なく可。たどるのは、`Some` になり得る**全部の候補**が、使う時点で生きていて、Domainが同じで、権限もあるときだけ。`None` の候補は影響せず、「不明」が1つでもあれば拒否する。番地の一致は生存の根拠にならない。 [条件の表](https://github.com/wakairo/NewLang_Compiler/issues/2441#issuecomment-7970801603)

合流では、腕の中のリンクの行き先を次の3つに分けた。

1. 分岐の前からあるノード：確保元、世代、権限を候補に残す。生死は写さず、たどる時に調べる。
2. 腕の中で生まれて終わったノード：番号を捨て、「終了済み」とだけ残す。
3. それ以外：「不明」。

### 最も危険なのは、別のノードに同じ番号が付くこと

別々の腕で作ったノードに、検査器が同じ番号を付ける。番号をそのまま合流の外へ持ち出すと、解放済みのノードをたどるコードを受理する。

**負例がそろって通っても、この誤りは見つからないことがある。** わざと間違えた版を作って比べると、名前付きの負例19件のうち、見つけたのは3件（2種）だけだった。乱数5,000件では、正しい試作の誤受理は0、間違えた版は22。段階Cの合格条件には、番号が一致する2種の入力と、この変異を検出することを入れる。

危険な1,626件のうち646件は手前の診断で止まった。これは証拠に数えない。

### 試作の出力器も疑う

試作のC17で、腕の中の一時変数が外の結果の変数を隠し、間違った値を出した。乱数の比較で見つけた。#2432 のpatchにも同じ書き方が残っているので、そのまま使わない。

## #2432／#2424 自己参照型の監査と試作（2026-12-22）

- **障害は名前ではなく、個数だった。** フィールド名への依存は2か所だけで、確保の個数、Domainの数、操作の回数への依存が大きかった。普通のCopy積も3個目の確保で止まっていたので、自己参照型だけの問題ではなかった。
- **専用経路を広げず、通常のCopy積の経路へ移す。** 段階AとBはこの助言に沿って進み、形ごとの実装なしで通った。
- **既存の専用経路は、当面残す。** 新しい経路へ強制すると、nativeだった211件のうちnativeになったのは2件だった。消せるかは、段階Cの後に、無効にした版と全件で比べて決める。
- リンクのC17の表現は、実アドレスを整数（`uintptr_t`）で持つ形を勧めた。
- 難所は出力ではなく、分岐の後の合流の検査だった。**一番不確かな段を先に試作すると、投資の順序が変わる。**

[監査](https://github.com/wakairo/NewLang_Compiler/issues/2424#issuecomment-7936750876) · [試作](https://github.com/wakairo/NewLang_Compiler/issues/2432#issuecomment-7945337587)

## #2431 停止原因と、証明済みの事実（2026-12-22）

- **件数の多い診断名は、原因ではない。** IF→MATCHの351件のうち233件は、値の範囲ではなく「条件が成り立った」という事実が、IFの合流、関数の戻り、MATCHの腕で消えていた。3か所は直列なので、1か所だけ直しても件数は動かない。
- **`{ let c = 条件; c }` で包むだけの変更は、事実を何も失わない。** それでも止まれば、原因は書き方の形にある。107件がこれで分かれた。
- **既存の試験が緑でも、普通の書き方が通るとは限らない。** loopの75件は、特別な形だから通っていた。
- **優先順位は件数だけで決めない。** 回避策があるかと、書く頻度で並べた。件数は条件の事実のほうが多かったが、普通のloopを先に勧め、4回目の本線になった。
- 停止の原因は、写しで関門を1つだけ外して比べると切り分けられる。健全性は確かめていないので、修正案ではない。
- 解放まで済んだかの判定が、5か所で別々に作られている。資源を次に扱うときは、証明を足す前にまとめられるかを見る。行番号は当時の main `e39871c6` のもの。

[前半の台帳](https://github.com/wakairo/NewLang_Compiler/issues/2431#issuecomment-7945114132) · [分類と助言](https://github.com/wakairo/NewLang_Compiler/issues/2431#issuecomment-7945430674) · [入力と生成器](https://github.com/wakairo/NewLang_Evidence/tree/555e4b68736e835e5af45f1b8ec312662f2f36e2/b2431)

## #2465 再構築集合の固定 main 基線（第7回）

公開生成器の blob と seed 70000〜73999 の順序、原本のある3,837行のサイズと SHA-256 を照合した。固定 main `103c058d` の通常 CLI では、正例2,638件中670が C17・GCC 14.2 O0・native に到達し、1,968が CHECK の精度診断で停止。拒否期待1,199件は CHECK で137が目的診断、1,062が手前の診断。oracle 上限163行は原本なし。元の B 記録と段階別に差分0。 [台帳・行別結果](https://github.com/wakairo/NewLang_Evidence/tree/82866f5257be505ab76801de422431f0ab9525e6/archive/cycle7/b-join-baseline)

以前の C 記録と拒否期待の分母に40件の差があり、旧 C の行別分類は未照合。段階C #2469 の測定は、固定した行順・原本・期待診断で現 main と候補を比較する。 [C が受理した範囲](https://github.com/wakairo/NewLang_Compiler/issues/2465#issuecomment-8009759199)

固定の段階B `f96893d29f792e4d2ddd8089e0e8b0a0f0b9ca0a` でも、現存集合で再実行した4,000行全20列は現 main と一致した。旧報告の拒否期待40件差、目的診断3件差は、同じ現存入力を使ったコンパイラ頭の差では説明できない。旧行別台帳か集計条件の確認が残る。 [段階Bの再測定](https://github.com/wakairo/NewLang_Evidence/tree/199333f667439bc52f6c4f46d79d174b97971c24/archive/cycle7/b-stage-b-replay)

## 仕事の進め方

- 試作は NewLang_Evidence にpatchと入力だけを置き、Compilerにはpushしない。途中で止まった場所も結果になる。
- 正例は1操作だけ違う負例と対にし、負例は目的の診断まで届いたかを分けて書く。
- 全CTestを流していない、推定である、手前で止まっている、を結果の中で分けて書く。
- 乱数の判定器を並列で動かすときは、変数を共有しない。偽の「誤受理」が一度出た。
