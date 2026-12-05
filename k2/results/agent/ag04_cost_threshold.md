# AG04: a speak threshold from costs on a calibrated P(yes)

CaptainCook4D dev, 14 videos (3.84 h); p* = 2/3 (C_FA : C_miss = 2 : 1). Objective truth; every arm says each missing step once.

## Wording 1

| Arm | spoken / h | false / h | distinct true omissions | moments caught |
|---|---|---|---|---|
| S-B2 Fusion's held-out threshold, say once | 5.7 | 0.78 | 34 | 7 / 23 |
| H0 raw keep score ≥ 2/3, say once | 3.6 | 0.00 | 28 | 6 / 23 |
| H1 calibrated P(true) ≥ 2/3, say once | 4.7 | 0.26 | 32 | 7 / 23 |

Calibrated P(true) over the alerts: median 0.53, max 1.00. H1 rule (≤ 1 false / h and ≥ 90 % of S-B2's distinct omissions): met.

Operating curve (say once; keep-score threshold swept; reported, not tested): best distinct omissions at a false-per-hour budget:

| budget (false / h) | distinct true omissions | spoken / h |
|---|---|---|
| ≤ 0 | 28 | 3.6 |
| ≤ 1 | 36 | 6.0 |
| ≤ 3 | 38 | 7.6 |
| ≤ 6 | 39 | 9.9 |

## Wording 2

| Arm | spoken / h | false / h | distinct true omissions | moments caught |
|---|---|---|---|---|
| S-B2 Fusion's held-out threshold, say once | 5.5 | 1.30 | 29 | 9 / 23 |
| H0 raw keep score ≥ 2/3, say once | 2.6 | 0.00 | 22 | 3 / 23 |
| H1 calibrated P(true) ≥ 2/3, say once | 5.2 | 0.78 | 31 | 9 / 23 |

Calibrated P(true) over the alerts: median 0.44, max 1.00. H1 rule (≤ 1 false / h and ≥ 90 % of S-B2's distinct omissions): met.

Operating curve (say once; keep-score threshold swept; reported, not tested): best distinct omissions at a false-per-hour budget:

| budget (false / h) | distinct true omissions | spoken / h |
|---|---|---|
| ≤ 0 | 26 | 3.4 |
| ≤ 1 | 32 | 5.5 |
| ≤ 3 | 39 | 9.1 |
| ≤ 6 | 39 | 9.1 |

## Wording 3

| Arm | spoken / h | false / h | distinct true omissions | moments caught |
|---|---|---|---|---|
| S-B2 Fusion's held-out threshold, say once | 5.2 | 0.26 | 33 | 8 / 23 |
| H0 raw keep score ≥ 2/3, say once | 2.1 | 0.00 | 21 | 4 / 23 |
| H1 calibrated P(true) ≥ 2/3, say once | 4.4 | 0.26 | 30 | 7 / 23 |

Calibrated P(true) over the alerts: median 0.47, max 1.00. H1 rule (≤ 1 false / h and ≥ 90 % of S-B2's distinct omissions): met.

Operating curve (say once; keep-score threshold swept; reported, not tested): best distinct omissions at a false-per-hour budget:

| budget (false / h) | distinct true omissions | spoken / h |
|---|---|---|
| ≤ 0 | 29 | 3.9 |
| ≤ 1 | 33 | 5.2 |
| ≤ 3 | 39 | 8.3 |
| ≤ 6 | 39 | 8.3 |

## Verdict (Notes/26 AG04, fixed before running)

- H1 over S-B2: met under 3 of 3 wordings: adopted.
