# 第27回 #2270 の通常sourceと既存読取り観測

対象は実main `c7881021ab61c7154c15f9a3f8b850da4ad28a8e`／tree `02e6e31ea512f666b2e17df03bad03e519205e39`。106ソースのGitバイト列から計算したsource identity `de2c9222b163c588e3f8d582a9dd26a398fd4b88a25b6fd2b09969fa1623d9e1` が、共有Release frontend-onlyのheaderと実バイナリに一致した。CLI本体のSHA-256は `ab32d594624df938718b47aa0c70e0b37a13c70dbfb52cb3ecaad369a725879e`。ここでの測定はTの補助観測。独立Fと旧独立Rはそれぞれの台帳に従う。 [#2270](https://github.com/wakairo/NewLang_Compiler/issues/2270) · [独立F RELEASE](https://github.com/wakairo/NewLang_Compiler/issues/2270#issuecomment-8209786266) · [現行§§18.1d–e](https://github.com/wakairo/NewLang_Compiler/blob/c7881021ab61c7154c15f9a3f8b850da4ad28a8e/docs/reference/NewLang_v0_spec.md#L4578)

| 固定入力と入口 | 確認した検査層 |
| --- | --- |
| `p2199_owner_view.unit` の登録済み8正例 | 無改変の各sourceで通常CHECK、位置指定・名前付きC17、厳格C17 `-O0` でのコンパイルとnativeがすべて終了0。2入口の生成C17は各入力で同一バイト。実main Fullでは同じ8入力のread-only viewが6構成で実行成功した。 |
| `p2557/holding/exact-native.nl` | 初期化側の `loan_read` の閉鎖後にlive rootの `Owner` を組み立てて `deposit` に値で渡す既存正例。同じ通常入口・厳格C17/nativeで終了0、2入口の生成C17は同一バイト。sourceには両ownerを後で終了して値17・23を照合する分岐がある。 |
| 旧p2193由来の登録済み6ファイルと旧`p733/active_loan.nl` | 現行のCLI台帳は通常の位置指定CLIで終了3／第一診断 `P3-UNKNOWN-TYPE`。GCCとASan a1の固定main Fullで台帳全体が成功。これらの観測は入口の型解決層まで。旧 `p2193_whole_transport_native.integration` は現行CTest登録から外れている。 |

[p2199の正例とview登録](https://github.com/wakairo/NewLang_Compiler/blob/c7881021ab61c7154c15f9a3f8b850da4ad28a8e/CMakeLists.txt#L2132) · [typed carrier正例](https://github.com/wakairo/NewLang_Compiler/blob/c7881021ab61c7154c15f9a3f8b850da4ad28a8e/tests/p2557/holding/exact-native.nl) · [入口別の実測とハッシュ](results.json) · [固定mainの原ログ](../post-2645-main/job-log-excerpts.json)

p2199のread-only viewは公開sourceから登録したunitを普通に `main()` で検査し、選ばれた実callのIF正常辺とReturnを読む。辺ごとに結果の実package、元のAllocationと全Storage範囲、選んだbackingのlive、他方の解放を確認する。CLIの `--trace-definition-proofs` は各入力で `bodies` を記録した。`--audit-summaries` は9件とも終了0だが、8件の `choose_packet` の監査行32件は `takes another owner or link`、typed carrier正例の `deposit` の監査行4件は `lends a link` でいずれも比較の対象から外れ、`confirmed=0`。監査行の件数は実call siteの個数とは別である。 [read-only view実装](https://github.com/wakairo/NewLang_Compiler/blob/c7881021ab61c7154c15f9a3f8b850da4ad28a8e/tests/p2199/owned_view.c#L22) · [既存監査の出力と台帳個票](read-only-observations.json)

#2270の追加観測には、同じ実carrierについて、source側の貸出の終了と通常moveの前後で、元placeの可用性、新しいplace、関連する元backing・Domainが読めることが必要。辺の相関には、各実callと到達辺に対応するactual・formal・resultの関係を、同じ検査世界から一続きに読み取る証拠が必要。今回のp2199 viewは辺と結果packageまで、typed carrier正例は通常の値渡しと後続nativeまでを観測した。既存のsource拒否とrollbackのCTestは実mainで実行成功。nativeの観測値は既存正例の終了0で、この測定で確保成功・失敗の実行分岐数は未計測。 [先行Tの到達層と最小観測](https://github.com/wakairo/NewLang_Compiler/issues/2270#issuecomment-7701147099) · [§§34.2–34.3](https://github.com/wakairo/NewLang_Compiler/blob/c7881021ab61c7154c15f9a3f8b850da4ad28a8e/docs/reference/NewLang_v0_spec.md#L8858)

復元用スクリプトは、固定Gitオブジェクトを持つリポジトリと照合済みRelease CLIのパスを指定して起動する。採取先は新しいディレクトリ。

```sh
python3 measure-public-owner.py <compiler-repo> <fixed-newlangc> <new-observation-directory>
```
