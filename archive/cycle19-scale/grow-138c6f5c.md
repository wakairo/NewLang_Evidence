# prototype 138c6f5c (not adopted)
| axis | program | stage | 250 | 500 | 1,000 | 2,000 | growth of time, memory | line | 10 s, 1,024 MB |
|---|---|---|---|---|---|---|---|---|---|
| arms | ok | check | 0.00 s, 11 MB | 0.02 s, 11 MB | 0.08 s, 11 MB | 0.67 s, 14 MB | 109.7, small | NOT met | met |
| arms | ok | C | 0.00 s, 11 MB | 0.02 s, 11 MB | 0.11 s, 11 MB | 0.63 s, 16 MB | 69.3, small | NOT met | met |
| arms | bad | check | 0.01 s, 11 MB | 0.03 s, 11 MB | 0.13 s, 11 MB | 0.65 s, 13 MB | 35.7, small | NOT met | met |
| straight | ok | check | 5.79 s, 11 MB | 23.91 s, 16 MB | P3-RESOURCE-LIMIT 45.66 s, 14 MB | P3-RESOURCE-LIMIT 49.51 s, 17 MB | 2.1, small | stops | NOT met |
| straight | ok | C | 8.46 s, 11 MB | 52.37 s, 16 MB | P3-RESOURCE-LIMIT 54.07 s, 14 MB | P3-RESOURCE-LIMIT 48.41 s, 17 MB | 0.9, small | stops | NOT met |
| straight | bad | check | 9.21 s, 11 MB | 30.48 s, 13 MB | P3-RESOURCE-LIMIT 45.10 s, 14 MB | P3-RESOURCE-LIMIT 48.80 s, 17 MB | 1.6, small | stops | NOT met |
| apart | ok | check | 0.21 s, 11 MB | 0.82 s, 16 MB | P3-RESOURCE-LIMIT 1.54 s, 15 MB | P3-RESOURCE-LIMIT 1.56 s, 17 MB | 1.9, small | stops | NOT met |
| apart | ok | C | 0.40 s, 11 MB | 2.22 s, 16 MB | P3-RESOURCE-LIMIT 1.54 s, 15 MB | P3-RESOURCE-LIMIT 1.34 s, 17 MB | 0.6, small | stops | NOT met |
| apart | bad | check | 0.27 s, 11 MB | 1.29 s, 13 MB | P3-RESOURCE-LIMIT 1.75 s, 15 MB | P3-RESOURCE-LIMIT 1.60 s, 17 MB | 1.2, small | stops | NOT met |
| functions | ok | check | 0.03 s, 11 MB | 0.07 s, 11 MB | 0.14 s, 11 MB | 0.32 s, 14 MB | small, small | met | met |
| functions | ok | C | 0.03 s, 11 MB | 0.06 s, 11 MB | 0.14 s, 11 MB | 0.33 s, 14 MB | small, small | met | met |
| functions | bad | check | 0.04 s, 11 MB | 0.05 s, 11 MB | 0.14 s, 11 MB | 0.44 s, 14 MB | small, small | met | met |
| calls | ok | check | 0.01 s, 11 MB | 0.01 s, 11 MB | 0.01 s, 11 MB | 0.03 s, 11 MB | small, small | met | met |
| calls | ok | C | 0.01 s, 11 MB | 0.01 s, 11 MB | 0.03 s, 11 MB | 0.04 s, 11 MB | small, small | met | met |
| calls | bad | check | 0.01 s, 11 MB | 0.01 s, 11 MB | 0.02 s, 11 MB | 0.04 s, 11 MB | small, small | met | met |
| known | ok | check | 0.03 s, 11 MB | 0.09 s, 11 MB | 0.25 s, 13 MB | 0.65 s, 20 MB | 8.1, small | NOT met | met |
| known | ok | C | 0.04 s, 11 MB | 0.08 s, 11 MB | 0.22 s, 13 MB | 0.72 s, 20 MB | 10.3, small | NOT met | met |
| known | bad | check | 0.04 s, 11 MB | 0.10 s, 11 MB | 0.25 s, 13 MB | 0.70 s, 20 MB | 7.6, small | NOT met | met |
| depth | ok | check | 3.56 s, 1556 MB | 3.35 s, 1513 MB | 4.53 s, 1508 MB | P3-DEPTH-LIMIT 22.79 s, 1652 MB | 6.8, 1.1 | stops | NOT met |
| depth | ok | C | 3.19 s, 1576 MB | 3.49 s, 1503 MB | 7.03 s, 1509 MB | P3-DEPTH-LIMIT 23.83 s, 1653 MB | 6.8, 1.1 | stops | NOT met |
| depth | bad | check | 1.32 s, 730 MB | 1.97 s, 715 MB | 2.44 s, 724 MB | 29.00 s, 1667 MB | 14.8, 2.4 | NOT met | met |
| mutual | ok | check | 4.79 s, 2130 MB | 5.47 s, 2152 MB | P3-RESOURCE-LIMIT 5.71 s, 1855 MB | P3-RESOURCE-LIMIT 16.17 s, 1865 MB | 3.0, 0.9 | stops | NOT met |
| mutual | ok | C | 5.03 s, 2176 MB | 5.38 s, 2135 MB | P3-RESOURCE-LIMIT 5.52 s, 1855 MB | P3-RESOURCE-LIMIT 15.28 s, 1865 MB | 2.8, 0.9 | stops | NOT met |
| mutual | bad | check | 3.15 s, 1935 MB | 3.25 s, 1859 MB | 3.75 s, 1867 MB | P3-RESOURCE-LIMIT 15.06 s, 1882 MB | 4.6, 1.0 | stops | NOT met |
| rings | ok | check | 0.07 s, 11 MB | 0.14 s, 11 MB | 0.29 s, 11 MB | 0.76 s, 15 MB | 5.6, small | met | met |
| rings | ok | C | 0.08 s, 12 MB | 0.17 s, 13 MB | 0.34 s, 16 MB | 0.96 s, 23 MB | 6.2, small | NOT met | met |
| rings | bad | check | 0.04 s, 11 MB | 0.07 s, 11 MB | 0.16 s, 11 MB | 0.50 s, 14 MB | small, small | met | met |
| ring | ok | check | 0.07 s, 11 MB | 0.16 s, 11 MB | 0.31 s, 11 MB | 0.81 s, 15 MB | 5.3, small | met | met |
| ring | ok | C | 0.15 s, 37 MB | 0.35 s, 77 MB | 1.00 s, 141 MB | 2.69 s, 341 MB | 7.8, 5.1 | NOT met | met |
| ring | bad | check | 0.05 s, 11 MB | 0.09 s, 11 MB | 0.17 s, 11 MB | 0.64 s, 14 MB | 7.8, small | NOT met | met |
| others | ok | check | 0.07 s, 20 MB | 0.08 s, 25 MB | 0.12 s, 33 MB | 0.26 s, 52 MB | small, small | met | met |
| others | ok | C | 0.06 s, 20 MB | 0.08 s, 25 MB | 0.13 s, 32 MB | 0.26 s, 51 MB | small, small | met | met |
| others | bad | check | 0.04 s, 11 MB | 0.04 s, 11 MB | 0.07 s, 15 MB | 0.16 s, 21 MB | small, small | met | met |
