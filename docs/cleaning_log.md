# Cleaning Log

One row per change. Add rows as you work and never delete them. Print the counts from your script, not by hand.

## Replacements

| ID    | Table      | Column      | Problem     | Values changed | % of rows | Decision      | Reason                   | Who  | PR  |
| ----- | ---------- | ----------- | ----------- | -------------- | --------- | ------------- | ------------------------ | ---- | --- |
| L-001 | collisions | speed_limit | Contains -1 | 123            | 0.1%      | `-1` to `NaN` | Guide: -1 = data missing | Name | #12 |
| L-002 |            |             |             |                |           |               |                          |      |     |
| L-003 |            |             |             |                |           |               |                          |      |     |

_(L-001 is an example. Replace it with your first real entry.)_

**Decision** is one of: `to NaN`, `keep as category`, `drop duplicate`, `no action`.

## Row counts per step

|Table|Raw rows|After duplicates removed|Final rows|Dropped|
|---|---|---|---|---|
|collisions|||||
|vehicles|||||
|casualties|||||
|merged modeling table|||||

## Date, key, and orphan checks

| Check                                       | Table                 | Result | Action |
| ------------------------------------------- | --------------------- | ------ | ------ |
| Unparseable dates                           | collisions            |        |        |
| Dates outside 2025                          | collisions            |        |        |
| Duplicate `collision_index`                 | collisions            |        |        |
| Duplicate keys with different values        | vehicles / casualties |        |        |
| Orphan rows                                 | vehicles / casualties |        |        |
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
