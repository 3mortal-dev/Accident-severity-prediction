# Cleaning Log

One row per change. Add rows as you work and never delete them. Print the counts from your script, not by hand.

## Replacements

| ID    | Table      | Column      | Problem     | Values changed | % of rows | Decision      | Reason                   | Who  | PR  |
| ----- | ---------- | ----------- | ----------- | -------------- | --------- | ------------- | ------------------------ | ---- | --- |
| L-002 | casualty |  casualty_imd_decile | Contains -1 | 14663 | 11.47% | `-1` to `NaN`| Guide: -1 = data missing                         | Abdelrahman Mars     | #10    |
| L-003 | casualty           | sex_of_casualty                       | Contains -1             | 1320               | 1.03%          | `-1` to `NaN                | Guide: -1 = data missing                                                   | Abdelrahman Mars     | #10    |
| L-004      | casualty                   | sex_of_casualty                                      | Contains 9                           | 52               | 0.04%          | No action                          | Guide: 9 = unknown (self reported)                          | Abdelrahman Mars     | #10    |
| L-005      | casualty                   | age_band_of_casualty                                      | Contains -1                           | 13397               | 10.48%          | `-1` to `NaN                          | Guide: -1 = data missing                          | Abdelrahman Mars     | #10    |
| L-006      | casualty                   | age_of_casualty                                      | Contains -1                           | 2741               | 2.14%          | `-1` to `NaN                           | Guide: -1 = data missing                          | Abdelrahman Mars     | #10    |
| L-007      | casualty                   | pedestrian_location                                      | Contains -1                           | 43               | 0.03%          | `-1` to `NaN                           | Guide: -1 = data missing                          | Abdelrahman Mars     | #10    |
| L-008           | casualty                           | pedestrian_road_maintenance_worker                                                         | Contains -1                                      | 17457                | 13.65%          | `-1` to `NaN                           | Guide: -1 = data missing                          | Abdelrahman Mars                     |     |
| L-009      | casualty                   | pedestrian_road_maintenance_worker                                      |                                                          Contains 2                           | 45               | 0.04%          | `2` to `NaN                           | Guide: 2 = Not Known                          | Abdelrahman Mars     |     |
| L-010      | casualty                   | pedestrian_location                                      |                                                          Contains -1                           | 43               | 0.03%          | `-1` to `NaN                           | Guide: -1 = data missing                          | Abdelrahman Mars     |     |
| L-011      | casualty                   | pedestrian_location                                      | Contains 10                           | 1858               | 1.45%          | `10` to `NaN                           | Guide: 10 = Unknown or other                          | Abdelrahman Mars     |     |
| L-012      | casualty                   | casualty_distance_banding                                      | Contains -1                           | 14663               | 11.47%          | `-1` to `NaN                           | Guide: -1 = data missing                          | Abdelrahman Mars     |     |
| L-004      |                    |                                       |                            |                |           |                            |                           |      |     |
| L-004      |                    |                                       |                            |                |           |                            |                           |      |     |
| L-004      |                    |                                       |                            |                |           |                            |                           |      |     |

_(L-001 is an example. Replace it with your first real entry.)_

**Decision** is one of: `to NaN`, `keep as category`, `drop duplicate`, `no action`.

## Row counts per step

|Table|Raw rows|After duplicates removed|Final rows|Dropped|
|---|---|---|---|---|
|collisions|||||
|vehicles|||||
|casualties|127883|127883|127883|0|
|merged modeling table|||||

## Date, key, and orphan checks

| Check                                       | Table                 | Result | Action |
| ------------------------------------------- | --------------------- | ------ | ------ |
| Unparseable dates                           | collisions            |        |        |
| Dates outside 2025                          | collisions            |        |        |
| Duplicate `collision_index`                 | collisions            |        |        |
| Duplicate keys with different values        | vehicles / casualties |        |        |
| Orphan rows                                 | vehicles / casualties | 0       |        |
| Row count after merge equals unique crashes | merged                |        |        |
>[!note]
> An Orphan row is a (vehicle/casualty) row with no corresponding collision 
> 
> صف يتيم، ملهوش مقابل ف جدول الحوادث

## New or changed columns and codes

| Table | Column / code | What changed | Action |
| ----- | ------------- | ------------ | ------ |
|       |               |              |        |
|       |               |              |        |

## Post-crash columns (feeds the leakage audit)

|Table|Column|Known at report time?|Note|
|---|---|---|---|
|casualties|all columns|No|Describe outcomes|
|||||

## Open questions

| #   | Question | Raised by | Resolved? |
| --- | -------- | --------- | --------- |
| 1   |          |           | [ ]       |
|     |          |           |           |
