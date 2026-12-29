# Cによるループ対照の先行確認

Fが独立実行前に固定したループ対照を、Cが手元のGCC14.2 Debug＋LLVM CLIで先行実行しました。コンパイラのSHA-256は候補と同じで、候補間の差は診断試験2本と開発運用文です。F自身のビルド・実行と、型付きbyteの追加対照は別です。 [Fの事前予測](https://github.com/wakairo/NewLang_Evidence/blob/e24b9ecb6a576efff42fe08ef8500b18910102f5/cycle25/f-independent-8191005246/predictions.md)

- 3周してBreakする形と、両ownerを解放してReturnする形がCHECKと名前付きC17で成功。実C17をGCC14 `-O2` の厳しい警告設定で実行し、通常 `A1:1 A2:1 F2 F1`、初回確保失敗 `N1:1`、2回目確保失敗 `A1:1 N2:1 F1` を両形で観測しました。
- 2回目の確保失敗での解放漏れ、元Allocationの交換、異なるDomainでの読取り、loan外への持出し、Returnでの解放漏れは、順に `P6-AVAILABILITY-JOIN`、`P14-LOOP-CARRY`、`ALLOCATED-DOMAIN-MISMATCH`、`P8-EXIT-DEPENDENCY`、`P5-SCOPE-OBLIGATION` でした。各拒否を両入口で観測し、名前付き出力の元のバイト列を保全しました。

変形前後の入力、生成C17の正例2点、実行の原ログと両入口の診断出力を保存しました。
