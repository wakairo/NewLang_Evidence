# 第12回の証拠の索引（2026-12-25〜26 JST）

基点は main `4be6b586`。採用は1本：main `fb4fdf46786330fbc5faffdc7bafcf24e0b5e110`（PR #2522、候補 `ba224ea385a382fef192023e7c49bf0b73c93239`）。CからPankを呼ぶ入口（PR #2521、`93776a1f`）、まとめて写す `copy_elements`、くり返しの引数どうしの関係を含む。

## 何を知る前に試料を固定したか

| 試料 | 固定した人と時点 | 結果（候補 `ba224ea3`） |
| --- | --- | --- |
| 独立原本37件（#2519） | R。13:13:45Z、候補の公開（13:17:31Z）より前。SHA-256で固定 | [基線](https://github.com/wakairo/NewLang_Compiler/issues/2519#issuecomment-8067243502) 正例0/23 → [候補](https://github.com/wakairo/NewLang_Compiler/issues/2519#issuecomment-8078482168) 19/23、止まるべき呼出し5/5件、誤受理0。[原本と期待値](https://github.com/wakairo/NewLang_Evidence/tree/7291b2539cbbbcb3ddda5a6b1aad71c9b08707d2/archive/cycle12-r-originals)は公開済みで、85ファイルのSHA-256は固定時の値と一致。**もう隠した試料としては使えない** |
| 入口149宣言・2,082対、くり返し1,355対（#2517） | T。候補より先。半分は非公開 | [結果](https://github.com/wakairo/NewLang_Compiler/issues/2517#issuecomment-8069974618) 誤受理0、mainからの減少0 |
| `copy_elements` 347対 | T。候補の後、流す前に、仕様の文だけから作って固定 | 同上。347対とも正誤を見分けた |
| くり返し `loops.py` 1,425本と基準（#2516） | F。候補より先 | [結果](https://github.com/wakairo/NewLang_Compiler/issues/2516#issuecomment-8069321359) 危険な1,058本を全部断り、正しい247本を受理 |
| 差し替えた15件、40関数、18件、知られた20件（#2518） | V。前の回から固定 | [境目](https://github.com/wakairo/NewLang_Compiler/issues/2518#issuecomment-8068707299) 12/15を生成に置き換え、[後退なし](https://github.com/wakairo/NewLang_Compiler/issues/2518#issuecomment-8068862534) |

## Cが手で書いた例（`c-probes/`）

- `entry/`：`n` は断られるべき例、`p` は正しい例、`t.c` は境目の13通りの呼び方。`n07` は書き損じ（知らない関数を呼ぶ）で、証拠に数えない。`t.c` で BAD と出る2行は、期待の方の誤り（同じ要素の型の範囲は重なってよい。§31.1）。直さずに残す。
- `loops/`：`gen.py` が作る21本。`bad_filter_c2` と `bad_two_init` は目的の検査の手前で止まるので、数えない。`ok_nest` は正しいのに断られる（残件）。

## 所在

| Track | commit |
| --- | --- |
| P #2514 | [1892eeb8](https://github.com/wakairo/NewLang_Evidence/tree/1892eeb8d7beb9889a918459d76b1f705d515416/p2514)、[da799841](https://github.com/wakairo/NewLang_Evidence/tree/da799841df9dfdaf617bb2e47396915ecebfb730/p2491_copy_elements) |
| P #2476（作っただけで採っていない版） | [結果](https://github.com/wakairo/NewLang_Compiler/issues/2476#issuecomment-8067975644) |
| F #2516 | [74bb407d](https://github.com/wakairo/NewLang_Evidence/tree/74bb407da87adf6e15a587d694ca4918109c95e5/f2516)、[f2514](https://github.com/wakairo/NewLang_Evidence/tree/74bb407da87adf6e15a587d694ca4918109c95e5/f2514) |
| T #2517 | [64d71323](https://github.com/wakairo/NewLang_Evidence/tree/64d71323109371965ad2105702b737d4392f9eca/archive/cycle12-results) |
| V #2518 | [e3963968](https://github.com/wakairo/NewLang_Evidence/tree/e3963968e38af517340458887acc0d408a7f7aad/v2518)、[da106a01](https://github.com/wakairo/NewLang_Evidence/tree/da106a0108d9d686a72aaa30091e1a7659167cb6/v2518/integrated) |
| M 入口の仕様 | [5e07a733](https://github.com/wakairo/NewLang_Evidence/tree/5e07a733058e70c50a91611b42a87ebd32f64169/m2491_c_entry) |
| M 整数の3つの文（未実装） | [19d62318](https://github.com/wakairo/NewLang_Evidence/tree/19d62318e295dfeb747268346cfe237c40394621/m2520_integers) |
| M・B 仕様の整備 | [#2520](https://github.com/wakairo/NewLang_Compiler/issues/2520) |
