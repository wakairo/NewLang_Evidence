# main 64ecc574 (adopted; the binary is the one of 5250e275)
| axis | program | stage | 250 | 500 | 1,000 | 2,000 | growth of time, memory | line | 10 s, 1,024 MB |
|---|---|---|---|---|---|---|---|---|---|
| arms | ok | check | 0.00 s, 11 MB | 0.01 s, 11 MB | 0.09 s, 11 MB | 0.41 s, 14 MB | 79.4, small | NOT met | met |
| arms | ok | C | 0.00 s, 11 MB | 0.02 s, 11 MB | 0.09 s, 11 MB | 0.53 s, 16 MB | 58.0, small | NOT met | met |
| arms | bad | check | 0.01 s, 11 MB | 0.03 s, 11 MB | 0.10 s, 11 MB | 0.56 s, 13 MB | 28.8, small | NOT met | met |
| straight | ok | check | 6.59 s, 11 MB | 23.73 s, 16 MB | P3-RESOURCE-LIMIT 45.05 s, 14 MB | P3-RESOURCE-LIMIT 47.77 s, 17 MB | 2.0, small | stops | NOT met |
| straight | ok | C | 8.92 s, 11 MB | 54.78 s, 16 MB | P3-RESOURCE-LIMIT 48.90 s, 15 MB | P3-RESOURCE-LIMIT 49.72 s, 17 MB | 0.9, small | stops | NOT met |
| straight | bad | check | 7.23 s, 11 MB | 31.68 s, 12 MB | P3-RESOURCE-LIMIT 54.64 s, 14 MB | P3-RESOURCE-LIMIT 62.96 s, 17 MB | 2.0, small | stops | NOT met |
| apart | ok | check | 0.22 s, 11 MB | 0.81 s, 16 MB | P3-RESOURCE-LIMIT 1.58 s, 14 MB | P3-RESOURCE-LIMIT 1.56 s, 17 MB | 1.9, small | stops | NOT met |
| apart | ok | C | 0.40 s, 11 MB | 2.30 s, 16 MB | P3-RESOURCE-LIMIT 1.96 s, 14 MB | P3-RESOURCE-LIMIT 2.25 s, 17 MB | 1.0, small | stops | NOT met |
| apart | bad | check | 0.43 s, 11 MB | 1.10 s, 12 MB | P3-RESOURCE-LIMIT 1.71 s, 14 MB | P3-RESOURCE-LIMIT 1.82 s, 17 MB | 1.7, small | stops | NOT met |
| functions | ok | check | 0.03 s, 11 MB | 0.07 s, 11 MB | 0.11 s, 11 MB | 0.28 s, 13 MB | small, small | met | met |
| functions | ok | C | 0.03 s, 11 MB | 0.05 s, 11 MB | 0.12 s, 11 MB | 0.39 s, 13 MB | small, small | met | met |
| functions | bad | check | 0.03 s, 11 MB | 0.05 s, 11 MB | 0.18 s, 11 MB | 0.42 s, 13 MB | small, small | met | met |
| calls | ok | check | 0.01 s, 11 MB | 0.01 s, 11 MB | 0.02 s, 11 MB | 0.04 s, 11 MB | small, small | met | met |
| calls | ok | C | 0.01 s, 11 MB | 0.01 s, 11 MB | 0.02 s, 11 MB | 0.04 s, 11 MB | small, small | met | met |
| calls | bad | check | 0.01 s, 11 MB | 0.01 s, 11 MB | 0.01 s, 11 MB | 0.03 s, 11 MB | small, small | met | met |
| known | ok | check | 0.04 s, 11 MB | 0.06 s, 11 MB | 0.28 s, 13 MB | 0.67 s, 20 MB | 12.3, small | NOT met | met |
| known | ok | C | 0.04 s, 11 MB | 0.09 s, 11 MB | 0.21 s, 13 MB | 0.69 s, 20 MB | 8.7, small | NOT met | met |
| known | bad | check | 0.03 s, 11 MB | 0.08 s, 11 MB | 0.19 s, 13 MB | 0.94 s, 20 MB | 14.1, small | NOT met | met |
| depth | ok | check | 3.09 s, 1516 MB | 3.03 s, 1482 MB | 4.57 s, 1472 MB | P3-DEPTH-LIMIT 22.47 s, 1627 MB | 7.4, 1.1 | stops | NOT met |
| depth | ok | C | 3.21 s, 1506 MB | 3.42 s, 1471 MB | 5.04 s, 1477 MB | P3-DEPTH-LIMIT 21.55 s, 1615 MB | 6.3, 1.1 | stops | NOT met |
| depth | bad | check | 1.25 s, 705 MB | 1.33 s, 674 MB | 1.63 s, 679 MB | 20.85 s, 1597 MB | 15.8, 2.4 | NOT met | met |
| mutual | ok | check | 5.00 s, 2113 MB | 5.18 s, 2063 MB | P3-RESOURCE-LIMIT 5.62 s, 1815 MB | P3-RESOURCE-LIMIT 14.85 s, 1812 MB | 2.9, 0.9 | stops | NOT met |
| mutual | ok | C | 4.55 s, 2137 MB | 5.08 s, 2069 MB | P3-RESOURCE-LIMIT 5.30 s, 1827 MB | P3-RESOURCE-LIMIT 14.52 s, 1812 MB | 2.9, 0.9 | stops | NOT met |
| mutual | bad | check | 2.94 s, 1933 MB | 2.93 s, 1813 MB | 3.41 s, 1827 MB | P3-RESOURCE-LIMIT 14.33 s, 1813 MB | 4.9, 1.0 | stops | NOT met |
| rings | ok | check | 0.06 s, 11 MB | 0.12 s, 11 MB | 0.30 s, 11 MB | 0.70 s, 14 MB | 6.3, small | NOT met | met |
| rings | ok | C | 0.07 s, 11 MB | 0.13 s, 12 MB | 0.29 s, 15 MB | 0.90 s, 22 MB | 7.3, small | NOT met | met |
| rings | bad | check | 0.03 s, 11 MB | 0.08 s, 11 MB | 0.14 s, 11 MB | 0.35 s, 13 MB | small, small | met | met |
| ring | ok | check | 0.07 s, 11 MB | 0.13 s, 11 MB | 0.28 s, 11 MB | 0.71 s, 14 MB | 5.9, small | met | met |
| ring | ok | C | 0.17 s, 32 MB | 0.34 s, 65 MB | 0.93 s, 139 MB | 3.53 s, 332 MB | 10.6, 6.0 | NOT met | met |
| ring | bad | check | 0.04 s, 11 MB | 0.08 s, 11 MB | 0.14 s, 11 MB | 0.38 s, 13 MB | small, small | met | met |
| others | ok | check | 0.05 s, 19 MB | 0.06 s, 23 MB | 0.10 s, 31 MB | 0.23 s, 49 MB | small, small | met | met |
| others | ok | C | 0.06 s, 19 MB | 0.07 s, 23 MB | 0.14 s, 32 MB | 0.25 s, 50 MB | small, small | met | met |
| others | bad | check | 0.03 s, 11 MB | 0.04 s, 11 MB | 0.07 s, 13 MB | 0.14 s, 19 MB | small, small | met | met |
