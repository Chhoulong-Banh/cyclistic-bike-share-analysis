# Raw checks R1–R10 — results

Run: 2026-11-29 23:02 UTC (2026-11-30 10:02 Sydney) · script `scripts/01_raw_checks.py` · aggregates only.

## R1 Row count per file
| file month | rows |
|---|---|
| 202401 | 144,873 |
| 202402 | 223,164 |
| 202403 | 301,687 |
| 202404 | 415,025 |
| 202405 | 609,493 |
| 202406 | 710,721 |
| 202407 | 748,962 |
| 202408 | 755,639 |
| 202409 | 821,276 |
| 202410 | 616,281 |
| 202411 | 335,075 |
| 202412 | 178,372 |
| 202501 | 138,689 |
| 202502 | 151,880 |
| 202503 | 298,155 |
| 202504 | 371,341 |
| 202505 | 502,456 |
| 202506 | 678,904 |
| 202507 | 763,432 |
| 202508 | 790,177 |
| 202509 | 714,759 |
| 202510 | 646,039 |
| 202511 | 356,628 |
| 202512 | 140,534 |

Total: 11,413,562

## R2 Columns (names + order vs expected 13)
All files match.

## R3 `ride_id` nulls and duplicates
| check | rows |
|---|---|
| null/blank | 0 |
| extra copies within a file | 0 |
| extra copies across all files | 211 |

## R4 Timestamps
| check | rows |
|---|---|
| started_at not parseable | 0 |
| ended_at not parseable | 0 |
| ended_at < started_at | 256 |
| ended_at = started_at | 496 |

## R5 Category values
**rideable_type**
| value | rows |
|---|---|
| electric_bike | 6,585,548 |
| classic_bike | 4,683,677 |
| electric_scooter | 144,337 |

**member_casual**
| value | rows |
|---|---|
| member | 7,262,407 |
| casual | 4,151,155 |

## R6 Duration (minutes, raw)
| member_casual | rows | < 0 | 0–1 | > 24 h | median | max |
|---|---|---|---|---|---|---|
| casual | 4,151,155 | 104 | 143,918 | 10,830 | 11.7 | 1574.9 |
| member | 7,262,407 | 152 | 134,005 | 2,351 | 8.6 | 1559.8 |

## R7 Daylight saving
| check | rows |
|---|---|
| starts in non-existent 02:00 hour (spring) | 0 |
| negative duration on fall-back days | 72 |
| starts 01:00–02:59 on fall-back days (ambiguous hour, info) | 1,046 |

## R8 Station / coordinate blanks (by rideable_type)
| rideable_type | rows | start_station_name | start_station_id | end_station_name | end_station_id | start_lat | start_lng | end_lat | end_lng |
|---|---|---|---|---|---|---|---|---|---|
| classic_bike | 4,683,677 | 0 | 0 | 13,122 | 13,122 | 0 | 0 | 12,767 | 12,767 |
| electric_bike | 6,585,548 | 2,190,975 | 2,190,975 | 2,264,496 | 2,264,496 | 0 | 0 | 0 | 0 |
| electric_scooter | 144,337 | 67,649 | 67,649 | 70,340 | 70,340 | 0 | 0 | 0 | 0 |

## R9 Station name ↔ ID
| side | distinct IDs | IDs with >1 name | distinct names | names with >1 ID |
|---|---|---|---|---|
| start | 3,614 | 137 | 2,029 | 1,640 |
| end | 3,633 | 136 | 2,031 | 1,657 |

## R10 Month edges (trips whose start/end month ≠ file month)
| file month | start outside | end outside |
|---|---|---|
| 202401 | 0 | 44 |
| 202402 | 0 | 21 |
| 202403 | 0 | 7 |
| 202404 | 0 | 101 |
| 202405 | 0 | 211 |
| 202406 | 211 | 0 |
| 202407 | 237 | 0 |
| 202408 | 279 | 0 |
| 202409 | 444 | 0 |
| 202410 | 35 | 0 |
| 202411 | 46 | 0 |
| 202412 | 13 | 0 |
| 202501 | 53 | 0 |
| 202502 | 15 | 0 |
| 202503 | 36 | 0 |
| 202504 | 11 | 0 |
| 202505 | 46 | 0 |
| 202506 | 205 | 0 |
| 202507 | 102 | 0 |
| 202508 | 128 | 0 |
| 202509 | 268 | 0 |
| 202510 | 71 | 0 |
| 202511 | 128 | 0 |
| 202512 | 12 | 0 |

