# #2628 Track F 基線報告

基線 `ec0fd296e54facaf55a935917cab30123d6b3306`、tree `74ed0e308031ed0bd89fd5878dd88596ce5eb7bf`。対象式・期待は初回 `e71b6423be5e779023f4b7a8e4ef69b055fddcee` と最終固定 `fe4abd76d528536c810287b919ab0d8b0b2769ca` に保存した。候補の審査はCの完全SHA指定後に行う。 [#2628](https://github.com/wakairo/NewLang_Compiler/issues/2628) · [第23回開始](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8176053184)

## Aの判定

- 第21回の `R特別なくり返しでも決める` は `decide_by_summaries` の取消し条件から `all->specialized ||` を外した場合だった。当初の疑義は、この取消しが必要な場面を合否で識別できる対照がなかったこと。#2611の旧注意の件とは独立する。 [当初のF報告](https://github.com/wakairo/NewLang_Compiler/issues/2615#issuecomment-8161017790) · [当時の定義53行](https://github.com/wakairo/NewLang_Evidence/blob/3e7ad14e813edd25abcda642487b912ce2a15756/f2596/mutc.py#L53)
- 現在の入口は文脈を空にした `may_specialize` で、全非foreign関数本体のloop ASTを調べる。固定の `usize` キャリーを持つstutter、固定fieldを書き換えるcurrent、単一の字句breakで行う局所field貸出を形で拾う。一つでも形があれば、通常の `decide_by_summaries` は `unit->checked` に判定済みを付ける前に抜け、定義の実体検査へ進む。未呼出しの定義も探索対象で、実体検査の腕・貸出・ループの文脈では狭い経路を選べないことがある。 [スキャン](https://github.com/wakairo/NewLang_Compiler/blob/ec0fd296e54facaf55a935917cab30123d6b3306/src/semantic_check.c#L23353-L23373) · [本体検査へ](https://github.com/wakairo/NewLang_Compiler/blob/ec0fd296e54facaf55a935917cab30123d6b3306/src/semantic_check.c#L24854-L24895)
- `source_loop` が実際に特殊経路を認識すると要約の一時コンテナへ `specialized` を記録する。要約試行中の早期拒否キャッシュも `!all->specialized` に従う。取消し側は既検査フラグとwideを消し、スナップショットの注意を戻し、保存できる全定義の判定がないので一時要約を破棄する。`wide && !passes` 側も同じ復帰先を持つ。 [設定](https://github.com/wakairo/NewLang_Compiler/blob/ec0fd296e54facaf55a935917cab30123d6b3306/src/semantic_check.c#L16366-L16396) · [取消し](https://github.com/wakairo/NewLang_Compiler/blob/ec0fd296e54facaf55a935917cab30123d6b3306/src/semantic_check.c#L23422-L23483)
- `--audit-summaries` は `collect_summaries` を選び、形がある単位ではtellingを無効にして実体から収集する。監査出力の `collected`／`compared` は通常の要約判定が保存されたかを表さない。通常CHECK・C17では普通のloop対照に要約が保存され、`told_effects` に3回到達。特殊形6本ではスキャンで見送り、通常入口の `told_effects` は0。C17のcurrentは特殊経路とordinaryの実体検査の双方に入り、通常C生成と実行まで通った。 [監査の実体収集](https://github.com/wakairo/NewLang_Compiler/blob/ec0fd296e54facaf55a935917cab30123d6b3306/src/semantic_check.c#L23383-L23413)

## 独立対照

下の各行は通常の `--check` と `--emit-c17-to` の結果。正例は両入口で受理し、GCC 14のstrict C17 O0/O2で期待どおりに実行した。実行値とcarryの根拠は §§27.5–8、27.11、値の更新は §17.4 に従った。拒否時は既存出力の内容・inode・mtimeを維持し、未作成パスにファイルを作らなかった。

| ループ対照 | 固定の期待と実行結果 | 経路 |
| --- | --- | --- |
| `ordinary` | 0周・4周で7 | 両入口で要約を保存し、呼出しで使用 |
| `stutter` | 3周で3 | スキャンで見送り、stutter経路 |
| `stutter-dead-definition` | mainは7。未呼出しの定義にも形を検出 | 単位全体で見送り |
| `stutter-in-arm` | trueで3、falseで8 | スキャンで見送り、実体は通常ループ |
| `linear` | 旧17・新36・別field91 | スキャンで見送り、単一breakの経路 |
| `current` | 3周・新36・別field91 | スキャンで見送り、current経路 |
| `stutter-bad-backedge` | 初回の0−1を両入口で拒否、`USIZE-SUBTRACTION-PRECISION` | スキャンで見送り。C実行対象外 |
| `ordinary-bad-later` | 二周目の1−2を両入口で拒否、`USIZE-SUBTRACTION-PRECISION` | 要約試行のwide失敗で取消し、実体検査で拒否 |

未確認は `all->specialized` が普通の要約判定の途中で真になって、第21回の差をその分岐だけで識別する入力。この8本では、特殊形は前のスキャンで除外され、通常ループ拒否の取消しは短絡ORのwide側だった。監査収集では特殊分岐に入りフラグも記録するが、この取消し条件を通らない。一般の全ソースでの到達不能、取消しを省いた場合の合否、Aの解消裁定は確定していない。#2611の注意の復旧はこの観測の合格条件外。

## 配列交換

最終固定の12本は両入口で正例5受理、負例7拒否。正例はO0/O2で計28回、旧値・新値・sibling・失敗側の値と allocator のイベント列が一致した。直接と中継の成功時は `A1 A2 F1 F2`、最初の確保失敗は `N1`、交換用確保失敗は `A1 N2 F1`。零長で追加の確保は発生しない。別fieldの更新では既存spanを使えた。

- live spanとlive要素refを使う4本は `HEAP-ARRAY-IN-USE`。spanを束縛せずに要素refだけを保持した追加対照でも同じ。
- 旧長を新spanの境界の根拠に使った2本は `SPAN-ELEMENT-BOUNDS`。
- 旧owner未処理の1本は訂正後に `P5-SCOPE-OBLIGATION`。最初はセミコロン欠落で `P5-EXPECTED-ITEM-END` だった。初回の入力と観測を保存した。
- 監査は `refresh`、`relay`、`relay_two` の `t.data` に `Exchange`、`seed` の `t.data[]` に `Change` を記録。基線の `summary_body` は `EFFECT_CHANGE` 以外を持つ呼出し用本体を作らない。交換の効果記録と、交換を要約で適用する能力はそれぞれ別の観測対象になる。 [基線の呼出し用要約](https://github.com/wakairo/NewLang_Compiler/blob/ec0fd296e54facaf55a935917cab30123d6b3306/src/told_call_internal.h#L56-L104)

固定した公開原本、標準上限、出力の条件は [固定条件](../FREEZE.md)。前回の公開原本・公開集合を計測した候補は今回の基線とtreeが同じで、今回再ビルドしたバイナリSHA-256も一致した。今回の再実行は独立対照20本。原本全件・既存公開全集合・Clang全件・全CTestは再測定していない。 [前回の公開測定](https://github.com/wakairo/NewLang_Evidence/tree/17345bdd603eec3f89b8992d38972f4efb91ac77/cycle22-review)

## 再現

`environment.txt` は基線、使用したRelease frontend-only構成とバイナリのhash。`run-controls.py COMPILER FIXED_INPUT_ROOT OUTDIR TRACE_C` は `FIXED_INPUT_ROOT/oracle.json` を使う。Release観測は `release-matrix.json`、両入口・監査・生成C・nativeの生記録は `release-raw.tar.gz`。GCCの `--wrap` は固定された確保番号だけを失敗させ、実取得したIDごとに解放を数える。

経路測定はソースを編集せず、Releaseのライブラリに、同じCマクロで `semantic_check.c` だけを `-O0 --coverage` でコンパイルした別オブジェクトをリンクした。コンパイル・リンクの実コマンドは `build-observer.txt`。二つのバイナリのループ対照のCHECK／C17／監査の終了状態、診断コード、生成CのSHA-256は24観測とも合致した。分岐の生のcountは `coverage.json`。監査込みの回数を通常CHECKに足し込まない。
