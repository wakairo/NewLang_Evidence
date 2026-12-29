# Cによるループ対照の先行確認

Fが独立実行前に固定した対照を、Cが手元のGCC14.2 Debug＋LLVM CLIで先行実行しました。コンパイラのSHA-256は候補と同じで、候補間の差は診断試験2本と開発運用文です。F自身のビルド・実行は別です。 [Fの事前予測](https://github.com/wakairo/NewLang_Evidence/blob/e24b9ecb6a576efff42fe08ef8500b18910102f5/cycle25/f-independent-8191005246/predictions.md)

- 3周してBreakする形と、両ownerを解放してReturnする形がCHECKと名前付きC17で成功。実C17をGCC14 `-O2` の厳しい警告設定で実行し、通常 `A1:1 A2:1 F2 F1`、初回確保失敗 `N1:1`、2回目確保失敗 `A1:1 N2:1 F1` を両形で観測しました。
- 2回目の確保失敗での解放漏れ、元Allocationの交換、異なるDomainでの読取り、loan外への持出し、Returnでの解放漏れは、順に `P6-AVAILABILITY-JOIN`、`P14-LOOP-CARRY`、`ALLOCATED-DOMAIN-MISMATCH`、`P8-EXIT-DEPENDENCY`、`P5-SCOPE-OBLIGATION` でした。各拒否を両入口で観測し、名前付き出力の元のバイト列を保全しました。

変形前後の入力、生成C17の正例2点、実行の原ログと両入口の診断出力を保存しました。

## 型付きbyte配列の実行比較

同じ長さ3と異なる長さ3・5の2組で、2つの別領域を同時に確保しました。元の配列を直接渡す対照と、`Delivery` を二段中継して実体を渡す対照で、長さと解放元・解放順を照合。GCC14 strict C17 `-O2` で通常と4つの確保失敗を実行し、5条件すべての確保・解放列が一致しました。移転済み配列の再使用は `P3-USE-AFTER-CONSUME`、終了漏れは `P5-SCOPE-OBLIGATION` でCHECKと名前付きC17が拒否し、元の出力を保全しました。この対照ではコンパイラが要約を使った箇所を別途計測していません。初回入力では `assert` の中のloan式が構文上の制限で拒否されたため、値を `let` で受け取ってから比較しています。 [中継・実体の対照](byte-pair/trace.tsv)
