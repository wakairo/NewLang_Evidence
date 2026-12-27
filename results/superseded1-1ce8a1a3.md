# superseded1-1ce8a1a3

## 正しい例

| 組 | 本数 | CHECK 受理 | C の生成に失敗 | C のコンパイルに失敗 | 4つの形で全部正しく動いた |
| --- | --- | --- | --- | --- | --- |
| large | 2 | 0 | 0 | 0 | 0 |
| short | 6 | 6 | 0 | 0 | 6 |
| merge | 15 | 14 | 0 | 0 | 14 |
| other | 15 | 0 | 0 | 0 | 0 |

## 悪い例

| 組 | 誤受理 | 見分けた（semantic） | 見分けた（precision） | 別の所で停止 | 証拠なし |
| --- | --- | --- | --- | --- | --- |
| bad | 0 | 22 | 12 | 1 | 0 |
| bad_empty_main | 0 | 22 | 12 | 1 | 0 |

## 検査の時間（秒）と最大のメモリ（MiB）

| 組 | 本数 | 中央値 | p95 | 最長 | 最大のメモリ |
| --- | --- | --- | --- | --- | --- |
| 小さい物・受理 | 20 | 0.013 | 0.051 | 0.368 | 188.8 |
| 小さい物・拒否 | 74 | 0.002 | 0.004 | 0.017 | 16.9 |
| large/L1（拒否） | 1 | 15.711 | 15.711 | 15.711 | 2304.9 |
| large/L2（拒否） | 1 | 16.898 | 16.898 | 16.898 | 8692.8 |
| bad/g01（拒否） | 1 | 14.880 | 14.880 | 14.880 | 2304.9 |
| bad/g02（拒否） | 1 | 1.911 | 1.911 | 1.911 | 298.8 |
| bad/g03（拒否） | 1 | 0.059 | 0.059 | 0.059 | 17.9 |
| bad/g04（拒否） | 1 | 0.010 | 0.010 | 0.010 | 16.9 |
| bad/g05（拒否） | 1 | 0.149 | 0.149 | 0.149 | 37.3 |
| bad/g06（拒否） | 1 | 0.688 | 0.688 | 0.688 | 286.2 |
| bad_empty_main/g01（拒否） | 1 | 2.345 | 2.345 | 2.345 | 394.6 |
| bad_empty_main/g02（拒否） | 1 | 1.896 | 1.896 | 1.896 | 297.2 |
| bad_empty_main/g03（拒否） | 1 | 0.057 | 0.057 | 0.057 | 17.6 |
| bad_empty_main/g04（拒否） | 1 | 0.010 | 0.010 | 0.010 | 16.9 |
| bad_empty_main/g05（拒否） | 1 | 0.145 | 0.145 | 0.145 | 37.2 |
| bad_empty_main/g06（拒否） | 1 | 0.378 | 0.378 | 0.378 | 62.3 |

## 1本ごと

| 組/名前 | CHECK | 判定 | 秒 | MiB | 診断又は実行 |
| --- | --- | --- | --- | --- | --- |
| short/s01 | 0 |  | 0.368 | 188.8 | gcc-san=ok gcc-O3=ok clang-san=ok clang-O3=ok |
| short/s02 | 0 |  | 0.011 | 16.9 | gcc-san=ok gcc-O3=ok clang-san=ok clang-O3=ok |
| short/s03 | 0 |  | 0.051 | 27.6 | gcc-san=ok gcc-O3=ok clang-san=ok clang-O3=ok |
| short/s04 | 0 |  | 0.048 | 20.8 | gcc-san=ok gcc-O3=ok clang-san=ok clang-O3=ok |
| short/s05 | 0 |  | 0.008 | 16.9 | gcc-san=ok gcc-O3=ok clang-san=ok clang-O3=ok |
| short/s06 | 0 |  | 0.029 | 23.3 | gcc-san=ok gcc-O3=ok clang-san=ok clang-O3=ok |
| merge/m01 | 0 |  | 0.005 | 16.9 | gcc-san=ok gcc-O3=ok clang-san=ok clang-O3=ok |
| merge/m02 | 0 |  | 0.023 | 16.9 | gcc-san=ok gcc-O3=ok clang-san=ok clang-O3=ok |
| merge/m03 | 0 |  | 0.003 | 16.9 | gcc-san=ok gcc-O3=ok clang-san=ok clang-O3=ok |
| merge/m04 | 0 |  | 0.004 | 16.9 | gcc-san=ok gcc-O3=ok clang-san=ok clang-O3=ok |
| merge/m05 | 0 |  | 0.014 | 16.9 | gcc-san=ok gcc-O3=ok clang-san=ok clang-O3=ok |
| merge/m06 | 0 |  | 0.021 | 16.9 | gcc-san=ok gcc-O3=ok clang-san=ok clang-O3=ok |
| merge/m07 | 0 |  | 0.010 | 16.9 | gcc-san=ok gcc-O3=ok clang-san=ok clang-O3=ok |
| merge/m08 | 0 |  | 0.007 | 16.9 | gcc-san=ok gcc-O3=ok clang-san=ok clang-O3=ok |
| merge/m09 | 0 |  | 0.024 | 16.9 | gcc-san=ok gcc-O3=ok clang-san=ok clang-O3=ok |
| merge/m10 | 3 |  | 0.002 | 16.9 | cases/merge/m10.nl:9:36-9:68: error(precision)[SPAN-ELEMENT-BOUNDS]: element needs an index below the span length |
| merge/m11 | 0 |  | 0.006 | 16.9 | gcc-san=ok gcc-O3=ok clang-san=ok clang-O3=ok |
| merge/m12 | 0 |  | 0.005 | 16.9 | gcc-san=ok gcc-O3=ok clang-san=ok clang-O3=ok |
| merge/m13 | 0 |  | 0.018 | 16.9 | gcc-san=ok gcc-O3=ok clang-san=ok clang-O3=ok |
| merge/m14 | 0 |  | 0.011 | 16.9 | gcc-san=ok gcc-O3=ok clang-san=ok clang-O3=ok |
| merge/m15 | 0 |  | 0.014 | 16.9 | gcc-san=ok gcc-O3=ok clang-san=ok clang-O3=ok |
| other/o01 | 3 |  | 0.002 | 16.9 | cases/other/o01.nl:6:15-6:41: error(precision)[SPAN-ELEMENT-BOUNDS]: element needs an index below the span length |
| other/o02 | 3 |  | 0.002 | 16.9 | cases/other/o02.nl:6:11-6:12: error(precision)[INTEGER-ARITHMETIC-PRECISION]: the integer arithmetic precondition cannot be proved |
| other/o03 | 3 |  | 0.017 | 16.9 | cases/other/o03.nl:5:27-5:28: error(precision)[INTEGER-ARITHMETIC-PRECISION]: the integer arithmetic precondition cannot be proved |
| other/o04 | 3 |  | 0.003 | 16.9 | cases/other/o04.nl:8:42-8:43: error(precision)[INTEGER-ARITHMETIC-PRECISION]: the integer arithmetic precondition cannot be proved |
| other/o05 | 3 |  | 0.003 | 16.9 | cases/other/o05.nl:10:44-10:45: error(precision)[INTEGER-ARITHMETIC-PRECISION]: the integer arithmetic precondition cannot be proved |
| other/o06 | 3 |  | 0.004 | 16.9 | cases/other/o06.nl:10:15-10:39: error(precision)[SPAN-ELEMENT-BOUNDS]: element needs an index below the span length |
| other/o07 | 3 |  | 0.002 | 16.9 | cases/other/o07.nl:9:23-9:24: error(precision)[INTEGER-ARITHMETIC-PRECISION]: the integer arithmetic precondition cannot be proved |
| other/o08 | 3 |  | 0.005 | 16.9 | cases/other/o08.nl:9:15-9:56: error(precision)[SPAN-ELEMENT-BOUNDS]: element needs an index below the span length |
| other/o09 | 3 |  | 0.002 | 16.9 | cases/other/o09.nl:9:14-9:39: error(precision)[SPAN-ELEMENT-BOUNDS]: element needs an index below the span length |
| other/o10 | 3 |  | 0.002 | 16.9 | cases/other/o10.nl:7:20-7:54: error(precision)[SPAN-SUBSPAN-BOUNDS]: subspan needs proved start and extent |
| other/o11 | 3 |  | 0.004 | 16.9 | cases/other/o11.nl:6:15-6:39: error(precision)[SPAN-ELEMENT-BOUNDS]: element needs an index below the span length |
| other/o12 | 3 |  | 0.003 | 16.9 | cases/other/o12.nl:10:37-10:38: error(precision)[INTEGER-ARITHMETIC-PRECISION]: the integer arithmetic precondition cannot be proved |
| other/o13 | 3 |  | 0.002 | 16.9 | cases/other/o13.nl:8:40-8:41: error(precision)[INTEGER-ARITHMETIC-PRECISION]: the integer arithmetic precondition cannot be proved |
| other/o14 | 3 |  | 0.003 | 16.9 | cases/other/o14.nl:8:18-8:46: error(precision)[SPAN-ELEMENT-BOUNDS]: element needs an index below the span length |
| other/o15 | 3 |  | 0.002 | 16.9 | cases/other/o15.nl:9:29-9:30: error(precision)[INTEGER-ARITHMETIC-PRECISION]: the integer arithmetic precondition cannot be proved |
| large/L1 | 3 |  | 15.711 | 2304.9 | cases/large/L1.nl:261:9-277:10: error(host)[P13-BRANCH-WORK-LIMIT]: finite branch checking/replay work budget exceeded |
| large/L2 | 3 |  | 16.898 | 8692.8 | cases/large/L2.nl:65:19-65:42: error(host)[P3-RESOURCE-LIMIT]: one entry and all of its calls have more than 4096 values, and each call checks the body of its function again; make the calls in a loop, |
| bad/d01 | 3 | identified-semantic | 0.002 | 16.9 | cases/bad/d01.nl:2:5-2:49: error(semantic)[P6-AVAILABILITY-JOIN]: outer non-Copy availability differs between normal arms |
| bad/d02 | 3 | identified-semantic | 0.001 | 16.9 | cases/bad/d02.nl:6:18-6:22: error(semantic)[P3-USE-AFTER-CONSUME]: use of consumed semantic binding |
| bad/d03 | 3 | identified-semantic | 0.002 | 16.9 | cases/bad/d03.nl:10:32-10:33: error(semantic)[P3-USE-AFTER-CONSUME]: use of consumed semantic binding |
| bad/d04 | 3 | identified-semantic | 0.001 | 16.9 | cases/bad/d04.nl:2:15-2:42: error(semantic)[P6-AVAILABILITY-JOIN]: outer non-Copy availability differs between normal arms |
| bad/d05 | 3 | identified-semantic | 0.001 | 16.9 | cases/bad/d05.nl:5:13-5:36: error(semantic)[P14-CONTINUE-AVAILABILITY]: captured outer non-Copy availability must equal loop entry |
| bad/g01 | 3 | identified-semantic | 14.880 | 2304.9 | cases/bad/g01.nl:570:13-575:14: error(semantic)[P6-AVAILABILITY-JOIN]: outer non-Copy availability differs between normal arms |
| bad/g02 | 3 | identified-precision | 1.911 | 298.8 | cases/bad/g02.nl:437:27-437:70: error(precision)[SPAN-SUBSPAN-BOUNDS]: subspan needs proved start and extent |
| bad/g03 | 3 | identified-precision | 0.059 | 17.9 | cases/bad/g03.nl:256:25-256:45: error(precision)[SPAN-ELEMENT-BOUNDS]: element needs an index below the span length |
| bad/g04 | 3 | identified-semantic | 0.010 | 16.9 | cases/bad/g04.nl:224:40-224:45: error(semantic)[P3-USE-AFTER-CONSUME]: use of consumed semantic binding |
| bad/g05 | 3 | identified-precision | 0.149 | 37.3 | cases/bad/g05.nl:547:19-547:45: error(precision)[SPAN-ELEMENT-BOUNDS]: element needs an index below the span length |
| bad/g06 | 3 | identified-semantic | 0.688 | 286.2 | cases/bad/g06.nl:380:34-380:35: error(semantic)[P3-USE-AFTER-CONSUME]: use of consumed semantic binding |
| bad/k01 | 3 | identified-semantic | 0.002 | 16.9 | cases/bad/k01.nl:2:5-2:49: error(semantic)[P6-AVAILABILITY-JOIN]: outer non-Copy availability differs between normal arms |
| bad/k02 | 3 | identified-semantic | 0.001 | 16.9 | cases/bad/k02.nl:2:5-5:6: error(semantic)[P6-AVAILABILITY-JOIN]: outer non-Copy availability differs between normal arms |
| bad/k03 | 3 | identified-semantic | 0.002 | 16.9 | cases/bad/k03.nl:12:9-12:10: error(semantic)[P5-SCOPE-OBLIGATION]: non-Discardable local remains available at block exit |
| bad/k04 | 3 | identified-semantic | 0.001 | 16.9 | cases/bad/k04.nl:3:38-3:39: error(semantic)[P5-SCOPE-OBLIGATION]: non-Discardable local remains available at block exit |
| bad/k05 | 3 | identified-semantic | 0.002 | 16.9 | cases/bad/k05.nl:11:9-11:10: error(semantic)[P5-SCOPE-OBLIGATION]: non-Discardable local remains available at block exit |
| bad/k06 | 3 | identified-semantic | 0.002 | 16.9 | cases/bad/k06.nl:7:39-7:40: error(semantic)[P5-SCOPE-OBLIGATION]: non-Discardable local remains available at block exit |
| bad/u01 | 3 | identified-semantic | 0.002 | 16.9 | cases/bad/u01.nl:3:15-3:16: error(semantic)[P3-USE-AFTER-CONSUME]: use of consumed semantic binding |
| bad/u02 | 3 | identified-semantic | 0.002 | 16.9 | cases/bad/u02.nl:4:15-4:16: error(semantic)[P3-USE-AFTER-CONSUME]: use of consumed semantic binding |
| bad/u03 | 3 | identified-semantic | 0.002 | 16.9 | cases/bad/u03.nl:4:22-4:23: error(semantic)[P3-REF-CONFLICT]: operation conflicts with a live reference capability |
| bad/u04 | 3 | identified-semantic | 0.001 | 16.9 | cases/bad/u04.nl:4:16-4:17: error(semantic)[P3-USE-AFTER-CONSUME]: use of consumed semantic binding |
| bad/u05 | 3 | identified-semantic | 0.002 | 16.9 | cases/bad/u05.nl:3:23-3:24: error(semantic)[P3-USE-AFTER-CONSUME]: use of consumed semantic binding |
| bad/u06 | 3 | identified-semantic | 0.001 | 16.9 | cases/bad/u06.nl:5:23-5:24: error(semantic)[P3-USE-AFTER-CONSUME]: use of consumed semantic binding |
| bad/v01 | 3 | elsewhere | 0.002 | 16.9 | cases/bad/v01.nl:5:36-5:37: error(precision)[INTEGER-ARITHMETIC-PRECISION]: the integer arithmetic precondition cannot be proved |
| bad/v02 | 3 | identified-semantic | 0.001 | 16.9 | cases/bad/v02.nl:6:18-6:19: error(semantic)[INTEGER-DIVISOR-ZERO]: the divisor must be nonzero |
| bad/v03 | 3 | identified-semantic | 0.002 | 16.9 | cases/bad/v03.nl:6:23-6:24: error(semantic)[INTEGER-ARITHMETIC-RANGE]: the mathematical result is outside the integer type's range |
| bad/v04 | 3 | identified-precision | 0.002 | 16.9 | cases/bad/v04.nl:6:26-6:27: error(precision)[INTEGER-ARITHMETIC-PRECISION]: the integer arithmetic precondition cannot be proved |
| bad/v05 | 3 | identified-precision | 0.002 | 16.9 | cases/bad/v05.nl:6:13-6:48: error(precision)[SPAN-SUBSPAN-BOUNDS]: subspan needs proved start and extent |
| bad/v06 | 3 | identified-precision | 0.002 | 16.9 | cases/bad/v06.nl:7:14-7:35: error(precision)[SPAN-ELEMENT-BOUNDS]: element needs an index below the span length |
| bad/v07 | 3 | identified-precision | 0.002 | 16.9 | cases/bad/v07.nl:5:14-5:33: error(precision)[SPAN-ELEMENT-BOUNDS]: element needs an index below the span length |
| bad/w01 | 3 | identified-precision | 0.001 | 16.9 | cases/bad/w01.nl:2:10-2:23: error(precision)[SPAN-ELEMENT-BOUNDS]: element needs an index below the span length |
| bad/w02 | 3 | identified-precision | 0.001 | 16.9 | cases/bad/w02.nl:2:11-2:12: error(precision)[INTEGER-ARITHMETIC-PRECISION]: the integer arithmetic precondition cannot be proved |
| bad/w03 | 3 | identified-precision | 0.001 | 16.9 | cases/bad/w03.nl:2:5-2:10: error(precision)[NUMERIC-CONVERSION-PRECISION]: evaluated integer is not proved to fit the destination type |
| bad/w04 | 3 | identified-precision | 0.002 | 16.9 | cases/bad/w04.nl:4:9-4:32: error(precision)[SPAN-SUBSPAN-BOUNDS]: subspan needs proved start and extent |
| bad/w05 | 3 | identified-precision | 0.001 | 16.9 | cases/bad/w05.nl:2:5-2:28: error(precision)[SPAN-COPY-LENGTH]: copy_elements needs proved equal lengths |
| bad_empty_main/d01 | 3 | identified-semantic | 0.001 | 16.9 | cases/bad_empty_main/d01.nl:2:5-2:49: error(semantic)[P6-AVAILABILITY-JOIN]: outer non-Copy availability differs between normal arms |
| bad_empty_main/d02 | 3 | identified-semantic | 0.001 | 16.9 | cases/bad_empty_main/d02.nl:6:18-6:22: error(semantic)[P3-USE-AFTER-CONSUME]: use of consumed semantic binding |
| bad_empty_main/d03 | 3 | identified-semantic | 0.002 | 16.9 | cases/bad_empty_main/d03.nl:10:32-10:33: error(semantic)[P3-USE-AFTER-CONSUME]: use of consumed semantic binding |
| bad_empty_main/d04 | 3 | identified-semantic | 0.001 | 16.9 | cases/bad_empty_main/d04.nl:2:15-2:42: error(semantic)[P6-AVAILABILITY-JOIN]: outer non-Copy availability differs between normal arms |
| bad_empty_main/d05 | 3 | identified-semantic | 0.002 | 16.9 | cases/bad_empty_main/d05.nl:5:13-5:36: error(semantic)[P14-CONTINUE-AVAILABILITY]: captured outer non-Copy availability must equal loop entry |
| bad_empty_main/g01 | 3 | identified-semantic | 2.345 | 394.6 | cases/bad_empty_main/g01.nl:570:13-575:14: error(semantic)[P6-AVAILABILITY-JOIN]: outer non-Copy availability differs between normal arms |
| bad_empty_main/g02 | 3 | identified-precision | 1.896 | 297.2 | cases/bad_empty_main/g02.nl:437:27-437:70: error(precision)[SPAN-SUBSPAN-BOUNDS]: subspan needs proved start and extent |
| bad_empty_main/g03 | 3 | identified-precision | 0.057 | 17.6 | cases/bad_empty_main/g03.nl:256:25-256:45: error(precision)[SPAN-ELEMENT-BOUNDS]: element needs an index below the span length |
| bad_empty_main/g04 | 3 | identified-semantic | 0.010 | 16.9 | cases/bad_empty_main/g04.nl:224:40-224:45: error(semantic)[P3-USE-AFTER-CONSUME]: use of consumed semantic binding |
| bad_empty_main/g05 | 3 | identified-precision | 0.145 | 37.2 | cases/bad_empty_main/g05.nl:547:19-547:45: error(precision)[SPAN-ELEMENT-BOUNDS]: element needs an index below the span length |
| bad_empty_main/g06 | 3 | identified-semantic | 0.378 | 62.3 | cases/bad_empty_main/g06.nl:380:34-380:35: error(semantic)[P3-USE-AFTER-CONSUME]: use of consumed semantic binding |
| bad_empty_main/k01 | 3 | identified-semantic | 0.001 | 16.9 | cases/bad_empty_main/k01.nl:2:5-2:49: error(semantic)[P6-AVAILABILITY-JOIN]: outer non-Copy availability differs between normal arms |
| bad_empty_main/k02 | 3 | identified-semantic | 0.001 | 16.9 | cases/bad_empty_main/k02.nl:2:5-5:6: error(semantic)[P6-AVAILABILITY-JOIN]: outer non-Copy availability differs between normal arms |
| bad_empty_main/k03 | 3 | identified-semantic | 0.002 | 16.9 | cases/bad_empty_main/k03.nl:12:9-12:10: error(semantic)[P5-SCOPE-OBLIGATION]: non-Discardable local remains available at block exit |
| bad_empty_main/k04 | 3 | identified-semantic | 0.001 | 16.9 | cases/bad_empty_main/k04.nl:3:38-3:39: error(semantic)[P5-SCOPE-OBLIGATION]: non-Discardable local remains available at block exit |
| bad_empty_main/k05 | 3 | identified-semantic | 0.002 | 16.9 | cases/bad_empty_main/k05.nl:11:9-11:10: error(semantic)[P5-SCOPE-OBLIGATION]: non-Discardable local remains available at block exit |
| bad_empty_main/k06 | 3 | identified-semantic | 0.002 | 16.9 | cases/bad_empty_main/k06.nl:7:39-7:40: error(semantic)[P5-SCOPE-OBLIGATION]: non-Discardable local remains available at block exit |
| bad_empty_main/u01 | 3 | identified-semantic | 0.001 | 16.9 | cases/bad_empty_main/u01.nl:3:15-3:16: error(semantic)[P3-USE-AFTER-CONSUME]: use of consumed semantic binding |
| bad_empty_main/u02 | 3 | identified-semantic | 0.001 | 16.9 | cases/bad_empty_main/u02.nl:4:15-4:16: error(semantic)[P3-USE-AFTER-CONSUME]: use of consumed semantic binding |
| bad_empty_main/u03 | 3 | identified-semantic | 0.001 | 16.9 | cases/bad_empty_main/u03.nl:4:22-4:23: error(semantic)[P3-REF-CONFLICT]: operation conflicts with a live reference capability |
| bad_empty_main/u04 | 3 | identified-semantic | 0.001 | 16.9 | cases/bad_empty_main/u04.nl:4:16-4:17: error(semantic)[P3-USE-AFTER-CONSUME]: use of consumed semantic binding |
| bad_empty_main/u05 | 3 | identified-semantic | 0.001 | 16.9 | cases/bad_empty_main/u05.nl:3:23-3:24: error(semantic)[P3-USE-AFTER-CONSUME]: use of consumed semantic binding |
| bad_empty_main/u06 | 3 | identified-semantic | 0.001 | 16.9 | cases/bad_empty_main/u06.nl:5:23-5:24: error(semantic)[P3-USE-AFTER-CONSUME]: use of consumed semantic binding |
| bad_empty_main/v01 | 3 | elsewhere | 0.001 | 16.9 | cases/bad_empty_main/v01.nl:5:36-5:37: error(precision)[INTEGER-ARITHMETIC-PRECISION]: the integer arithmetic precondition cannot be proved |
| bad_empty_main/v02 | 3 | identified-semantic | 0.001 | 16.9 | cases/bad_empty_main/v02.nl:6:18-6:19: error(semantic)[INTEGER-DIVISOR-ZERO]: the divisor must be nonzero |
| bad_empty_main/v03 | 3 | identified-semantic | 0.001 | 16.9 | cases/bad_empty_main/v03.nl:6:23-6:24: error(semantic)[INTEGER-ARITHMETIC-RANGE]: the mathematical result is outside the integer type's range |
| bad_empty_main/v04 | 3 | identified-precision | 0.002 | 16.9 | cases/bad_empty_main/v04.nl:6:26-6:27: error(precision)[INTEGER-ARITHMETIC-PRECISION]: the integer arithmetic precondition cannot be proved |
| bad_empty_main/v05 | 3 | identified-precision | 0.001 | 16.9 | cases/bad_empty_main/v05.nl:6:13-6:48: error(precision)[SPAN-SUBSPAN-BOUNDS]: subspan needs proved start and extent |
| bad_empty_main/v06 | 3 | identified-precision | 0.002 | 16.9 | cases/bad_empty_main/v06.nl:7:14-7:35: error(precision)[SPAN-ELEMENT-BOUNDS]: element needs an index below the span length |
| bad_empty_main/v07 | 3 | identified-precision | 0.002 | 16.9 | cases/bad_empty_main/v07.nl:5:14-5:33: error(precision)[SPAN-ELEMENT-BOUNDS]: element needs an index below the span length |
| bad_empty_main/w01 | 3 | identified-precision | 0.001 | 16.9 | cases/bad_empty_main/w01.nl:2:10-2:23: error(precision)[SPAN-ELEMENT-BOUNDS]: element needs an index below the span length |
| bad_empty_main/w02 | 3 | identified-precision | 0.001 | 16.9 | cases/bad_empty_main/w02.nl:2:11-2:12: error(precision)[INTEGER-ARITHMETIC-PRECISION]: the integer arithmetic precondition cannot be proved |
| bad_empty_main/w03 | 3 | identified-precision | 0.001 | 16.9 | cases/bad_empty_main/w03.nl:2:5-2:10: error(precision)[NUMERIC-CONVERSION-PRECISION]: evaluated integer is not proved to fit the destination type |
| bad_empty_main/w04 | 3 | identified-precision | 0.002 | 16.9 | cases/bad_empty_main/w04.nl:4:9-4:32: error(precision)[SPAN-SUBSPAN-BOUNDS]: subspan needs proved start and extent |
| bad_empty_main/w05 | 3 | identified-precision | 0.001 | 16.9 | cases/bad_empty_main/w05.nl:2:5-2:28: error(precision)[SPAN-COPY-LENGTH]: copy_elements needs proved equal lengths |
