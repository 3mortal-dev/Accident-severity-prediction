# Cleaning Log

One row per change. Add rows as you work and never delete them. Print the counts from your script, not by hand.

## Replacements

| ID    | Table      | Column                                             | Problem                         | Values changed | % of rows   | Decision         | Reason                                  | Who     | PR  |
| ----- | ---------- | -------------------------------------------------- | ------------------------------- | -------------- | ----------- | ---------------- | --------------------------------------- | ------- | --- |
| CO-L-001 | collisions | `enhanced_severity_collision`                      | Contains -1                     | 13,677         | 13677/total | `-1` to `NaN`    | Guide: -1 = data missing                | 3mortal |     |
| CO-L-002 | collisions | `local_authority_district`                         | Contains -1                     | --             | 100%        | `-1` to `NaN`    | Guide: -1 = data missing                | 3mortal |     |
| CO-L-003 | collisions | `local_authority_district`                         | All null                        | --             | 100%        | No action        | Needs team approval                     | 3mortal |     |
| CO-L-004 | collisions | `first_road_class`                                 | Contains -1                     | 6              | tiny        | `-1` to `NaN`    | Guide: -1 = data missing                | 3mortal |     |
| CO-L-004-1 | collisions | `first_road_class`                                 | Contains 6                     | 6              | 36.35%        | `-1` to `NaN`    | Guide: 6 = Unclassified                            | 3mortal |     |
| CO-L-005-1 | collisions | `junction_detail`                         | Contains 99                     | --             | 1.41%        | `99` to `NaN`    | Guide: 99 = unknown                 | Abdelrahman Elmarsafawy |     |
| CO-L-005 | collisions | `junction_detail_historic`                         | Contains -1                     | --             | >86%        | `-1` to `NaN`    | Guide: -1 = data missing                | 3mortal |     |
| CO-L-006 | collisions | `junction_detail_historic`                         | 8,7871 null values              | --             | >86%        | No action        | Needs team approval                     | 3mortal |     |
| CO-L-007 | collisions | `junction_control`                                 | Contains -1                     | 44,487         | 43.8%       | `-1` to `NaN`    | Guide: -1 = data missing                | 3mortal |     |
| CO-L-008 | collisions | `junction_control`                                 | 44,487 null values              | --             | 43.8%       | `-1` to `NaN`        | Needs team approval                     | 3mortal |     |
| CO-L-022-2 | collisions | `junction_control`                                 | Contains 9              | --             | 3.47%       | `9` to `NaN`        | Guide: 9 | Abdelrahman Mars |     |
| CO-L-009 | collisions | `second_road_class`                                | Contains -1                     | 171            | 0.16%       | `-1` to `NaN`    | Guide: -1 = data missing                | 3mortal |     |
| CO-L-010 | collisions | `pedestrian_crossing_physical_facilities_historic` | Contains -1                     | 87851 + 367    | 86.89%      | `-1, 9` to `NaN` | Guide: -1 = data missing                | 3mortal |     |
| CO-L-011 | collisions | `pedestrian_crossing_physical_facilities_historic` | 87851 + 367 null values         | --             | 86.89%      | No action        | Needs team approval                     | 3mortal |     |
| CO-L-012 | collisions | `pedestrian_crossing`                              | Contains -1                     | 6527 +301      | 6.7%        | `-1,99` to `NaN` | Guide: -1 = data missing                | 3mortal |     |
| CO-L-013 | collisions | `light_conditions`                                 | Contains -1                     | 16             | 0.01%       | `-1` to `NaN`    | Guide: -1 = data missing                | 3mortal |     |
| CO-L-014 | collisions | `road_surface_conditions`                          | Contains -1                     | 634            | 0.6%        | `-1` to `NaN`    | Guide: -1 = data missing                | 3mortal |     |
| CO-L-014-1 | collisions | `road_surface_conditions`                          | Contains -1                     | --            | 1.32%        | `9` to `NaN`    | Guide: 9 = unknown                | Abdelrahman Elmarsafawy |     |
| CO-L-015 | collisions | `special_conditions_at_site`                       | Contains -1                     | 87858+ 226     | 86.5%       | `-1, 9` to `NaN` | Guide: -1 = data missing                | 3mortal |     |
| CO-L-016 | collisions | `special_conditions_at_site`                       | 87858 + 226 nulls               | --             | >86.5%      | No action        | Needs team approval                     | 3mortal |     |
| CO-L-017 | collisions | `carriageway_hazards_historic`                     | Contains -1                     | 87858+ 186     | 86.5%       | `-1, 9` to `NaN` | Guide: -1 = data missing                | 3mortal |     |
| CO-L-018 | collisions | `carriageway_hazards_historic`                     | 87858+ 186 nulls                | --             | >86.5%      | No action        | Needs team approval                     | 3mortal |     |
| CO-L-019 | collisions | `urban_or_rural_area`                              | Contains -1                     | 4              | tiny        | `3` to `NaN`     | Guide: -1 = data missing                | 3mortal |     |
| CO-L-020 | collisions | `did_police_officer_attend_scene_of_accident`      | 2, 3 gives same meaning as "No" | 0              | --          | No action        | Guide: 2 is No, 3 is No - self reported | 3mortal |     |
| CO-L-021 | collisions | `trunk_road_flag`                                  | Contains -1                     | 7108           | 7%          | `-1` to `NaN`    | Guide: -1 = data missing                | 3mortal |     |
| CO-L-022 | collisions | `pedestrian_crossing_human_control_historic`                                  | Contains -1                     | 87852           | 86.53%          | `-1` to `NaN`    | Guide: -1 = data missing                | Abdelrahman Elmarsafawy |     |
| CO-L-022-1 | collisions | `pedestrian_crossing_human_control_historic`                                  | Contains 9                     | 478           | 0.47%          | `9` to `NaN`    | Guide: 9 = unknown                 | Abdelrahman Elmarsafawy |     |
| CO-L-023 | collisions | `weather_conditions` | Contains 9  | -           | 2.35%          | `9` to `NaN`    | Guide: 9 = unknown                 | Abdelrahman Elmarsafawy |     |
| CO-L-024 | collisions | `road_type` | Contains 9                     | -           | 1.92%          | `9` to `NaN`    | Guide: 9 = unknown                 | Abdelrahman Elmarsafawy |     |
| CA-L-001 | casualty |  casualty_imd_decile | Contains -1 | 14663 | 11.47% | `-1` to `NaN`| Guide: -1 = data missing                         | Abdelrahman Mars     | #10    |
| CA-L-002 | casualty           | sex_of_casualty                       | Contains -1             | 1320               | 1.03%          | `-1` to `NaN                | Guide: -1 = data missing                                                   | Abdelrahman Mars     | #10    |
| CA-L-003      | casualty                   | sex_of_casualty                                      | Contains 9                           | 52               | 0.04%          | `9` to `NaN                          | Guide: 9 = unknown (self reported)                          | Abdelrahman Mars     | #10    |
| CA-L-004      | casualty                   | age_band_of_casualty                                      | Contains -1                           | 13397               | 10.48%          | `-1` to `NaN                          | Guide: -1 = data missing                          | Abdelrahman Mars     | #10    |
| CA-L-005      | casualty                   | age_of_casualty                                      | Contains -1                           | 2741               | 2.14%          | `-1` to `NaN                           | Guide: -1 = data missing                          | Abdelrahman Mars     | #10    |
| CA-L-006           | casualty                           | pedestrian_road_maintenance_worker                                                         | Contains -1                                      | 17457                | 13.65%          | `-1` to `NaN                           | Guide: -1 = data missing                          | Abdelrahman Mars                     | #10    |
| CA-L-007      | casualty                   | pedestrian_road_maintenance_worker                                      |                                                          Contains 2                           | 45               | 0.04%          | `2` to `NaN                           | Guide: 2 = Not Known                          | Abdelrahman Mars     | #10    |
| CA-L-008      | casualty                   | pedestrian_location                                      |                                                          Contains -1                           | 43               | 0.03%          | `-1` to `NaN                           | Guide: -1 = data missing                          | Abdelrahman Mars     | #10    |
| CA-L-09      | casualty                   | pedestrian_location                                      | Contains 10                           | 1858               | 1.45%          | `10` to `NaN                           | Guide: 10 = Unknown or other                          | Abdelrahman Mars     | #10    |
| CA-L-010      | casualty                   | casualty_distance_banding                                      | Contains -1                           | 14663               | 11.47%          | `-1` to `NaN                           | Guide: -1 = data missing                          | Abdelrahman Mars     | #10    |
| CA-L-011 | casualty | enhanced_casualty_severity                            | Contains -1            | 17394                        | 13.60%      | `-1` to `NaN| Guide: -1 = data missing                                           | Abdelrhman7807 | #24    |
| CA-L-012 | casualty | car_passenger                            | Contains -1            | 500                        | 0.39%      | `-1` to `NaN| Guide: -1 = data missing                                           | Abdelrhman7807 | #24    |
| CA-L-013 | casualty | car_passenger                            | Contains 9            | 121                        | 0.09%      | `9` to `NaN| Guide: unknown (self reported)                                           | Abdelrhman7807 | #24    |
| CA-L-014 | casualty | bus_or_coach_passenger                                       | Contains -1            | 282                        | 0.22%      | `-1` to `NaN| Guide: -1 = data missing                                           | Abdelrhman7807 | #24    |
| CA-L-015 | casualty | bus_or_coach_passenger                                       | Contains 9            | 32                        | 0.03%      | `9` to `NaN| Guide: -1 = unknown (self reported)                                           | Abdelrhman7807 | #24    |
| CA-L-016 | casualty | casualty_type                            | Contains -1            | 2                        | 0.00%      | `-1` to `NaN|  Guide: -1 = unknown (self reported)                                           | Abdelrhman7807 | #24    |
| CA-L-017 | casualty | casualty_type                            | Contains 99            | 15                        | 0.01%      | `99` to `NaN| Guide: 99 = Unknown vehicle type (self rep only)                                           | Abdelrhman7807 | #24    |
| CA-L-018 | casualty | pedestrian_movement                            | Contains 9            | -                        | 4.35%      | `9` to `NaN| Guide: 99 = Unknown                                          | Abdelrhman Elmarsafawy |    |
| CA-L-019 | casualty | pedestrian_movement                            | Contains -1            | 41                        | 0.03%      | `-1` to `NaN| Guide: 99 = Unknown                                          | Abdelrhman Elmarsafawy |    |
| CA-L-020 | casualty | lsoa_of_casualty                            | Contains "-1"            | 18939                        | 14.81%      | `"-1"` to `NaN| -1  not found in the guide table                                          | Abdelrhman Elmarsafawy |    |
| V-L-001 | vehicles | `vehicle_type`                              | Contains -1 and unknown code 99 | 294 (9 + 285)              | 0.16%     | `-1, 99` to `NaN` | Guide: -1 = data missing; 99 = unknown vehicle type                    | Jana |     |
| V-L-002 | vehicles | `towing_and_articulation`                   | Contains -1 and unknown code 9  | 6,804 (1,865 + 4,939)      | 3.70%     | `-1, 9` to `NaN`  | Guide: -1 = data missing; 9 = unknown (self reported)                  | Jana |     |
| V-L-003 | vehicles | `vehicle_manoeuvre_historic`                | Contains -1 and unknown code 99 | 163,279 (161,547 + 1,732)  | 88.76%    | `-1, 99` to `NaN` | Guide: -1 = data missing; 99 = unknown (self reported)                 | Jana |     |
| V-L-004 | vehicles | `vehicle_manoeuvre`                         | Contains -1 and unknown code 99 | 18,281 (5,198 + 13,083)    | 9.94%     | `-1, 99` to `NaN` | Guide: -1 = data missing; 99 = unknown (self reported)                 | Jana |     |
| V-L-005 | vehicles | `vehicle_direction_from`                    | Contains -1 and unknown code 9  | 20,696 (6,832 + 13,864)    | 11.25%    | `-1, 9` to `NaN`  | Guide: -1 = data missing; 9 = unknown (self reported)                  | Jana |     |
| V-L-006 | vehicles | `vehicle_direction_to`                      | Contains -1 and unknown code 9  | 20,729 (6,865 + 13,864)    | 11.27%    | `-1, 9` to `NaN`  | Guide: -1 = data missing; 9 = unknown (self reported)                  | Jana |     |
| V-L-007 | vehicles | `vehicle_location_restricted_lane_historic` | Contains -1 and unknown code 99 | 161,295 (159,544 + 1,751)  | 87.69%    | `-1, 99` to `NaN` | Guide: -1 = data missing; 99 = unknown (self reported)                 | Jana |     |
| V-L-008 | vehicles | `vehicle_location_restricted_lane`          | Contains -1 and unknown code 99 | 19,190 (5,368 + 13,822)    | 10.43%    | `-1, 99` to `NaN` | Guide: -1 = data missing; 99 = unknown (self reported)                 | Jana |     |
| V-L-009 | vehicles | `junction_location`                         | Contains -1 and unknown code 9  | 10,906 (2,456 + 8,450)     | 5.93%     | `-1, 9` to `NaN`  | Guide: -1 = data missing; 9 = unknown (self reported)                  | Jana |     |
| V-L-010 | vehicles | `skidding_and_overturning`                  | Contains -1 and unknown code 9  | 19,570 (5,435 + 14,135)    | 10.64%    | `-1, 9` to `NaN`  | Guide: -1 = data missing; 9 = unknown (self reported)                  | Jana |     |
| V-L-011 | vehicles | `hit_object_in_carriageway`                 | Contains -1 and unknown code 99 | 17,252 (3,113 + 14,139)    | 9.38%     | `-1, 99` to `NaN` | Guide: -1 = data missing; 99 = unknown (self reported)                 | Jana |     |
| V-L-012 | vehicles | `vehicle_leaving_carriageway`               | Contains -1 and unknown code 9  | 18,924 (5,378 + 13,546)    | 10.29%    | `-1, 9` to `NaN`  | Guide: -1 = data missing; 9 = unknown (self reported)                  | Jana |     |
| V-L-013 | vehicles | `hit_object_off_carriageway`                | Contains -1 and unknown code 99 | 16,537 (3,067 + 13,470)    | 8.99%     | `-1, 99` to `NaN` | Guide: -1 = data missing; 99 = unknown (self reported)                 | Jana |     |
| V-L-031 | vehicles | `hit_object_off_carriageway`                | Contains 0 | -    | 85.50%     | `-1, 99` to `NaN` | Guide: 0 = none                | Abdelrahman Mars |     |
| V-L-014 | vehicles | `first_point_of_impact`                     | Contains -1 and unknown code 9  | 10,746 (3,764 + 6,982)     | 5.84%     | `0` to `NaN`  | Guide: 0 = None                  | Abdelrahman Mars |     |
| V-L-015 | vehicles | `vehicle_left_hand_drive`                   | Contains -1 and unknown code 9  | 18,337 (196 + 18,141)      | 9.97%     | `-1, 9` to `NaN`  | Guide: -1 = data missing; 9 = Unknown                                  | Jana |     |
| V-L-016 | vehicles | `journey_purpose_of_driver_historic`        | Contains -1 and unknown code 6  | 171,233 (161,056 + 10,177) | 93.09%    | `-1, 6` to `NaN`  | Guide: -1 = data missing; 6 = Not known                                | Jana |     |
| V-L-017 | vehicles | `journey_purpose_of_driver`                 | Contains -1 and unknown code 6  | 97,013 (4,395 + 92,618)    | 52.74%    | `-1, 6` to `NaN`  | Guide: -1 = data missing; 6 = Not known or not requested (confirm, Q1) | Jana |     |
| V-L-018 | vehicles | `sex_of_driver`                             | Contains -1 and unknown code 3  | 24,490 (4,307 + 20,183)    | 13.31%    | `-1, 3` to `NaN`  | Guide: -1 = data missing; 3 = Not known                                | Jana |     |
| V-L-019 | vehicles | `age_of_driver`                             | Contains -1                     | 28,262                     | 15.36%    | `-1` to `NaN`     | Guide: -1 = data missing                                               | Jana |     |
| V-L-020 | vehicles | `age_band_of_driver`                        | Contains -1                     | 28,262                     | 15.36%    | `-1` to `NaN`     | Guide: -1 = data missing                                               | Jana |     |
| V-L-021 | vehicles | `engine_capacity_cc`                        | Contains -1                     | 44,869                     | 24.39%    | `-1` to `NaN`     | Guide: -1 = data missing                                               | Jana |     |
| V-L-022 | vehicles | `propulsion_code`                           | Contains -1                     | 38,869                     | 21.13%    | `-1` to `NaN`     | Guide: -1 = Undefined                                                  | Jana |     |
| V-L-023 | vehicles | `age_of_vehicle`                            | Contains -1                     | 183,948                    | 100%      | `-1` to `NaN`     | Guide: -1 = data missing                                               | Jana |     |
| V-L-024 | vehicles | `generic_make_model`                        | Contains -1                     | 37,531                     | 20.40%    | `-1` to `NaN`     | Guide: -1 = data missing                                               | Jana |     |
| V-L-025 | vehicles | `driver_imd_decile`                         | Contains -1                     | 41,539                     | 22.58%    | `-1` to `NaN`     | Guide: -1 = data missing                                               | Jana |     |
| V-L-026 | vehicles | `lsoa_of_driver`                            | Contains -1                     | 47,012                     | 25.56%    | `-1` to `NaN`     | Guide: -1 = data missing                                               | Jana |     |
| V-L-027 | vehicles | `driver_distance_banding`                   | Contains -1                     | 41,539                     | 22.58%    | `-1` to `NaN`     | -1 label is blank; same rows as `driver_imd_decile` -1                 | Jana |     |
| V-L-028 | vehicles | `age_of_vehicle`                            | All null after L-044            | 0                          | 100%      | No action         | Dropping needs team approval                                           | Jana |     |
| V-L-029 | collisions | `carriageway_hazards`                            | `0` to `NaN`            | 91375                          | 90%      | `0` to `NaN`         | Guide: 0 = NAN                                           | Abdelrahman Mars |     |
| V-L-030 | collisions | `second_road_number`                            | `-1` to `NaN`            | 25105                          | 24.73%      | `-1` to `NaN`         | Guide: -1 = data missing                                           | Abdelrahman Mars |     |
| V-L-030 | collisions | `lsoa_of_accident_location`                            | `"-1"` to `NaN`            | 4107                          | 4.05%      | `"-1"` to `NaN`         | Guide: -1 = data missing                                           | Abdelrahman Mars |     |

_(L-001 is an example. Replace it with your first real entry.)_
**Decision** is one of: `to NaN`, `keep as category`, `drop duplicate`, `no action`.

## Row counts per step

| Table                 | Raw rows | After duplicates removed | Final rows | Dropped |
| --------------------- | -------- | ------------------------ | ---------- | ------- |
| collisions            | 101525   | same                     | same       | 0       |
| vehicles              | 183,948  | same                     | same       | 0       |
| casualties            | 127,883  | 127,883                  | same       | 0       |
| merged modeling table |          |                          |            |         |
carriageway_hazards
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
| Orphan rows                                 | casualties            | 0             |           |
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
