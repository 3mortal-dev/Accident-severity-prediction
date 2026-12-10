
# EDA Log

One row per change. Add rows as you work and never delete them. Print the counts from your script, not by hand.

## Decisions Table

| ID    | Table      | Column                                             | Problem                         | Data type | % of rows   | Decision         | Reason                                  | Who     | PR  |
| ----- | ---------- | -------------------------------------------------- | ------------------------------- | -------------- | ----------- | ---------------- | --------------------------------------- | ------- | --- |
| 001 | casualty | age_of_casualty_label                    | 100% rows are null                |         | 100% | Drop   | So many nulls              | Abdelrahman Mars |     |
| 002 | collisions | speed_limit_label                    | 100% rows are null                |         | 100% | Drop   | So many nulls              | Abdelrahman Mars |     |
| 003 | collisions | local_authority_district_label                    | 100% rows are null                |         | 100% | Drop   | So many nulls              | Abdelrahman Mars |     |
| 004 | collisions | local_authority_district                    | 100% rows are null                |         | 100% | Drop   | So many nulls              | Abdelrahman Mars |     |
| 005 | collisions | local_authority_highway_current_label                    | 100% rows are null                |         | 100% | Drop   | So many nulls              | Abdelrahman Mars |     |
| 006 | collisions | local_authority_highway_current                    | meaning less               |         | 100% | Flag   | Neads other dataset to understand codes meaing              | Abdelrahman Mars |     |
| 007 | collisions | carriageway_hazards_historic_label                    |  99.74% rows are null               |           | 99.74% | Drop   | So many nulls              | Abdelrahman Mars |     |
| 008 | collisions | carriageway_hazards_historic                    | 86.72% rows are null               |           | 86.72% | Drop   | So many nulls              | Abdelrahman Mars |     |
| 009 | collisions | special_conditions_at_site_label                    | 99.73% rows are null               |           | 99.73% | Drop   | So many nulls              | Abdelrahman Mars |     |
| 010 | collisions | special_conditions_at_site                    | 86.76% rows are null               |           | 86.76% | Drop   | So many nulls              | Abdelrahman Mars |     |
| 011 | collisions | carriageway_hazards_label                    | 95.95% rows are null               |            |                     95.95% | Drop   | So many nulls              | Abdelrahman Mars |     |
| 012 | collisions | carriageway_hazards                    | 95.95% rows are null               |            |                     95.95% | Drop   | So many nulls              | Abdelrahman Mars |     |
| 013 | collisions | pedestrian_crossing_physical_facilities_historic_label                    | 86.89% rows are null               |             |                     86.89% | Drop   | So many nulls              | Abdelrahman Mars |     |
| 014 | collisions | pedestrian_crossing_physical_facilities_historic                    | 86.89% rows are null               |             |                     86.89% | Drop   | So many nulls              | Abdelrahman Mars |     |
| 015 | collisions | junction_detail_historic_label                    | 86.55% rows are null               |              |                     86.55% | Drop   | So many nulls              | Abdelrahman Mars |     |
| 016 | collisions | junction_detail_historic                    | 86.55% rows are null               |              |                     86.55% | Drop   | So many nulls              | Abdelrahman Mars |     |
| 017 | collisions | first_road_number_label                    | 59.15% rows are null               |              | 59.15%                      | Drop   |               | Abdelrahman Mars |     |
| 018 | collisions | first_road_number                    |                |              |                      | Flag   |               | Abdelrahman Mars |     |
| 019 | collisions | junction_control                    | 47.29% is NAN               |              | 47.29%                     | Drop   | So many nulls              | Abdelrahman Mars |     |
| 020 | collisions | junction_control_label                    | 47.29% is NAN               |              | 47.29%                     | Drop   | So many nulls              | Abdelrahman Mars |     |
| 021 | collisions | second_road_number_label                    | 24.73% is NAN & 58.25% is 0               |              | 24.73%                     | Drop   | Guide: 0 = first_road_class is C or Unclassified. These roads do not have official numbers so recorded as zero               | Abdelrahman Mars |     |
| 021-2 | collisions | first_road_class                    | 40.84% is 0               |              | 40.84%                     | Flag Important   | Guide: 0 = first_road_class is C or Unclassified. These roads do not have official numbers so recorded as zero               | Abdelrahman Mars |     |
| 022 | collisions | second_road_number                    | 24.73% is NAN               |              | 24.73%                     | Flag   | So many nulls and 58.25% is Unclassified              | Abdelrahman Mars |     |
| 022-1 | collisions | second_road_number                    | 58.25% is 0               |              | 58.25%                     | Flag   | Guide: 0 = first_road_class is C or Unclassified. These roads do not have official numbers so recorded as zero              | Abdelrahman Mars |     |
| 022-2 | collisions | pedestrian_crossing_human_control_historic                    | 87.0% is null               |              | 87.0%                     | Drop   |               | Abdelrahman Mars |     |
| 022-3 | collisions | pedestrian_crossing_human_control_historic_label                    | 87.0% is null               |              | 87.0%                     | Drop   |               | Abdelrahman Mars |     |
| 023 | vehicles | age_of_driver_label                               | 100.0% is NAN                |                                | 100.0%  | Drop          | Numeric field, label column is empty (0 unique)                     | Abdelrahman Mars |       |
| 024 | vehicles | age_of_vehicle                                    | 100.0% is NAN                |                                | 100.0%  | Drop          | So many nulls                                                       | Abdelrahman Mars |       |
| 025 | vehicles | engine_capacity_cc_label                          | 100.0% is NAN                |                                | 100.0%  | Drop          | Numeric field, label column is empty (0 unique)                     | Abdelrahman Mars |       |
| 026 | vehicles | generic_make_model_label                          | 100.0% is NAN                |                                | 100.0%  | Drop          | Text field, label column is empty (0 unique)                        | Abdelrahman Mars |       |
| 027 | vehicles | hit_object_in_carriageway_label                   | 94.85% is NAN                | 85.47% code 0 + 9.38% missing | 94.85%  | Drop          | Redundant with the code column                                      | Abdelrahman Mars |       |
| 028 | vehicles | hit_object_in_carriageway                         | 94.85% is NAN                | same split as above            | 94.85%  | Drop          | Code 0 was set to NaN; derive a binary hit flag from raw, then drop | Abdelrahman Mars |       |
| 029 | vehicles | hit_object_off_carriageway_label                  | 94.49% is NAN                | 85.50% code 0 + 8.99% missing | 94.49%  | Drop          | Redundant with the code column                                      | Abdelrahman Mars |       |
| 030 | vehicles | hit_object_off_carriageway                        | 94.49% is NAN                | same split as above            | 94.49%  | Drop          | Code 0 was set to NaN; derive a binary hit flag from raw, then drop | Abdelrahman Mars |       |
| 031 | vehicles | journey_purpose_of_driver_historic_label          | 93.09% is NAN                |                                | 93.09%  | Merge + Drop  | 2011-spec field; fills gaps in journey_purpose_of_driver            | Abdelrahman Mars |       |
| 032 | vehicles | journey_purpose_of_driver_historic                | 93.09% is NAN                |                                | 93.09%  | Merge + Drop  | Codes differ (3, 4 → 7); 5 "Other" has no match                     | Abdelrahman Mars |       |
| 033 | vehicles | skidding_and_overturning_label                    | 89.54% is NAN                | 78.90% code 0 + 10.64% missing | 89.54%  | Drop          | Redundant with the code column                                      | Abdelrahman Mars |       |
| 034 | vehicles | skidding_and_overturning                          | 89.54% is NAN                | same split as above            | 89.54%  | Drop          | Code 0 was set to NaN; derive a binary flag from raw, then drop     | Abdelrahman Mars |       |
| 035 | vehicles | vehicle_manoeuvre_historic_label                  | 88.76% is NAN                |                                | 88.76%  | Merge + Drop  | 20,669 old rows may fill the 18,281 nulls in vehicle_manoeuvre      | Abdelrahman Mars |       |
| 036 | vehicles | vehicle_manoeuvre_historic                        | 88.76% is NAN                |                                | 88.76%  | Merge + Drop  | Codes 16, 17, 18 → 19                                               | Abdelrahman Mars |       |
| 037 | vehicles | vehicle_location_restricted_lane_historic_label   | 87.69% is NAN                |                                | 87.69%  | Merge + Drop  | 22,653 old rows vs 19,190 nulls in the new field                    | Abdelrahman Mars |       |
| 038 | vehicles | vehicle_location_restricted_lane_historic         | 87.69% is NAN                |                                | 87.69%  | Merge + Drop  | Codes 3 → 2, 7 and 8 → 6; 10 has no match                           | Abdelrahman Mars |       |
| 039 | vehicles | journey_purpose_of_driver_label                   | 93.09% is NAN                |                                | 93.09%  | Drop          | New 2024 field; may drop after merging historic                     | Abdelrahman Mars |       |
| 040 | vehicles | journey_purpose_of_driver                         | 93.09% is NAN                |                                | 93.09%  | Drop          | Keep with 'Missing' category                                        | Abdelrahman Mars |       |
| 041 | vehicles | lsoa_of_driver                                    | 25.56% is NAN                | 33,457 unique                  | 25.56%  | Flag          | England and Wales only (structural); too granular to encode         | Abdelrahman Mars |       |
| 042 | vehicles | engine_capacity_cc                                | 24.39% is NAN                |                                | 24.39%  | Flag          | Structural: pedal cycles and EVs have no engine; check by type      | Abdelrahman Mars |       |
| 043 | vehicles | driver_distance_banding_label                     | 22.58% is NAN                | same 41,539 rows as IMD        | 22.58%  | Flag          | Field introduced 2023; 'Missing' category                           | Abdelrahman Mars |       |
| 044 | vehicles | driver_distance_banding                           | 22.58% is NAN                |                                | 22.58%  | Flag          | Same rows as driver_imd_decile                                      | Abdelrahman Mars |       |
| 045 | vehicles | driver_imd_decile_label                           | 22.58% is NAN                |                                | 22.58%  | Flag          | Field introduced 2016; 'Missing' category                           | Abdelrahman Mars |       |
| 046 | vehicles | driver_imd_decile                                 | 22.58% is NAN                |                                | 22.58%  | Flag          | Same rows as driver_distance_banding                                | Abdelrahman Mars |       |
| 047 | vehicles | propulsion_code_label                             | 21.13% is NAN                |                                | 21.13%  | Flag          | Likely structural (pedal cycles); check by vehicle_type             | Abdelrahman Mars |       |
| 048 | vehicles | propulsion_code                                   | 21.13% is NAN                |                                | 21.13%  | Flag          | Likely structural (pedal cycles); check by vehicle_type             | Abdelrahman Mars |       |
| 049 | vehicles | generic_make_model                                | 20.4% is NAN                 | +2.0% "MAKE AND MODEL REDACTED"| 20.4%   | Flag          | Redacted text is a hidden null; 776 unique values                   | Abdelrahman Mars |       |
| 050 | vehicles | age_band_of_driver_label                          | 15.36% is NAN                | same 28,262 rows as age        | 15.36%  | Flag          | 'Missing' category                                                  | Abdelrahman Mars |       |
| 051 | vehicles | age_band_of_driver                                | 15.36% is NAN                |                                | 15.36%  | Flag          | 'Missing' category                                                  | Abdelrahman Mars |       |
| 052 | vehicles | age_of_driver                                     | 15.36% is NAN                |                                | 15.36%  | Flag          | Median + missing flag, or use the band instead                      | Abdelrahman Mars |       |
| 053 | vehicles | sex_of_driver_label                               | 13.31% is NAN                |                                | 13.31%  | Flag          | 'Missing' category                                                  | Abdelrahman Mars |       |
| 054 | vehicles | sex_of_driver                                     | 13.31% is NAN                |                                | 13.31%  | Flag          | 'Missing' category                                                  | Abdelrahman Mars |       |
| 055 | vehicles | vehicle_direction_to_label                        | 11.27% is NAN                | 33 more than "from"            | 11.27%  | Flag          | 'Missing' category                                                  | Abdelrahman Mars |       |
| 056 | vehicles | vehicle_direction_to                              | 11.27% is NAN                |                                | 11.27%  | Flag          | Check consistency with direction_from                               | Abdelrahman Mars |       |
| 057 | vehicles | vehicle_direction_from_label                      | 11.25% is NAN                |                                | 11.25%  | Flag          | 'Missing' category                                                  | Abdelrahman Mars |       |
| 058 | vehicles | vehicle_direction_from                            | 11.25% is NAN                |                                | 11.25%  | Flag          | Check consistency with direction_to                                 | Abdelrahman Mars |       |
| 059 | vehicles | vehicle_location_restricted_lane_label            | 10.43% is NAN                |                                | 10.43%  | Fix (merge)   | Can be reduced by merging the historic field                        | Abdelrahman Mars |       |
| 060 | vehicles | vehicle_location_restricted_lane                  | 10.43% is NAN                | 85.38% code 0                  | 10.43%  | Fix (merge)   | Can be reduced by merging the historic field                        | Abdelrahman Mars |       |
| 061 | vehicles | vehicle_leaving_carriageway_label                 | 10.29% is NAN                | 78.91% did not leave           | 10.29%  | Flag          | 'Missing' category                                                  | Abdelrahman Mars |       |
| 062 | vehicles | vehicle_leaving_carriageway                       | 10.29% is NAN                |                                | 10.29%  | Flag          | 'Missing' category                                                  | Abdelrahman Mars |       |
| 063 | vehicles | vehicle_left_hand_drive_label                     | 9.97% is NAN                 | 88.57% 'No'                    | 9.97%   | Keep          | Low variance; fill 'Missing'                                        | Abdelrahman Mars |       |
| 064 | vehicles | vehicle_left_hand_drive                           | 9.97% is NAN                 |                                | 9.97%   | Keep          | Low variance; fill 'Missing'                                        | Abdelrahman Mars |       |
| 065 | vehicles | vehicle_manoeuvre_label                           | 9.94% is NAN                 |                                | 9.94%   | Fix (merge)   | Can be reduced by merging the historic field                        | Abdelrahman Mars |       |
| 066 | vehicles | vehicle_manoeuvre                                 | 9.94% is NAN                 |                                | 9.94%   | Fix (merge)   | Can be reduced by merging the historic field                        | Abdelrahman Mars |       |
| 067 | vehicles | junction_location_label                           | 5.93% is NAN                 |                                | 5.93%   | Keep          | Fill 'Missing'                                                      | Abdelrahman Mars |       |
| 068 | vehicles | junction_location                                 | 5.93% is NAN                 |                                | 5.93%   | Keep          | Fill 'Missing'                                                      | Abdelrahman Mars |       |
| 069 | vehicles | first_point_of_impact_label                       | 5.84% is NAN                 |                                | 5.84%   | Keep          | Fill 'Missing'                                                      | Abdelrahman Mars |       |
| 070 | vehicles | first_point_of_impact                             | 5.84% is NAN                 |                                | 5.84%   | Keep          | Fill 'Missing'                                                      | Abdelrahman Mars |       |
| 071 | vehicles | towing_and_articulation_label                     | 3.7% is NAN                  | 95.07% no tow                  | 3.7%    | Keep          | Low variance; fill 'Missing'                                        | Abdelrahman Mars |       |
| 072 | vehicles | towing_and_articulation                           | 3.7% is NAN                  |                                | 3.7%    | Keep          | Low variance; fill 'Missing'                                        | Abdelrahman Mars |       |
| 073 | vehicles | vehicle_type_label                                | 0.16% is NAN (294 rows)      |                                | 0.16%   | Keep          | Fill 'Unknown' or drop the rows                                     | Abdelrahman Mars |       |
| 074 | vehicles | vehicle_type                                      | 0.16% is NAN (294 rows)      |                                | 0.16%   | Keep          | Fill 'Unknown' or drop the rows                                     | Abdelrahman Mars |       |
| 075 | vehicles | collision_year                                    | 0% NAN, 1 unique value (2025)|                                | 0.0%    | Drop (late)   | Constant; keep only until the join with collisions is done          | Abdelrahman Mars |       |
| 076 | vehicles | vehicle_reference                                 | 0% NAN, max value 291        | 32 also looks high             | 0.0%    | Flag          | Outlier; check against number_of_vehicles in collisions             | Abdelrahman Mars |       |
| 077 | vehicles | collision_year                                 |         |              | 100%    | Drop          | 100% values are 2025             | Abdelrahman Mars |       |


## Imposible values 
| No  | Table    | Column                                            | Finding                      | Detail                         | count   | %        | Action                                                              | Owner            | Notes |
| --- | -------- | ------------------------------------------------- | ---------------------------- | ------------------------------ | ------- | ------------- | ------------------------------------------------------------------- | ---------------- | ----- |
| 001| vehicle | engine_capacity_cc                                 | cc > 10,000        | this is impossible             |     | 1.023%          |          | Abdelrahman Elmarsafawy |       |
| 002| vehicle | age_of_driver                                 | driver > 10        | this is impossible             | 281    | 0.152%          |          | Abdelrahman Elmarsafawy |       |
| 003| collision | latitude & longitude                                 | values  =Null        | this may be misleading             | 2    | -          | Drop rows         | Abdelrahman Elmarsafawy |       |


## Notes

generic_make_model has Car make and model, so we can extarct cr make form it.


## Rare categories

## Rare Categories Summary

| No | Table | Column | Number of rare categories | Action | Owner | Notes |
|---:|---|---|---:|---|---|---|
| 001 | Vehicles | lsoa_of_driver | 33457 | | Abdelrahman Elmarsafawy | |
| 002 | Casualties | lsoa_of_casualty | 31358 | | Abdelrahman Elmarsafawy | |
| 003 | Collisions | lsoa_of_accident_location | 27178 | | Abdelrahman Elmarsafawy | |
| 004 | Vehicles | generic_make_model | 760 | | Abdelrahman Elmarsafawy | |
| 005 | Collisions | local_authority_ons_district | 346 | | Abdelrahman Elmarsafawy | |
| 006 | Collisions | local_authority_ons_district_label | 344 | | Abdelrahman Elmarsafawy | |
| 007 | Collisions | local_authority_highway | 186 | | Abdelrahman Elmarsafawy | |
| 008 | Collisions | local_authority_highway_current | 186 | | Abdelrahman Elmarsafawy | |
| 009 | Collisions | local_authority_highway_label | 181 | | Abdelrahman Elmarsafawy | |
| 010 | Vehicles | vehicle_type_label | 13 | | Abdelrahman Elmarsafawy | |
| 011 | Casualties | casualty_type_label | 12 | | Abdelrahman Elmarsafawy | |
| 012 | Collisions | police_force_label | 8 | | Abdelrahman Elmarsafawy | |
| 013 | Vehicles | vehicle_manoeuvre_label | 7 | | Abdelrahman Elmarsafawy | |
| 014 | Casualties | pedestrian_movement_label | 7 | | Abdelrahman Elmarsafawy | |
| 015 | Vehicles | vehicle_leaving_carriageway_label | 6 | | Abdelrahman Elmarsafawy | |
| 016 | Vehicles | propulsion_code_label | 6 | | Abdelrahman Elmarsafawy | |
| 017 | Vehicles | towing_and_articulation_label | 5 | | Abdelrahman Elmarsafawy | |
| 018 | Vehicles | vehicle_location_restricted_lane_label | 5 | | Abdelrahman Elmarsafawy | |
| 019 | Collisions | weather_conditions_label | 5 | | Abdelrahman Elmarsafawy | |
| 020 | Casualties | pedestrian_location_label | 4 | | Abdelrahman Elmarsafawy | |
| 021 | Casualties | bus_or_coach_passenger_label | 4 | | Abdelrahman Elmarsafawy | |
| 022 | Collisions | pedestrian_crossing_human_control_historic_label | 3 | | Abdelrahman Elmarsafawy | |
| 023 | Collisions | pedestrian_crossing_label | 3 | | Abdelrahman Elmarsafawy | |
| 024 | Collisions | second_road_class_label | 2 | | Abdelrahman Elmarsafawy | |
| 025 | Collisions | road_surface_conditions_label | 2 | | Abdelrahman Elmarsafawy | |
| 026 | Vehicles | age_band_of_driver_label | 2 | | Abdelrahman Elmarsafawy | |
| 027 | Casualties | pedestrian_road_maintenance_worker_label | 1 | | Abdelrahman Elmarsafawy | |
| 028 | Casualties | escooter_flag_label | 1 | | Abdelrahman Elmarsafawy | |
| 029 | Vehicles | escooter_flag_label | 1 | | Abdelrahman Elmarsafawy | |
| 030 | Vehicles | junction_location_label | 1 | | Abdelrahman Elmarsafawy | |
| 031 | Collisions | first_road_class_label | 1 | | Abdelrahman Elmarsafawy | |
| 032 | Collisions | light_conditions_label | 1 | | Abdelrahman Elmarsafawy | |
| 033 | Casualties | casualty_class_label | 0 | | Abdelrahman Elmarsafawy | |
| 034 | Casualties | age_band_of_casualty_label | 0 | | Abdelrahman Elmarsafawy | |
| 035 | Casualties | casualty_severity_label | 0 | | Abdelrahman Elmarsafawy | |
| 036 | Casualties | enhanced_casualty_severity_label | 0 | | Abdelrahman Elmarsafawy | |
| 037 | Casualties | car_passenger_label | 0 | | Abdelrahman Elmarsafawy | |
| 038 | Casualties | casualty_imd_decile_label | 0 | | Abdelrahman Elmarsafawy | |
| 039 | Casualties | casualty_injury_based_label | 0 | | Abdelrahman Elmarsafawy | |
| 040 | Casualties | casualty_distance_banding_label | 0 | | Abdelrahman Elmarsafawy | |
| 041 | Casualties | sex_of_casualty_label | 0 | | Abdelrahman Elmarsafawy | |
| 042 | Collisions | collision_injury_based_label | 0 | | Abdelrahman Elmarsafawy | |
| 043 | Collisions | urban_or_rural_area_label | 0 | | Abdelrahman Elmarsafawy | |
| 044 | Collisions | did_police_officer_attend_scene_of_accident_label | 0 | | Abdelrahman Elmarsafawy | |
| 045 | Collisions | junction_detail_label | 0 | | Abdelrahman Elmarsafawy | |
| 046 | Collisions | road_type_label | 0 | | Abdelrahman Elmarsafawy | |
| 047 | Collisions | collision_severity_label | 0 | | Abdelrahman Elmarsafawy | |
| 048 | Collisions | day_of_week_label | 0 | | Abdelrahman Elmarsafawy | |
| 049 | Collisions | trunk_road_flag_label | 0 | | Abdelrahman Elmarsafawy | |
| 050 | Vehicles | vehicle_direction_from_label | 0 | | Abdelrahman Elmarsafawy | |
| 051 | Vehicles | vehicle_direction_to_label | 0 | | Abdelrahman Elmarsafawy | |
| 052 | Vehicles | first_point_of_impact_label | 0 | | Abdelrahman Elmarsafawy | |
| 053 | Vehicles | vehicle_left_hand_drive_label | 0 | | Abdelrahman Elmarsafawy | |
| 054 | Vehicles | sex_of_driver_label | 0 | | Abdelrahman Elmarsafawy | |
| 055 | Vehicles | driver_imd_decile_label | 0 | | Abdelrahman Elmarsafawy | |
| 056 | Vehicles | driver_distance_banding_label | 0 | | Abdelrahman Elmarsafawy | |


## Which columns need a _missing flag.

*decisions: When we add _missing flags*
- Categorecal: Fill with *Unknown* however the missing presentage
-  Numerical: fill with *Missing* 