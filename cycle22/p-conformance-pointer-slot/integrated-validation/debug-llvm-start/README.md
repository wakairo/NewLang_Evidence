# 第22回 統合9ffeのLLVM Debug開始とT991成績

統合コンパイラ `9ffe9e0f87f94a2bcde508070204bd481ef2001e`、tree `74ed0e308031ed0bd89fd5878dd88596ce5eb7bf`。GCC/G++ 14.2.0とcurated静的LLVM 23.1.3を用いたDebug。通常の全targetを単一workerでビルドした。通常登録1,472件は固定c222と、2つのソース・ビルドルートを正規化した上で試験名、順序、コマンド、プロパティがすべて一致した。

通常ビルド完了は2026-12-29 04:07:20 UTC。別ビルドの承認済みT991 opt-inは2件ともPASS、04:07:40 UTCに完了。通常1,472件の全CTestは先行c222の終了と保全後の04:08:13 UTCに4 workersで開始した。開始時のcgroupはCPU 4相当、メモリ上限16 GiB。CTestに登録されたtimeoutを維持した。通常の全件成績は別途保全する。
