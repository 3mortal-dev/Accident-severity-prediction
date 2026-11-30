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
| L-022 | vehicles | `vehicle_type` | Contains -1 and unknown code 99 | 294 (9 + 285) | 0.16% | `-1, 99` to `NaN` | Guide: -1 = data missing; 99 = unknown vehicle type | Jana | |
| L-023 | vehicles | `towing_and_articulation` | Contains -1 and unknown code 9 | 6,804 (1,865 + 4,939) | 3.70% | `-1, 9` to `NaN` | Guide: -1 = data missing; 9 = unknown (self reported) | Jana | |
| L-024 | vehicles | `vehicle_manoeuvre_historic` | Contains -1 and unknown code 99 | 163,279 (161,547 + 1,732) | 88.76% | `-1, 99` to `NaN` | Guide: -1 = data missing; 99 = unknown (self reported) | Jana | |
| L-025 | vehicles | `vehicle_manoeuvre` | Contains -1 and unknown code 99 | 18,281 (5,198 + 13,083) | 9.94% | `-1, 99` to `NaN` | Guide: -1 = data missing; 99 = unknown (self reported) | Jana | |
| L-026 | vehicles | `vehicle_direction_from` | Contains -1 and unknown code 9 | 20,696 (6,832 + 13,864) | 11.25% | `-1, 9` to `NaN` | Guide: -1 = data missing; 9 = unknown (self reported) | Jana | |
| L-027 | vehicles | `vehicle_direction_to` | Contains -1 and unknown code 9 | 20,729 (6,865 + 13,864) | 11.27% | `-1, 9` to `NaN` | Guide: -1 = data missing; 9 = unknown (self reported) | Jana | |
| L-028 | vehicles | `vehicle_location_restricted_lane_historic` | Contains -1 and unknown code 99 | 161,295 (159,544 + 1,751) | 87.69% | `-1, 99` to `NaN` | Guide: -1 = data missing; 99 = unknown (self reported) | Jana | |
| L-029 | vehicles | `vehicle_location_restricted_lane` | Contains -1 and unknown code 99 | 19,190 (5,368 + 13,822) | 10.43% | `-1, 99` to `NaN` | Guide: -1 = data missing; 99 = unknown (self reported) | Jana | |
| L-030 | vehicles | `junction_location` | Contains -1 and unknown code 9 | 10,906 (2,456 + 8,450) | 5.93% | `-1, 9` to `NaN` | Guide: -1 = data missing; 9 = unknown (self reported) | Jana | |
| L-031 | vehicles | `skidding_and_overturning` | Contains -1 and unknown code 9 | 19,570 (5,435 + 14,135) | 10.64% | `-1, 9` to `NaN` | Guide: -1 = data missing; 9 = unknown (self reported) | Jana | |
| L-032 | vehicles | `hit_object_in_carriageway` | Contains -1 and unknown code 99 | 17,252 (3,113 + 14,139) | 9.38% | `-1, 99` to `NaN` | Guide: -1 = data missing; 99 = unknown (self reported) | Jana | |
| L-033 | vehicles | `vehicle_leaving_carriageway` | Contains -1 and unknown code 9 | 18,924 (5,378 + 13,546) | 10.29% | `-1, 9` to `NaN` | Guide: -1 = data missing; 9 = unknown (self reported) | Jana | |
| L-034 | vehicles | `hit_object_off_carriageway` | Contains -1 and unknown code 99 | 16,537 (3,067 + 13,470) | 8.99% | `-1, 99` to `NaN` | Guide: -1 = data missing; 99 = unknown (self reported) | Jana | |
| L-035 | vehicles | `first_point_of_impact` | Contains -1 and unknown code 9 | 10,746 (3,764 + 6,982) | 5.84% | `-1, 9` to `NaN` | Guide: -1 = data missing; 9 = unknown (self reported) | Jana | |
| L-036 | vehicles | `vehicle_left_hand_drive` | Contains -1 and unknown code 9 | 18,337 (196 + 18,141) | 9.97% | `-1, 9` to `NaN` | Guide: -1 = data missing; 9 = Unknown | Jana | |
| L-037 | vehicles | `journey_purpose_of_driver_historic` | Contains -1 and unknown code 6 | 171,233 (161,056 + 10,177) | 93.09% | `-1, 6` to `NaN` | Guide: -1 = data missing; 6 = Not known | Jana | |
| L-038 | vehicles | `journey_purpose_of_driver` | Contains -1 and unknown code 6 | 97,013 (4,395 + 92,618) | 52.74% | `-1, 6` to `NaN` | Guide: -1 = data missing; 6 = Not known or not requested (confirm, Q1) | Jana | |
| L-039 | vehicles | `sex_of_driver` | Contains -1 and unknown code 3 | 24,490 (4,307 + 20,183) | 13.31% | `-1, 3` to `NaN` | Guide: -1 = data missing; 3 = Not known | Jana | |
| L-040 | vehicles | `age_of_driver` | Contains -1 | 28,262 | 15.36% | `-1` to `NaN` | Guide: -1 = data missing | Jana | |
| L-041 | vehicles | `age_band_of_driver` | Contains -1 | 28,262 | 15.36% | `-1` to `NaN` | Guide: -1 = data missing | Jana | |
| L-042 | vehicles | `engine_capacity_cc` | Contains -1 | 44,869 | 24.39% | `-1` to `NaN` | Guide: -1 = data missing | Jana | |
| L-043 | vehicles | `propulsion_code` | Contains -1 | 38,869 | 21.13% | `-1` to `NaN` | Guide: -1 = Undefined | Jana | |
| L-044 | vehicles | `age_of_vehicle` | Contains -1 | 183,948 | 100% | `-1` to `NaN` | Guide: -1 = data missing | Jana | |
| L-045 | vehicles | `generic_make_model` | Contains -1 | 37,531 | 20.40% | `-1` to `NaN` | Guide: -1 = data missing | Jana | |
| L-046 | vehicles | `driver_imd_decile` | Contains -1 | 41,539 | 22.58% | `-1` to `NaN` | Guide: -1 = data missing | Jana | |
| L-047 | vehicles | `lsoa_of_driver` | Contains -1 | 47,012 | 25.56% | `-1` to `NaN` | Guide: -1 = data missing | Jana | |
| L-048 | vehicles | `driver_distance_banding` | Contains -1 | 41,539 | 22.58% | `-1` to `NaN` | -1 label is blank; same rows as `driver_imd_decile` -1 | Jana | |
| L-049 | vehicles | `age_of_vehicle` | All null after L-044 | 0 | 100% | No action | Dropping needs team approval | Jana | |

**Decision** is one of: `to NaN`, `keep as category`, `drop duplicate`, `no action`.

## Row counts per step

| Table                 | Raw rows | After duplicates removed | Final rows | Dropped |
| --------------------- | -------- | ------------------------ | ---------- | ------- |
| collisions            | 101525   | same                     | same       | 0       |
| vehicles              | 183,948  | same                     | same       | 0       |
| casualties            |          |                          |            |         |
| merged modeling table |          |                          |            |         |

## Date, key, and orphan checks

| Check                                       | Table                 | Result        | Action    |
| ------------------------------------------- | --------------------- | ------------- | --------- |
| Unparseable dates                           | collisions            | All parseable | No action |
| Dates outside 2025                          | collisions            | All in 2025   | No action |
| Duplicate keys with different values        | vehicles              | 0 duplicated `(collision_index, vehicle_reference)` pairs, 0 null keys, 0 exact duplicate rows | No action |
| Duplicate keys with different values        | casualties            |               |           |
| Dates outside 2025 (`collision_year`; no date column) | vehicles | All 2025 | No action |
| Codes not in the guide (`-1` aside)         | vehicles              | None          | No action |
| Codes left without a label                  | vehicles              | None          | No action |
| Orphan rows                                 | vehicles              | Not checked yet | Run after `collisions_clean.parquet` exists |
| Orphan rows                                 | casualties            |               |           |
| Row count after merge equals unique crashes | merged                |               |           |
>[!note]
> An Orphan row is a (vehicle/casualty) row with no corresponding collision 
> 
> صف يتيم، ملهوش مقابل ف جدول الحوادث

## New or changed columns and codes

| Table | Column / code | What changed | Action |
| ----- | ------------- | ------------ | ------ |
| vehicles | 23 `<column>_label` columns | Added from the 2025 guide (sheet `2024_code_list`) | Table goes from 32 to 55 columns |
| vehicles | Code `0` in `skidding_and_overturning`, `hit_object_in_carriageway`, `hit_object_off_carriageway` | Guide label "None" was read as empty by `pandas.read_excel` | Load the guide with `keep_default_na=False, na_values=[""]` |
| vehicles | `driver_distance_banding` = -1 | Label is blank in the guide | Treated as missing (confirm, Q2) |
| vehicles | `vehicle_type` 97, 98; `journey_purpose_of_driver_historic` 15 | Unknown-sounding codes kept (15 has no rows) | Keep as category |
| vehicles | Replaced numeric columns | Stored as `Int64` | No values changed |

## Post-crash columns (feeds the leakage audit)

|Table|Column|Known at report time?|Note|
|---|---|---|---|
|casualties|all columns|No|Describe outcomes|
|vehicles|`skidding_and_overturning`|No (proposed)|Describes what happened in the crash|
|vehicles|`hit_object_in_carriageway`|No (proposed)|Describes what happened in the crash|
|vehicles|`vehicle_leaving_carriageway`|No (proposed)|Describes what happened in the crash|
|vehicles|`hit_object_off_carriageway`|No (proposed)|Describes what happened in the crash|
|vehicles|`first_point_of_impact`|No (proposed)|Describes what happened in the crash|
|vehicles|all other columns|To audit|Decide column by column before modeling|

## Open questions

| #   | Question | Raised by | Resolved? |
| --- | -------- | --------- | --------- |
