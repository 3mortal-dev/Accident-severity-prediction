# Contributions

This document records **who did what**, using evidence from Git history, pull requests,
reviews, issues, and the team's cleaning/EDA logs. It is a snapshot of the repository as
of **12 December 2026**.

The goal is traceability, not a scoreboard. A commit count measures activity, not
difficulty or quality. Where the evidence is ambiguous, the ambiguity is stated instead
of guessed.

## Team roster

| Contributor | GitHub handle(s) | Role in this repository |
|---|---|---|
| **Ammar** | `3mortal`, `3mortal-dev` | Repository owner and maintainer; data preparation, cleaning infrastructure, feature engineering, split/preprocessing, baseline modelling, CI, documentation |
| **Abdelrahman Walid Elmarsafawy** | `abdelrahman390` | Data merging/decoding, casualty cleaning, EDA Task 1, column drops, README fixes, reviewer/merger |
| **Jana Mahmoud** | `Jana-Badr`, `Jana Mahmoud` | Vehicle decoding and cleaning, EDA Task 2 (target and time) |
| **Abdelrhman** | `abdelrhman8707` (appears as `Abdelrhman7807` in branch names and logs) | Casualty cleaning (second batch), EDA Task 3 (road and environment) |
| **Sara Mahmoud** | `sarahmahmoudmohamed485-lab` | EDA Task 4 (vehicles and people), reviewer |

> The two Jana accounts are the same person, and the two Abdelrahman names in the commit
> history (`abdelrahman390` and `Abdelrahman Walid Elmarsafawy`) are the same person.
> This was confirmed by the team. `abdelrhman8707` is a **separate** contributor from
> `abdelrahman390`.

## How contributions were measured

### Sources

1. **Commits** — `git log --all --no-merges --pretty=format:'%h|%an|%ad|%s' --date=short`,
   covering every branch.
2. **Pull requests** — `gh pr list --state all --limit 200` plus the GitHub API for each
   PR (`pulls/{n}`, `pulls/{n}/reviews`, `pulls/{n}/comments`, `issues/{n}/comments`).
3. **Issues** — `gh issue list --state all --limit 200`.
4. **Team logs** — the `Who` and `PR` columns in
   [cleaning_log.md](cleaning_log.md) and [EDA_log.md](EDA_log.md), and the task briefs
   in the team's Obsidian vault.

### Counting rules

- **Meaningful commits** exclude merge commits and commits whose message begins with
  `Agent host session` (editor/agent checkpoints). Raw non-merge counts are higher:
  Ammar 75, Abdelrahman 41, Jana 5, Abdelrhman 2, Sara 1.
- **PRs authored** counts PRs opened by the person, regardless of who merged them.
- **PRs merged** counts PRs where the person is recorded as the merger. Two merged PRs
  (#25, #27) have no attributed merger in the API; they are not assigned to anyone.
- **Approvals** counts `APPROVED` review states. `COMMENTED` reviews are not counted as
  approvals.
- **Issues opened** counts issues authored by the person. Most issues are task briefs
  opened by the maintainer; delivery is credited through the closing PR, not the issue
  author.

### Snapshot limits

- GitHub search and the local clone can lag by a few minutes. The counts reflect the
  state at the snapshot date.
- A PR author may not be the only implementer. When a PR was opened on someone else's
  branch, the branch and file evidence are called out.
- Merging is administrative. A merger may also have reviewed the PR, and a reviewer may
  have contributed code separately.

## Summary

| Contributor | Meaningful commits | PRs authored | PRs merged | Approvals | Issues opened |
|---|---:|---:|---:|---:|---:|
| Ammar | **53** | 8 | **13** | **10** | **11** |
| Abdelrahman Walid Elmarsafawy | 41 | **11** | 8 | 7 | 1 |
| Jana Mahmoud | 5 | 2 | 0 | 0 | 0 |
| Abdelrhman | 2 | 2 | 0 | 0 | 0 |
| Sara Mahmoud | 1 | 1 | 0 | 1 | 0 |
| **Total** | **102** | **24** | **21 attributed** | **18** | **12** |

There are 24 PRs in total: 23 merged and 1 closed without merging (#12). Of the 23
merged, 21 have an attributed merger; #25 and #27 do not.

## What each member did

### Ammar (`3mortal`, `3mortal-dev`)

Ammar bootstrapped and maintained the repository and built the path from raw data to a
tested baseline model.

**Repository and CI**

- Initial commit `8c60877`, project README `b9673ee`, cleanup `0f3d862`.
- Reorganised the source tree into logical directories: `0751a4d`, `6cee771`, `8d78e42`,
  `0663e06`.
- Added the GitHub Actions labeler and issue-summary workflows: `1ed385d`, `cbbe5ef`,
  `57a6c34`, `67d2495`, `7271bd6`, and the issue templates `592f181` (PR #7).

**Data preparation and exploration**

- Added the three exploration notebooks `58c76c4` and opened PR #6.
- Added the prepare/decoding structure and vehicle decoding command (PRs #2, #3, #4).

**Cleaning infrastructure**

- Wrote the cleaning policy and log templates: `d79f817`, `9d5365a`.
- Built the collisions cleaning script and notebook: `340a638`, `00d1301`, `976401a`,
  `6fcfb25` (issue #13, PR #17).
- Added the first vehicles cleaning script `b5fc668`, then refactored the vehicle notebook
  from two half-table flows into one full-table flow `142db03` (PR #31).
- Fixed guide column names and a missing-code key: `f6c1132`, `d0af6c2`.

**Features, split, preprocessing, modelling**

- Wrote the leakage audit `1b0a31f` and the feature-engineering module `e867570`.
- Added the chronological split `47f3c10`, the linear/tree preprocessors `9674ad4`, and
  the sanity-check notebook `cd394bd`.
- Ran the baseline experiments and wrote the baseline test evaluation and the accuracy
  explanation `41eee54`; saved the winning pipeline `6d3d048`.
- Added the first hotspot EDA implementation `cf6ae5a`, and completed the full hotspot
  analysis with persistence, DBSCAN, exposure-adjusted rates, and nine named hotspots
  (issue #23 **closed**).

**Review and maintenance**

- Approved 10 PRs: #1, #8, #9, #10, #18, #26, #29, #32, #35, #36.
- Merged 13 PRs: #1, #2, #3, #4, #6, #7, #8, #9, #10, #17, #18, #24, #35.
- Opened the task issues #5, #11, #13–#16, #19–#23.

### Abdelrahman Walid Elmarsafawy (`abdelrahman390`)

Abdelrahman worked across data merging, casualty cleaning, EDA Task 1, and review/merge.

**Data merging and decoding**

- Opened and delivered the first merge of the casualty and collision tables with the
  guide (PR #1, commits `3d2fca5`, `df29980`).
- Updated the dataset URLs (PR #8, `68e63b0`) and the collision decoder (PR #9,
  `e1c0368`).

**Casualty cleaning**

- Delivered the first casualty standardisation batch, covering `casualty_imd_decile`,
  `sex_of_casualty`, `age_of_casualty`, `age_band_of_casualty`, `pedestrian_location`,
  `pedestrian_road_maintenance_worker`, and `casualty_distance_banding` (issue #15,
  PR #10, commits `750b683`, `a264478`, `1964cd4`, `1f1d332`, `7747c1b`).
- Helped complete the second casualty batch (`1bbd5e4`, "completed Abdelrhman7807
  task"); the PR itself (#24) is authored by Abdelrhman.

**EDA Task 1 and column selection**

- Delivered data-quality and missingness work through PRs #27, #32, and #35 (commits
  `5edcba8`, `1dc964d`, `43273b5`, `72cfce2`, `8a0235f`).
- Contributed the column-drop script and decisions (`src/04_eda/drop_columns.py`,
  PR #32), and the null-heavy-column issue #28.

**README and output**

- Fixed README data-source details (PR #29, `e5aff0f`, `388baf2`).
- Saved the Task 3 road/environment output (PR #36, `7105836`).

**Review and merge**

- Approved 7 PRs: #6, #17, #24, #30, #31, #33, #34.
- Merged 8 PRs: #26, #29, #30, #31, #32, #33, #34, #36.

### Jana Mahmoud (`Jana-Badr`, `Jana Mahmoud`)

Jana owned vehicle decoding/cleaning and EDA Task 2.

**Vehicles**

- The vehicle decoding notebook and script are credited to Jana in the file header. PR #2
  includes Jana's initial upload `1c0a198` plus Ammar's refactor (`63b8822`, `6cee771`).
  The PR was opened by Ammar on Jana's branch, so the implementation credit is Jana's and
  the PR-opening credit is Ammar's.
- Delivered vehicle cleaning in PR #18 (commit `0816fbb`) and owns the `V-L-*` rows in
  [cleaning_log.md](cleaning_log.md). Earlier vehicle-cleaning uploads `a183c90` and
  `c08ac97` live on the unmerged `Jana_Vehicle_Cleaning` branch. PR #18 also contains
  Ammar's commits that turn the notebook into a script and fix the notebook (`b5fc668`,
  `437f21d`, `24ac7b1`, `9d62a7e`), so the delivery is shared: Jana for the
  vehicle-cleaning work and log entries, Ammar for the script/fix integration.

**EDA Task 2**

- Delivered the target and time-pattern analysis in PR #34 (`1c61b56`, "Add time-based
  EDA analysis"). Abdelrahman added the finish/review commits in the same PR
  (`3e5d9aa`, `bb72c6a`).

Jana has 5 meaningful commits across the two accounts, 2 PRs authored, and no attributed
merges or approvals.

### Abdelrhman (`abdelrhman8707`)

Abdelrhman owned the second casualty-cleaning batch and EDA Task 3.

**Casualty cleaning**

- Delivered casualty replacements for `enhanced_casualty_severity`, `car_passenger`,
  `bus_or_coach_passenger`, and `casualty_type` (PR #24, commit `061cbde`). These are the
  `CA-L-011` to `CA-L-017` rows in [cleaning_log.md](cleaning_log.md).

**EDA Task 3**

- Delivered the road-and-environment severity ranking analysis (PR #30, commit
  `e7ef320`). Abdelrahman added the review commit `92b11e0` and merged the PR; the output
  was later saved in PR #36 (`7105836`).

Abdelrhman has 2 meaningful commits and 2 PRs authored.

> The branch name and some log rows use `Abdelrhman7807`; the GitHub handle is
> `abdelrhman8707`. This is treated as one contributor and is **not** the same person as
> `abdelrahman390`.

### Sara Mahmoud (`sarahmahmoudmohamed485-lab`)

Sara owned EDA Task 4 and reviewed the vehicle-cleaning refactor.

- Delivered the vehicles-and-people EDA (PR #33, commit `cc23303`). Abdelrahman added the
  review/finish commits in the same PR (`0b27b0d`, `00a5dda`, `5a90aee`, `e30d4ba`).
- Approved PR #31 (the one-flow vehicle-cleaning refactor).

Sara has 1 meaningful commit, 1 PR authored, and 1 approval.

## Task ownership matrix

The issue author is usually the maintainer writing the task brief. The delivery owner is
the person whose PR closed the issue.

| Area | Issue | Delivery owner | Evidence |
|---|---|---|---|
| Data understanding and first exploration | #5 | Ammar | `58c76c4`, PR #6 |
| Collisions cleaning | #13 | Ammar | PR #17, `clean_collisions.py` |
| Vehicles cleaning | #14 | Jana | PR #18; one-flow refactor by Ammar PR #31 |
| Casualties cleaning | #15 | Abdelrahman; Abdelrhman | PR #10 (first batch), PR #24 (second batch) |
| Data quality and missingness (EDA Task 1) | #19 | Abdelrahman | PRs #27, #32, #35 |
| Target and time patterns (EDA Task 2) | #20 | Jana | PR #34 |
| Road and environment (EDA Task 3) | #21 | Abdelrhman; Abdelrahman | PR #30 (analysis), PR #36 (output) |
| Vehicles and people (EDA Task 4) | #22 | Sara | PR #33 |
| Aggregate and merge | #16 | Open | PR #1 merged casualties/collisions with the guide; a full three-table aggregate is still open |
| Feature engineering and leakage audit | — | Ammar | `1b0a31f`, `e867570` |
| Chronological split and preprocessing | — | Ammar | `47f3c10`, `9674ad4`, `cd394bd` |
| Baseline modelling and evaluation | — | Ammar | `41eee54`, `6d3d048`, notebook 07 |
| Hotspot analysis | #23 | Ammar | `cf6ae5a`, `eda_hotspots.ipynb`, `hotspot_cells.parquet`, `dbscan_hotspots.parquet`; persistence, DBSCAN, exposure, 9 named hotspots |
| CI, labels, issue templates | — | Ammar | PR #7 and related commits |
| README maintenance | — | Ammar; Abdelrahman | PRs #3, #4, #29 |

## Pull request ledger

| PR | Title | Author | Merged by | Area |
|---|---|---|---|---|
| [#1](https://github.com/3mortal-dev/Accident-severity-prediction/pull/1) | Casualty and collision tables merged with guide | Abdelrahman | Ammar | Data merge/decoding |
| [#2](https://github.com/3mortal-dev/Accident-severity-prediction/pull/2) | Refactor vehicle decoding logic and project structure | Ammar (Jana's branch) | Ammar | Vehicle decoding |
| [#3](https://github.com/3mortal-dev/Accident-severity-prediction/pull/3) | Add vehicle decoding script command and update structure | Ammar | Ammar | README/structure |
| [#4](https://github.com/3mortal-dev/Accident-severity-prediction/pull/4) | Remove deactivate command from README | Ammar | Ammar | README |
| [#6](https://github.com/3mortal-dev/Accident-severity-prediction/pull/6) | Explore tables | Ammar | Ammar | Exploration |
| [#7](https://github.com/3mortal-dev/Accident-severity-prediction/pull/7) | Add GitHub Actions workflow to summarize new issues | Ammar | Ammar | CI |
| [#8](https://github.com/3mortal-dev/Accident-severity-prediction/pull/8) | Update URLs for casualty and guide datasets | Abdelrahman | Ammar | Data preparation |
| [#9](https://github.com/3mortal-dev/Accident-severity-prediction/pull/9) | Update `decode_collision.py` | Abdelrahman | Ammar | Decoding |
| [#10](https://github.com/3mortal-dev/Accident-severity-prediction/pull/10) | Standardising casualty | Abdelrahman | Ammar | Cleaning |
| [#12](https://github.com/3mortal-dev/Accident-severity-prediction/pull/12) | Add old/new shape printing | Ammar | — (closed) | Tooling |
| [#17](https://github.com/3mortal-dev/Accident-severity-prediction/pull/17) | Collisions cleaning scripts and logs | Ammar | Ammar | Cleaning |
| [#18](https://github.com/3mortal-dev/Accident-severity-prediction/pull/18) | Vehicles cleaning | Jana | Ammar | Cleaning |
| [#24](https://github.com/3mortal-dev/Accident-severity-prediction/pull/24) | Standardising casualty (second batch) | Abdelrhman | Ammar | Cleaning |
| [#25](https://github.com/3mortal-dev/Accident-severity-prediction/pull/25) | Update casualty source data file | Abdelrahman | *(unattributed)* | Cleaning |
| [#26](https://github.com/3mortal-dev/Accident-severity-prediction/pull/26) | Refactor code base | Abdelrahman | Abdelrahman | Refactor |
| [#27](https://github.com/3mortal-dev/Accident-severity-prediction/pull/27) | Data quality and missingness | Abdelrahman | *(unattributed)* | EDA Task 1 |
| [#29](https://github.com/3mortal-dev/Accident-severity-prediction/pull/29) | Solve README data sources | Abdelrahman | Abdelrahman | README |
| [#30](https://github.com/3mortal-dev/Accident-severity-prediction/pull/30) | Road and environment severity ranking analysis | Abdelrhman | Abdelrahman | EDA Task 3 |
| [#31](https://github.com/3mortal-dev/Accident-severity-prediction/pull/31) | Merge first-16/last-16 vehicle cleaning into one flow | Ammar | Abdelrahman | Cleaning refactor |
| [#32](https://github.com/3mortal-dev/Accident-severity-prediction/pull/32) | Drop columns | Abdelrahman | Abdelrahman | EDA Task 1 |
| [#33](https://github.com/3mortal-dev/Accident-severity-prediction/pull/33) | Vehicles and people EDA | Sara | Abdelrahman | EDA Task 4 |
| [#34](https://github.com/3mortal-dev/Accident-severity-prediction/pull/34) | Add time-based EDA analysis | Jana | Abdelrahman | EDA Task 2 |
| [#35](https://github.com/3mortal-dev/Accident-severity-prediction/pull/35) | Task 1: Data quality and missingness | Abdelrahman | Ammar | EDA Task 1 |
| [#36](https://github.com/3mortal-dev/Accident-severity-prediction/pull/36) | Output of `eda_road_environment` saved | Abdelrahman | Abdelrahman | EDA Task 3 |

## Review activity

| Reviewer | Approvals | PRs |
|---|---:|---|
| Ammar | 10 | #1, #8, #9, #10, #18, #26, #29, #32, #35, #36 |
| Abdelrahman | 7 | #6, #17, #24, #30, #31, #33, #34 |
| Sara | 1 | #31 |

PR #31 was approved by two people (Abdelrahman and Sara), which is why the approval total
(18) exceeds the number of approved PRs (17).

## Merge activity

| Merger | Merged | PRs |
|---|---:|---|
| Ammar | 13 | #1, #2, #3, #4, #6, #7, #8, #9, #10, #17, #18, #24, #35 |
| Abdelrahman | 8 | #26, #29, #30, #31, #32, #33, #34, #36 |
| Unattributed | 2 | #25, #27 |
| Not merged | 1 | #12 (closed) |

## Issue ledger

| Issue | Title | Author | State | Closed by |
|---|---|---|---|---|
| [#5](https://github.com/3mortal-dev/Accident-severity-prediction/issues/5) | Brief summary for the three tables | Ammar | Closed | Task work |
| [#11](https://github.com/3mortal-dev/Accident-severity-prediction/issues/11) | Show old and new shapes in the scripts | Ammar | Open | — |
| [#13](https://github.com/3mortal-dev/Accident-severity-prediction/issues/13) | Clean the collisions table | Ammar | Closed | PR #17 |
| [#14](https://github.com/3mortal-dev/Accident-severity-prediction/issues/14) | Clean the vehicles table | Ammar | Closed | PR #18 |
| [#15](https://github.com/3mortal-dev/Accident-severity-prediction/issues/15) | Clean the casualties table | Ammar | Closed | PRs #10, #24 |
| [#16](https://github.com/3mortal-dev/Accident-severity-prediction/issues/16) | Aggregate and merge | Ammar | Open | — |
| [#19](https://github.com/3mortal-dev/Accident-severity-prediction/issues/19) | Task 1: Data quality and missingness | Ammar | Closed | PRs #27, #32, #35 |
| [#20](https://github.com/3mortal-dev/Accident-severity-prediction/issues/20) | Task 2: Target and time patterns | Ammar | Closed | PR #34 |
| [#21](https://github.com/3mortal-dev/Accident-severity-prediction/issues/21) | Task 3: Road and environment | Ammar | Closed | PRs #30, #36 |
| [#22](https://github.com/3mortal-dev/Accident-severity-prediction/issues/22) | Task 4: Vehicles and people | Ammar | Closed | PR #33 |
| [#23](https://github.com/3mortal-dev/Accident-severity-prediction/issues/23) | Hotspot analysis | Ammar | **Closed** | Notebook, grid, DBSCAN, exposure rates, 9 named hotspots |
| [#28](https://github.com/3mortal-dev/Accident-severity-prediction/issues/28) | Remove columns that are mostly null | Abdelrahman | Closed | PR #32 |

## Caveats and limitations

- **Commit counts are activity, not impact.** Many commits are small fixes ("."), and a
  single large commit can contain more work than ten small ones.
- **PR author is the opener, not necessarily the sole implementer.** PR #2 is the clearest
  example: Ammar opened it on Jana's branch.
- **Two PRs have no attributed merger.** GitHub returned no `mergedBy` for #25 and #27.
  They are shown as "unattributed" rather than assigned to someone.
- **Agent-session commits were excluded.** The repository contains many
  `Agent host session ...` checkpoint commits. They are not counted as meaningful
  commits, even though they represent work done with AI assistance.
- **Issue authors vs delivery owners.** Most issues were opened by the maintainer as task
  briefs. Delivery is credited through the closing PR and the branch/file evidence.
- **Identity aliases are merged per team confirmation.** The counts would change if the
  aliases were treated as separate people.
- **This is a snapshot.** New commits and PRs after 12 December 2026 are not included.

## How to update this document

1. Run the same queries described in [How contributions were measured](#how-contributions-were-measured).
2. Add the new commits, PRs, reviews, and issues to the relevant tables.
3. Update the summary counts.
4. If a PR was opened on someone else's branch, say so in the narrative.
5. Keep the snapshot date current.
