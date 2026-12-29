# 第24回 Track P · §18.1c 保管先の置換の試作

Compiler の基線は `a7d6f11abb83f458a0806242932b3217d4a47478`（tree `a8bbd7effde4d5082b8dd3b602319426a3ecf2b0`）。GCC 14.2 Release frontend-only の通常の `--check` と `--emit-c17-to` を使った。`inputs/exact-native.nl` と `inputs/lexical-native.nl` は前回の原本および対照と同じバイト列。 [第24回の範囲](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8181659945) [原本の前回固定](https://github.com/wakairo/NewLang_Evidence/tree/35a3206ee09d286d86961b8b63286835bfb9f1b9/cycle23/c-holding-lexical)

## 到達点

- 固定試作 `72ec105a3d4ac9e8fad212e4b8f8657e26e87c8c`（tree `9f10cce2529ec1a82795d68e68ed24046f640466`）で型完成、条文の `deposit` 定義、同じ `Held` に書く実呼出しまで確認した。二つの live typed root とそれぞれの Allocation・LifetimeDomain を使う。貸す対象は `Holding` の独立した字句 place。通常の Change が旧 occurrence を閉じ、新 occurrence を作る。旧値を処理してキー17、更新後の保管先を処理してキー23。実行中の確保数と解放順を追跡した。
- exact helper、字句的 `replace`、型名・変種名・helper名・field名を変えた exact helper の3形が両入口で受理された。各形で通常と ASan/UBSan、GCC14/Clang23 の O0/O2、確保失敗なし・先頭失敗・後続失敗を実行した。各24件、計72件。trace は順に `A1:40 A2:40 F1 F2`、`N1:40`、`A1:40 N2:40 F1`。
- `Held` の by-value 構築と exhaustive match の一確保対照は初回確保の成功・失敗を合わせて16件。基線の字句 owner 対照は二確保の3経路を24件。生成したCの複製は `c17/`。
- `Empty` 放棄、実旧値の放棄、実旧値の二重消費、wildcard、誤payload、誤Domain、貸出refの逃避、read貸出の書込み、read formal、旧値を返さないhelper、payloadの名前付きborrowを各入口で拒否した。各C17拒否では名前付きの既存出力を保存した。payloadの名前付きborrowは現行の精度境界を保つ対照。

## 残件

条文の完全ハーネスは `empty_or_end(Holding)` の独立の型検査で `P8-SIGNATURE-PRECISION`。同等の字句形は実 `Empty` に対する非到達 `Held` 腕に置いた仮の payload から実owner fieldを得られず `P5-AGGREGATE-VALUE-UNSUPPORTED`。次の変更には独立検査の相対条件と実callのvariant別実値照合が要る。仮のownerをcallerの実発行済み権限に代用していない。原本への適合判定と採用は保留。

## 版ごとの復元

差分は各々を基線に適用する。探索版のソースと判定を保存した。初回置換版では名前付き constructor qualifier に型構文ノードが存在すると仮定したため `check_type` で終了シグナル11。修正版で両入口を再確認し、実C生成が残る版も記録した。最後の版はworld sealを保ち、同じ字句 place・incarnation・fork prefixと、当該枝で検査したwrite loanを照合して、書換え後の現在値をC17へ渡す。

| 差分 | tree | 計測時のコンパイラSHA-256 |
| --- | --- | --- |
| 基線 | `a8bbd7effde4d5082b8dd3b602319426a3ecf2b0` | `347544c77e35798bfec10d65d5de298dc40c673097bbe84813f74076dfc6ecd7` |
| `01-layout.diff` | `34950d22b018af022f9a26f55e49a318827db831` | `ad6e76f287080cb2de07dddb976a3f332751c99cf63842d99c261de1a09b16c6` |
| `02-value.diff` | `1fbb6b9f645e32a88c7b28ad1247705d5ccfd41a` | `9740fdb468a80e2a16c7930c4ea372b70c05c4f23f5c7f307c237eda41a07578` |
| `03-replace.diff` | `2756d869e5498766de6166cbcddbafe030ce8ba4` | `26c2ceb2493784c94f1579f1fe519fa147ec8d53e3b921a1fcc1ecb74b760fc6` |
| `04-fixed-replace.diff` | `6b27a915766c3adb5085f66141ef94b34bd502f0` | `98f29d31f067328c2e74b4a0bc2a3520307311459de83e5d429a3fd41b27a3fb` |
| `05-custody-move.diff` と `custody-move.bundle` | `9f10cce2529ec1a82795d68e68ed24046f640466` | `4625e41cbce0af48104f38f313d60368bad3a3c7467f4aaf950d054baad41a3e` |

`inspect.py` は `inputs/` を持つこのディレクトリから `python inspect.py <results-dir> <absolute-newlangc-path>` で実行する。Bash の `run-native` は `<基線Compilerツリー> <Clang 23 clang絶対パス> <生成Cのディレクトリ> <拡張子を除いたソース名> <確保数>` を受ける。基線の `tests/p2507/trace.c` が実malloc/calloc/freeを計測する。固定時のCMakeは `-DCMAKE_BUILD_TYPE=Release -DNEWLANG_FRONTEND_ONLY=ON -DCMAKE_C_COMPILER=/usr/bin/gcc-14`、ビルドは `--target newlangc --parallel 1`。バイナリSHAは当日の計測値であり、差分復元はtreeを照合する。

ループ一般化の再検査は既存の助言原本10形で行った。局所的な次の順序は、同じdomain ownerと独立したCopy counter、実ptr/Allocation/Domainの同一worldの再束縛、複数ownerの順序変更。後者で対応が表現できなければ合流の精度拒否を維持する。各continueの通常の合流とraw join、break・returnの退出責務は共通経路で再検証する。 [ループ助言原本](https://github.com/wakairo/NewLang_Evidence/tree/b0829ed92d057be86f8b97fb1a6b39606ec06e99/advisor-probes/compiler-a7d6f11a/shapes)

## 回帰と保全

固定試作は、既存の重点8登録が通過した。初回の `p2596_exchange` は `newlangc_first_never` の未ビルドで停止した。指定された `never` と `always` の二つを同じソースからビルドし、同じ登録を再実行して成功した。元のログも保存した。助言原本の `shapes` と `sum-hand` の39件は基線と固定試作で終了コードと先頭診断が一致した。`compiler-restore.tsv` は公開基線を新規取得した別リポジトリで全5差分のtreeとbundleの元commit・親を確認した記録。
