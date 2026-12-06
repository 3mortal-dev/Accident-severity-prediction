# EDA Log

One row per change. Add rows as you work and never delete them. Print the counts from your script, not by hand.

## Decisions Table

| ID    | Table      | Column                                             | Problem                         | Values changed | % of rows   | Decision         | Reason                                  | Who     | PR  |
| ----- | ---------- | -------------------------------------------------- | ------------------------------- | -------------- | ----------- | ---------------- | --------------------------------------- | ------- | --- |
| 001 | casualty | age_of_casualty_label                    | 100% rows are null                | All rows        | 100 | Drop   | So many nulls              | Abdelrahman Mars |     |
| 002 | collisions | speed_limit_label                    | 100% rows are null                | All rows        | 100 | Drop   | So many nulls              | Abdelrahman Mars |     |
| 003 | collisions | local_authority_district_label                    | 100% rows are null                | All rows        | 100 | Drop   | So many nulls              | Abdelrahman Mars |     |
| 004 | collisions | local_authority_district                    | 100% rows are null                | All rows        | 100 | Drop   | So many nulls              | Abdelrahman Mars |     |
| 005 | collisions | local_authority_highway_current_label                    | 100% rows are null                | All rows        | 100 | Drop   | So many nulls              | Abdelrahman Mars |     |
| 006 | collisions | local_authority_highway_current                    | meaning less               | All rows        | 100 | Flag   | Neads other dataset to understand codes meaing              | Abdelrahman Mars |     |
| 007 | collisions | carriageway_hazards_historic_label                    |  99.74% rows are null               | 101263          | 99.74 | Drop   | So many nulls              | Abdelrahman Mars |     |
| 008 | collisions | carriageway_hazards_historic                    | 86.72% rows are null               | 88038          | 86.72 | Drop   | So many nulls              | Abdelrahman Mars |     |
| 009 | collisions | special_conditions_at_site_label                    | 99.73% rows are null               | 88038          | 99.73% | Drop   | So many nulls              | Abdelrahman Mars |     |
| 010 | collisions | special_conditions_at_site                    | 86.76% rows are null               | 88038          | 86.76% | Drop   | So many nulls              | Abdelrahman Mars |     |
| 011 | collisions | carriageway_hazards_label                    | 95.95% rows are null               | 97416           |                     95.95% | Drop   | So many nulls              | Abdelrahman Mars |     |
| 012 | collisions | carriageway_hazards                    | 95.95% rows are null               | 97416           |                     95.95% | Drop   | So many nulls              | Abdelrahman Mars |     |
| 013 | collisions | pedestrian_crossing_physical_facilities_historic_label                    | 86.89% rows are null               | 88218            |                     86.89% | Drop   | So many nulls              | Abdelrahman Mars |     |
| 014 | collisions | pedestrian_crossing_physical_facilities_historic                    | 86.89% rows are null               | 88218            |                     86.89% | Drop   | So many nulls              | Abdelrahman Mars |     |
| 015 | collisions | junction_detail_historic_label                    | 86.55% rows are null               | 87871             |                     86.55% | Drop   | So many nulls              | Abdelrahman Mars |     |
| 016 | collisions | junction_detail_historic                    | 86.55% rows are null               | 87871             |                     86.55% | Drop   | So many nulls              | Abdelrahman Mars |     |
| 017 | collisions | first_road_number_label                    |                |              |                      | Flag   |               | Abdelrahman Mars |     |
| 018 | collisions | first_road_number                    |                |              |                      | Flag   |               | Abdelrahman Mars |     |
| 019 | collisions | junction_control                    | 47.29% is NAN               |              | 47.29%                     | Flag   | So many nulls              | Abdelrahman Mars |     |
| 020 | collisions | junction_control_label                    | 47.29% is NAN               |              | 47.29%                     | Flag   | So many nulls              | Abdelrahman Mars |     |
| 020 | collisions | second_road_number_label                    | 24.73% is NAN               |              | 24.73%                     | Flag   | So many nulls and 58.25% is Unclassified               | Abdelrahman Mars |     |
| 020 | collisions | second_road_number                    | 24.73% is NAN               |              | 24.73%                     | Flag   | So many nulls and 58.25% is Unclassified              | Abdelrahman Mars |     |
