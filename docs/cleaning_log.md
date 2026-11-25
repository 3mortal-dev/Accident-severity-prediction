# Cleaning Log

One row per change. Add rows as you work and never delete them. Print the counts from your script, not by hand.

## Replacements

| ID    | Table      | Column                                             | Problem                         | Values changed | % of rows   | Decision         | Reason                                  | Who     | PR  |
| ----- | ---------- | -------------------------------------------------- | ------------------------------- | -------------- | ----------- | ---------------- | --------------------------------------- | ------- | --- |
| L-001 | collisions | `enhanced_severity_collision`                      | Contains -1                     | 13,677         | 13677/total | `-1` to `NaN`    | Guide: -1 = data missing                | 3mortal |     |
| L-002 | collisions | `local_authority_district`                         | Contains -1                     | --             | 100%        | `-1` to `NaN`    | Guide: -1 = data missing                | 3mortal |     |
| L-003 | collisions | `local_authority_district`                         | All null                        | --             | 100%        | No action        | Needs team approval                     | 3mortal |     |
| L-004 | collisions | `first_road_class`                                 | Contains -1                     | 6              | tiny        | `-1` to `NaN`    | Guide: -1 = data missing                | 3mortal |     |
| L-005 | collisions | `junction_detail_historic`                         | Contains -1                     | --             | >86%        | `-1` to `NaN`    | Guide: -1 = data missing                | 3mortal |     |
| L-006 | collisions | `junction_detail_historic`                         | 8,7871 null values              | --             | >86%        | No action        | Needs team approval                     | 3mortal |     |
| L-007 | collisions | `junction_control`                                 | Contains -1                     | 44,487         | 43.8%       | `-1` to `NaN`    | Guide: -1 = data missing                | 3mortal |     |
| L-008 | collisions | `junction_control`                                 | 44,487 null values              | --             | 43.8%       | No action        | Needs team approval                     | 3mortal |     |
| L-009 | collisions | `second_road_class`                                | Contains -1                     | 171            | 0.16%       | `-1` to `NaN`    | Guide: -1 = data missing                | 3mortal |     |
| L-010 | collisions | `pedestrian_crossing_physical_facilities_historic` | Contains -1                     | 87851 + 367    | 86.89%      | `-1, 9` to `NaN` | Guide: -1 = data missing                | 3mortal |     |
| L-011 | collisions | `pedestrian_crossing_physical_facilities_historic` | 87851 + 367 null values         | --             | 86.89%      | No action        | Needs team approval                     | 3mortal |     |
| L-012 | collisions | `pedestrian_crossing`                              | Contains -1                     | 6527 +301      | 6.7%        | `-1,99` to `NaN` | Guide: -1 = data missing                | 3mortal |     |
| L-013 | collisions | `light_conditions`                                 | Contains -1                     | 16             | 0.01%       | `-1` to `NaN`    | Guide: -1 = data missing                | 3mortal |     |
| L-014 | collisions | `road_surface_conditions`                          | Contains -1                     | 634            | 0.6%        | `-1` to `NaN`    | Guide: -1 = data missing                | 3mortal |     |
| L-015 | collisions | `special_conditions_at_site`                       | Contains -1                     | 87858+ 226     | 86.5%       | `-1, 9` to `NaN` | Guide: -1 = data missing                | 3mortal |     |
| L-016 | collisions | `special_conditions_at_site`                       | 87858 + 226 nulls               | --             | >86.5%      | No action        | Needs team approval                     | 3mortal |     |
| L-017 | collisions | `carriageway_hazards_historic`                     | Contains -1                     | 87858+ 186     | 86.5%       | `-1, 9` to `NaN` | Guide: -1 = data missing                | 3mortal |     |
| L-018 | collisions | `carriageway_hazards_historic`                     | 87858+ 186 nulls                | --             | >86.5%      | No action        | Needs team approval                     | 3mortal |     |
| L-019 | collisions | `urban_or_rural_area`                              | Contains -1                     | 4              | tiny        | `3` to `NaN`     | Guide: -1 = data missing                | 3mortal |     |
| L-020 | collisions | `did_police_officer_attend_scene_of_accident`      | 2, 3 gives same meaning as "No" | 0              | --          | No action        | Guide: 2 is No, 3 is No - self reported | 3mortal |     |
| L-021 | collisions | `trunk_road_flag`                                  | Contains -1                     | 7108           | 7%          | `-1` to `NaN`    | Guide: -1 = data missing                | 3mortal |     |

_(L-001 is an example. Replace it with your first real entry.)_

**Decision** is one of: `to NaN`, `keep as category`, `drop duplicate`, `no action`.

## Row counts per step

| Table                 | Raw rows | After duplicates removed | Final rows | Dropped |
| --------------------- | -------- | ------------------------ | ---------- | ------- |
| collisions            | 101525   | same                     | same       | 0       |
| vehicles              |          |                          |            |         |
| casualties            |          |                          |            |         |
| merged modeling table |          |                          |            |         |

## Date, key, and orphan checks

| Check                                       | Table                 | Result        | Action    |
| ------------------------------------------- | --------------------- | ------------- | --------- |
| Unparseable dates                           | collisions            | All parseable | No action |
| Dates outside 2025                          | collisions            | All in 2025   | No action |
| Duplicate keys with different values        | vehicles / casualties |               |           |
| Orphan rows                                 | vehicles / casualties |               |           |
| Row count after merge equals unique crashes | merged                |               |           |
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
