| axis | program | stage | 250 | 500 | 1,000 | 2,000 | growth of time, memory | line | 10 s, 1,024 MB |
|---|---|---|---|---|---|---|---|---|---|
| functions | ok | check | 0.03 s, 11 MB | 0.05 s, 11 MB | 0.12 s, 11 MB | 0.29 s, 14 MB | small, small | met | met |
| functions | ok | C | 0.03 s, 11 MB | 0.05 s, 11 MB | 0.12 s, 11 MB | 0.31 s, 14 MB | small, small | met | met |
| functions | bad | check | 0.03 s, 11 MB | 0.05 s, 11 MB | 0.12 s, 11 MB | 0.29 s, 13 MB | small, small | met | met |
| calls | ok | check | 0.01 s, 11 MB | 0.01 s, 11 MB | 0.02 s, 11 MB | 0.03 s, 11 MB | small, small | met | met |
| calls | ok | C | 0.01 s, 11 MB | 0.01 s, 11 MB | 0.02 s, 11 MB | 0.04 s, 11 MB | small, small | met | met |
| calls | bad | check | 0.01 s, 11 MB | 0.01 s, 11 MB | 0.01 s, 11 MB | 0.03 s, 11 MB | small, small | met | met |
| known | ok | check | 0.03 s, 11 MB | 0.07 s, 11 MB | 0.19 s, 12 MB | 0.63 s, 20 MB | 10.5, small | NOT met | met |
| known | ok | C | 0.03 s, 11 MB | 0.07 s, 11 MB | 0.19 s, 12 MB | 0.64 s, 20 MB | 10.2, small | NOT met | met |
| known | bad | check | 0.03 s, 11 MB | 0.07 s, 11 MB | 0.20 s, 12 MB | 0.64 s, 19 MB | 10.5, small | NOT met | met |
| depth | ok | check | 0.24 s, 120 MB | 0.41 s, 128 MB | 1.16 s, 404 MB | P3-DEPTH-LIMIT 1.63 s, 195 MB | 4.0, 1.6 | stops | NOT met |
| depth | ok | C | 0.27 s, 118 MB | 0.49 s, 129 MB | 1.51 s, 405 MB | P3-DEPTH-LIMIT 1.64 s, 194 MB | 3.4, 1.6 | stops | NOT met |
| depth | bad | check | 0.07 s, 11 MB | 0.14 s, 11 MB | 0.37 s, 12 MB | 1.44 s, 110 MB | 10.8, 98.0 | NOT met | met |
| mutual | ok | check | 0.34 s, 139 MB | 0.73 s, 143 MB | 1.80 s, 425 MB | P3-DEPTH-LIMIT 2.55 s, 195 MB | 3.5, 1.4 | stops | NOT met |
| mutual | ok | C | 0.36 s, 139 MB | 0.83 s, 143 MB | 2.19 s, 425 MB | P3-DEPTH-LIMIT 2.62 s, 195 MB | 3.2, 1.4 | stops | NOT met |
| mutual | bad | check | 0.09 s, 11 MB | 0.16 s, 11 MB | 0.38 s, 13 MB | 2.34 s, 110 MB | 15.2, 98.0 | NOT met | met |
| rings | ok | check | 0.06 s, 11 MB | 0.13 s, 11 MB | 0.29 s, 11 MB | 0.72 s, 14 MB | 6.0, small | met | met |
| rings | ok | C | 0.08 s, 11 MB | 0.14 s, 12 MB | 0.31 s, 15 MB | 0.77 s, 22 MB | 5.6, small | met | met |
| rings | bad | check | 0.03 s, 11 MB | 0.07 s, 11 MB | 0.14 s, 11 MB | 0.37 s, 13 MB | small, small | met | met |
| ring | ok | check | 0.06 s, 11 MB | 0.13 s, 11 MB | 0.29 s, 11 MB | 0.75 s, 14 MB | 6.2, small | NOT met | met |
| ring | ok | C | 0.14 s, 32 MB | 0.34 s, 65 MB | 0.93 s, 139 MB | 2.73 s, 332 MB | 8.1, 6.0 | NOT met | met |
| ring | bad | check | 0.03 s, 11 MB | 0.07 s, 11 MB | 0.15 s, 11 MB | 0.38 s, 13 MB | small, small | met | met |
| others | ok | check | 0.05 s, 19 MB | 0.07 s, 23 MB | 0.11 s, 32 MB | 0.22 s, 49 MB | small, small | met | met |
| others | ok | C | 0.06 s, 19 MB | 0.08 s, 23 MB | 0.14 s, 32 MB | 0.27 s, 50 MB | small, small | met | met |
| others | bad | check | 0.03 s, 11 MB | 0.04 s, 11 MB | 0.07 s, 11 MB | 0.15 s, 14 MB | small, small | met | met |
| arms | ok | check | 0.00 s, 11 MB | 0.01 s, 11 MB | 0.07 s, 11 MB | 0.43 s, 14 MB | 139.0, small | NOT met | met |
| arms | ok | C | 0.00 s, 11 MB | 0.02 s, 11 MB | 0.10 s, 11 MB | 0.57 s, 16 MB | 70.0, small | NOT met | met |
| arms | bad | check | 0.01 s, 11 MB | 0.02 s, 11 MB | 0.11 s, 11 MB | 0.60 s, 13 MB | 45.2, small | NOT met | met |
