| axis | program | stage | 250 | 500 | 1,000 | 2,000 | growth of time, memory | line | 10 s, 1,024 MB |
|---|---|---|---|---|---|---|---|---|---|
| functions | ok | check | 0.02 s, 11 MB | 0.05 s, 11 MB | 0.11 s, 11 MB | 0.29 s, 13 MB | small, small | met | met |
| functions | ok | C | 0.02 s, 11 MB | 0.05 s, 11 MB | 0.12 s, 11 MB | 0.28 s, 13 MB | small, small | met | met |
| functions | bad | check | 0.03 s, 11 MB | 0.05 s, 11 MB | 0.11 s, 11 MB | 0.29 s, 12 MB | small, small | met | met |
| calls | ok | check | 0.01 s, 11 MB | 0.01 s, 11 MB | 0.02 s, 11 MB | 0.03 s, 11 MB | small, small | met | met |
| calls | ok | C | 0.01 s, 11 MB | 0.01 s, 11 MB | 0.02 s, 11 MB | 0.03 s, 11 MB | small, small | met | met |
| calls | bad | check | 0.01 s, 11 MB | 0.01 s, 11 MB | 0.01 s, 11 MB | 0.03 s, 11 MB | small, small | met | met |
| known | ok | check | 0.01 s, 11 MB | 0.01 s, 11 MB | 0.01 s, 11 MB | 0.03 s, 11 MB | small, small | met | met |
| known | ok | C | 0.01 s, 11 MB | 0.01 s, 11 MB | 0.02 s, 11 MB | 0.03 s, 11 MB | small, small | met | met |
| known | bad | check | 0.01 s, 11 MB | 0.01 s, 11 MB | 0.01 s, 11 MB | 0.03 s, 11 MB | small, small | met | met |
| depth | ok | check | 0.03 s, 11 MB | 0.05 s, 11 MB | 0.12 s, 11 MB | 0.31 s, 33 MB | small, small | met | met |
| depth | ok | C | 0.03 s, 11 MB | 0.05 s, 11 MB | 0.14 s, 11 MB | 0.45 s, 33 MB | small, small | met | met |
| depth | bad | check | 0.03 s, 11 MB | 0.05 s, 11 MB | 0.12 s, 11 MB | 0.30 s, 34 MB | small, small | met | met |
| mutual | ok | check | 0.03 s, 11 MB | 0.06 s, 11 MB | 0.13 s, 11 MB | 0.32 s, 33 MB | small, small | met | met |
| mutual | ok | C | 0.03 s, 11 MB | 0.06 s, 11 MB | 0.13 s, 11 MB | 0.38 s, 33 MB | small, small | met | met |
| mutual | bad | check | 0.03 s, 11 MB | 0.06 s, 11 MB | 0.13 s, 11 MB | 0.32 s, 33 MB | small, small | met | met |
| rings | ok | check | P11-RECURSIVE-ANALYSIS-PRECISION 9.37 s, 39 MB | P11-RECURSIVE-ANALYSIS-PRECISION 22.43 s, 66 MB | P11-RECURSIVE-ANALYSIS-PRECISION 64.12 s, 121 MB | stopped -9 119.98 s, 136 MB | 5.4, 2.3 | stops | NOT met |
| rings | ok | C | P11-RECURSIVE-ANALYSIS-PRECISION 9.20 s, 38 MB | P11-RECURSIVE-ANALYSIS-PRECISION 21.72 s, 66 MB | P11-RECURSIVE-ANALYSIS-PRECISION 62.27 s, 121 MB | stopped -9 120.00 s, 135 MB | 5.5, 2.3 | stops | NOT met |
