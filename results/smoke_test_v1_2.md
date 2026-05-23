# v1.2 Smoke Test — Region Expansion Feasibility

Timestamp (UTC): 2026-05-20T11:11:17.653351+00:00

## Inclusion rule (pre-committed)
Region included in v1.2 if AND only if:
  - GSAF n(unprovoked 2010-2024) ≥ 3
  - Trends 2023 single-year probe returns weekly resolution (45-55 rows)
  - Trends 2023 has ≥26 non-zero weeks (search-volume sufficiency)

## Decisions

| Region | Geo | Group | GSAF n | Trends | n_wk | nonzero | max | mean | INCLUDE | Drop reason |
|---|---|---|---:|---|---:|---:|---:|---:|---|---|
| new_york | US-NY | us_atlantic | 15 | ok | 53 | 53 | 100 | 58.6 | ✓ |  |
| new_jersey | US-NJ | us_atlantic | 5 | ok | 53 | 53 | 100 | 55.3 | ✓ |  |
| massachusetts | US-MA | us_atlantic | 4 | ok | 53 | 53 | 100 | 50.2 | ✓ |  |
| alabama | US-AL | us_gulf | 6 | ok | 53 | 53 | 100 | 51.3 | ✓ |  |
| louisiana | US-LA | us_gulf | 4 | ok | 53 | 53 | 100 | 63.5 | ✓ |  |
| oregon | US-OR | us_pacific | 10 | ok | 53 | 53 | 100 | 55.5 | ✓ |  |
| au_new_south_wales | AU-NSW | au | 102 | ok | 53 | 53 | 100 | 75.5 | ✓ |  |
| au_western_australia | AU-WA | au | 97 | ok | 53 | 53 | 100 | 50.2 | ✓ |  |
| au_queensland | AU-QLD | au | 50 | ok | 53 | 53 | 100 | 78.8 | ✓ |  |
| au_south_australia | AU-SA | au | 20 | ok | 53 | 53 | 100 | 47.5 | ✓ |  |
| au_victoria | AU-VIC | au | 17 | ok | 53 | 53 | 100 | 55.6 | ✓ |  |
| au_tasmania | AU-TAS | au | 5 | ok | 53 | 53 | 100 | 60.2 | ✓ |  |
| au_northern_territory | AU-NT | au | 3 | ok | 53 | 43 | 100 | 57.3 | ✓ |  |
| za_western_cape | ZA-WC | za | 24 | ok | 53 | 53 | 100 | 51.5 | ✓ |  |
| za_eastern_cape | ZA-EC | za | 25 | ok | 53 | 53 | 100 | 51.6 | ✓ |  |
| za_kwazulu_natal | ZA-KZN | za | 8 | error | 0 | 0 | 0 | 0.0 | ✗ | trends=error |
| nz | NZ | nz | 23 | ok | 53 | 53 | 100 | 64.0 | ✓ |  |

## NOAA new US states

| State | FIPS | Status | Records 2023 | Est pages/yr | Est total pages 15y |
|---|---|---|---:|---:|---:|
| new_york | 36 | ok | 1593 | 2 | 30 |
| new_jersey | 34 | ok | 364 | 1 | 15 |
| massachusetts | 25 | ok | 364 | 1 | 15 |
| alabama | 01 | ok | 2548 | 3 | 45 |
| louisiana | 22 | ok | 2912 | 3 | 45 |
| oregon | 41 | ok | 71570 | 72 | 1080 |

## Group summary

| Group | Candidates | Included | Dropped |
|---|---:|---:|---:|
| au | 7 | 7 | 0 |
| nz | 1 | 1 | 0 |
| us_atlantic | 3 | 3 | 0 |
| us_gulf | 2 | 2 | 0 |
| us_pacific | 1 | 1 | 0 |
| za | 3 | 2 | 1 |

**Total candidate regions: 17**
**Total included for v1.2: 16**
**Total dropped: 1**
