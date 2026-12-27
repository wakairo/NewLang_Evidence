| axis | program | stage | 250 | 500 | 1,000 | 2,000 | growth of time, memory | line | 10 s, 1,024 MB |
|---|---|---|---|---|---|---|---|---|---|
| functions | ok | check | 0.03 s, 11 MB | 0.05 s, 11 MB | 0.12 s, 11 MB | 0.29 s, 13 MB | small, small | met | met |
| functions | ok | C | 0.03 s, 11 MB | 0.05 s, 11 MB | 0.13 s, 11 MB | 0.30 s, 13 MB | small, small | met | met |
| functions | bad | check | 0.03 s, 11 MB | 0.05 s, 11 MB | 0.12 s, 11 MB | 0.29 s, 13 MB | small, small | met | met |
| calls | ok | check | 0.01 s, 11 MB | 0.01 s, 11 MB | 0.02 s, 11 MB | 0.03 s, 11 MB | small, small | met | met |
| calls | ok | C | 0.01 s, 11 MB | 0.01 s, 11 MB | 0.02 s, 11 MB | 0.04 s, 11 MB | small, small | met | met |
| calls | bad | check | 0.01 s, 11 MB | 0.01 s, 11 MB | 0.01 s, 11 MB | 0.03 s, 11 MB | small, small | met | met |
| known | ok | check | 0.03 s, 11 MB | 0.07 s, 11 MB | 0.19 s, 13 MB | 0.62 s, 20 MB | 9.5, small | NOT met | met |
| known | ok | C | 0.03 s, 11 MB | 0.08 s, 11 MB | 0.20 s, 13 MB | 0.64 s, 20 MB | 9.4, small | NOT met | met |
| known | bad | check | 0.03 s, 11 MB | 0.07 s, 11 MB | 0.20 s, 13 MB | 0.63 s, 20 MB | 9.5, small | NOT met | met |
| depth | ok | check | 2.74 s, 1516 MB | 3.04 s, 1482 MB | 4.30 s, 1472 MB | P3-DEPTH-LIMIT 20.61 s, 1627 MB | 6.8, 1.1 | stops | NOT met |
| depth | ok | C | 2.91 s, 1506 MB | 3.22 s, 1471 MB | 4.76 s, 1476 MB | P3-DEPTH-LIMIT 19.68 s, 1615 MB | 6.1, 1.1 | stops | NOT met |
| depth | bad | check | 1.20 s, 705 MB | 1.30 s, 675 MB | 1.52 s, 679 MB | 19.52 s, 1597 MB | 15.1, 2.4 | NOT met | met |
| mutual | ok | check | 4.37 s, 2113 MB | 4.61 s, 2063 MB | P3-RESOURCE-LIMIT 5.03 s, 1815 MB | P3-RESOURCE-LIMIT 13.28 s, 1812 MB | 2.9, 0.9 | stops | NOT met |
| mutual | ok | C | 4.31 s, 2137 MB | 4.77 s, 2069 MB | P3-RESOURCE-LIMIT 5.06 s, 1827 MB | P3-RESOURCE-LIMIT 13.44 s, 1812 MB | 2.8, 0.9 | stops | NOT met |
| mutual | bad | check | 2.80 s, 1933 MB | 2.91 s, 1813 MB | 3.32 s, 1827 MB | P3-RESOURCE-LIMIT 13.41 s, 1814 MB | 4.6, 1.0 | stops | NOT met |
| rings | ok | check | 0.06 s, 11 MB | 0.13 s, 11 MB | 0.28 s, 11 MB | 0.72 s, 14 MB | 6.0, small | NOT met | met |
| rings | ok | C | 0.07 s, 11 MB | 0.14 s, 12 MB | 0.31 s, 15 MB | 0.77 s, 21 MB | 5.6, small | met | met |
| rings | bad | check | 0.03 s, 11 MB | 0.07 s, 11 MB | 0.15 s, 11 MB | 0.37 s, 13 MB | small, small | met | met |
| ring | ok | check | 0.06 s, 11 MB | 0.13 s, 11 MB | 0.30 s, 11 MB | 0.75 s, 14 MB | 6.2, small | NOT met | met |
| ring | ok | C | 0.14 s, 32 MB | 0.34 s, 64 MB | 0.92 s, 139 MB | 2.79 s, 332 MB | 8.3, 6.2 | NOT met | met |
| ring | bad | check | 0.03 s, 11 MB | 0.07 s, 11 MB | 0.15 s, 11 MB | 0.38 s, 13 MB | small, small | met | met |
| others | ok | check | 0.05 s, 19 MB | 0.06 s, 23 MB | 0.10 s, 31 MB | 0.21 s, 49 MB | small, small | met | met |
| others | ok | C | 0.06 s, 19 MB | 0.08 s, 23 MB | 0.13 s, 32 MB | 0.26 s, 49 MB | small, small | met | met |
| others | bad | check | 0.03 s, 11 MB | 0.04 s, 11 MB | 0.07 s, 13 MB | 0.15 s, 19 MB | small, small | met | met |
| arms | ok | check | 0.00 s, 11 MB | 0.01 s, 11 MB | 0.07 s, 11 MB | 0.42 s, 14 MB | 137.7, small | NOT met | met |
| arms | ok | C | 0.00 s, 11 MB | 0.02 s, 11 MB | 0.10 s, 11 MB | 0.57 s, 15 MB | 70.4, small | NOT met | met |
| arms | bad | check | 0.01 s, 11 MB | 0.02 s, 11 MB | 0.11 s, 11 MB | 0.59 s, 13 MB | 44.9, small | NOT met | met |
