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
| 017 | collisions | first_road_number_label                    |                |              |                      | Flag   |               | Abdelrahman Mars |     |
| 018 | collisions | first_road_number                    |                |              |                      | Flag   |               | Abdelrahman Mars |     |
| 019 | collisions | junction_control                    | 47.29% is NAN               |              | 47.29%                     | Flag   | So many nulls              | Abdelrahman Mars |     |
| 020 | collisions | junction_control_label                    | 47.29% is NAN               |              | 47.29%                     | Flag   | So many nulls              | Abdelrahman Mars |     |
| 021 | collisions | second_road_number_label                    | 24.73% is NAN               |              | 24.73%                     | Flag   | So many nulls and 58.25% is Unclassified               | Abdelrahman Mars |     |
| 022 | collisions | second_road_number                    | 24.73% is NAN               |              | 24.73%                     | Flag   | So many nulls and 58.25% is Unclassified              | Abdelrahman Mars |     |
| 023 | vehicles | age_of_driver_label                    | 100.0% is NAN               |              | 100.0%                     | Drop   | So many nulls              | Abdelrahman Mars |     |
| 024 | vehicles | age_of_vehicle                    | 100.0% is NAN               |              | 100.0%                     | Drop   | So many nulls              | Abdelrahman Mars |     |
| 025 | vehicles | engine_capacity_cc_label                    | 100.0% is NAN               |              | 100.0%                     | Drop   | So many nulls              | Abdelrahman Mars |     |
| 026 | vehicles | engine_capacity_cc                    | 24.39% is NAN               |              | 24.39%                   | Flag   |  nulls              | Abdelrahman Mars |     |
| 027 | vehicles | generic_make_model_label   | 100% is NAN               |              | 100%                     | Drop   |  So many nulls              | Abdelrahman Mars |     |
| 028 | vehicles | generic_make_model                    | 20.4% is NAN               |              | 20.4%                     | Flag   |  nulls              | Abdelrahman Mars |     |
| 029 | vehicles | hit_object_in_carriageway_label                    | 94.85% is NAN               |              | 94.85%                     | Drop   |  nulls              | Abdelrahman Mars |     |
| 030 | vehicles | hit_object_in_carriageway                    | 9.38% is NAN               |              | 9.38%                     | Flag   |  nulls              | Abdelrahman Mars |     |
| 032 | vehicles | hit_object_off_carriageway                    | 94.49% is NAN               |              | 94.49%                     | Drop   |  nulls              | Abdelrahman Mars |     |
| 033 | vehicles | hit_object_off_carriageway_label                    | 94.49% is NAN               |              | 94.49%                     | Drop   |  nulls              | Abdelrahman Mars |     |
| 033 | vehicles | journey_purpose_of_driver_historic_label                    | 93.09% is NAN               |              | 93.09%                     | Drop   |  nulls              | Abdelrahman Mars |     |
| 033 | vehicles | journey_purpose_of_driver_historic                    | 93.09% is NAN               |              | 93.09%                     | Drop   |  nulls              | Abdelrahman Mars |     |
| 033 | vehicles | skidding_and_overturning_label                    | 89.54% is NAN               |              | 89.54%                     | Drop   |  nulls              | Abdelrahman Mars |     |
| 033 | vehicles | skidding_and_overturning                    | 89.54% is NAN               |              | 89.54%                     | Drop   |  nulls              | Abdelrahman Mars |     |