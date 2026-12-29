# 第22回 単一値の要約を保持する候補のC比較

候補 `ae11dbd8bae921520636bba8f2c1050179b24b38`、tree `466dc534b4581a552cddde5d46780bd53fa0d5e0`。比較元 `fb131b48afbc9c6a2be9b7e0b4d6024c307fbc79`。両方を同じCloudで GCC14.2 Release frontend-only としてビルド。候補の `p2596_singleton_summary.unit` と `p2596_entries.integration` は2/2、#2557 の固定5形は両入口とも基線と一致。伸長バッファの通常、最初の確保失敗、伸長時失敗を strict C17 native で確認した。

G07原本は生成、GCC/Clang native、両計装で元の oracle に一致。CHECK最大RSSは基線1,296.7 MiB、候補933.8 MiB。B19は両CLIで `FIELD-STALE-BASE`、V07原本は両CLIで `P3-RESOURCE-LIMIT`。S30は両CLIで `USIZE-ADDITION-PRECISION`。上限だけ16→64のG07対照は候補のCHECKとC生成でも成功した。

## V07原本を同条件で交互に3回ずつ計測

測定順は基線1、候補1、候補2、基線2、基線3、候補3。同じ `--check`、原本SHA、Linux rusage の最大RSS・CPUを取得。P/Tの試験と並行したため、wall とCPUを分ける。全6回の先頭診断は `P3-RESOURCE-LIMIT`、exit 3。

| 各3回の中央値 | 基線 | 候補 |
| --- | ---: | ---: |
| wall 秒 | 18.3778 | 32.8169 |
| user CPU 秒 | 11.0942 | 18.4702 |
| system CPU 秒 | 2.9663 | 2.9461 |
| peak RSS KiB | 1,443,396 | 1,535,776 |

失敗するV07原本のuser CPUが約1.66倍。各同じ版の時間幅があり、単回wallを速度の結論にしない。局所候補の原本への費用は解消を確認するまで採用保留として扱う。元の形のV07合格は未確認。

[基線の固定資料](https://github.com/wakairo/NewLang_Evidence/tree/84dae78eaa187ef58f8c709c526f3653723b6ce7/cycle22/c-baseline) · [固定適合対照](https://github.com/wakairo/NewLang_Evidence/tree/4ea9436dcdbcc645793f8a6137719805403d2dec/cycle22/c-conformance)
