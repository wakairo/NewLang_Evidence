## Pank Minus 0.7.2（修正版）

`compiler-minus-0.7` と `compiler-minus-0.7.1` が、メモリの範囲外を読むプログラムを受理することがある不具合を直した版です。**前の版を使っている方は更新し、全部のソースを検査し直してください。** 言語の版は Minus 0.7 のままです。

- コミット：`ddb91f13e3eb73a507c6184c17af4f51e3277359`。[仕様](https://github.com/wakairo/NewLang_Compiler/blob/ddb91f13e3eb73a507c6184c17af4f51e3277359/docs/reference/NewLang_v0_spec.md) · [errata](https://github.com/wakairo/NewLang_Compiler/blob/ddb91f13e3eb73a507c6184c17af4f51e3277359/docs/reference/NewLang_Minus_0_7_Errata.md)

## 安全の修正

どちらも、関数が返す値や書く値の一部を、呼ぶ側が「起きない」と見落としていました。

- `bool` の値で分かれた中で、数えるくり返しを使う関数。 [#2713](https://github.com/wakairo/NewLang_Compiler/issues/2713)
- 持ち主の入った直和を返す関数の結果を `match` し、腕の中から早く `return` する関数。 [#2710](https://github.com/wakairo/NewLang_Compiler/issues/2710)

`ptr` を渡す呼出しを長く続けると、コンパイラがスタック不足で落ちる不具合も直しました。 [#2696](https://github.com/wakairo/NewLang_Compiler/issues/2696) 組み立てが、Debianなどの gcc 14 で止まる事もありません。

## 検証

- mainの全件CIは16件全部成功。
- 正解と比べる表 47,568本（誤り16,367本）で、誤受理は0本です。調べた集合での結果で、誤受理が無い事の証明ではありません。
- 独立の検証：誤ったプログラム24本の誤受理0、正しいプログラムは24本のうち23本を受理。 [#2702](https://github.com/wakairo/NewLang_Compiler/issues/2702)

## 0.7.1 から変わること

- 実行時に選んだ持ち主、くり返しで取り替える `HeapArray`、関数に分けた書き方で、通る形が増えました。
- **断られるようになる形があります**：`array_element(...)`（仕様に無い古い書き方。`element(array_span(r), i)` に直してください）、`unit` でない `main` の実行、`bool` の条件の中のくり返しの結果を使う形の一部（誤った推論で通っていた物がほとんどです）。リポジトリの例3,063本で比べると、0.7.1 が通して、この版が断る物は3本で、全部 `array_element` です。

## 既知の不具合

- 早い `return` の後で道が合流する形など、正しいプログラムを断ることが、まだ多くあります（`P13-JOIN-PRECISION` など）。
- 同じ `LifetimeDomain` の2つの根を、関数の中でどちらも終えてからDomainを終える形を断ります。
