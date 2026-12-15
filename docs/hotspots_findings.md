# Hotspot Findings — Spatial Analysis of Severe Crashes (STATS19 2025)

This document summarises the hotspot analysis from
`notebooks/04_eda/eda_hotspots.ipynb`. It is a plain-language record for the
report and dashboard; the notebook is the authoritative source for methods and
numbers.

---

## Grid definition

- **Cell size**: 0.01° × 0.01° (≈ 1.1 km × 0.7 km at 52° N).
- **Source**: 101,525 collisions with valid coordinates (2 rows dropped).
- **Cells with ≥1 crash**: 36,662.
- **Cells with ≥20 crashes** (rate-reporting threshold): 437.

---

## Persistence (half-year check)

Cells with at least 10 crashes in **both** Jan–Jun and Jul–Dec: **320**.

| Metric | Spearman ρ |
|---|---:|
| Severe count | +0.353 |
| Severe rate | +0.170 |
| Total crashes | +0.629 |

- **Top-20% on severe count in both halves**: 25 cells (chance ≈ 12.8).
- **Top-20% on severe rate in both halves**: 18 cells (chance ≈ 12.8).

Interpretation: total crash volume is highly persistent (ρ = +0.63). Severe count
persistence is positive but modest (+0.35); severe rate persistence is weak
(+0.17). The hotspots are real but not deterministic — they are concentrations
of exposure that also carry a higher severe share.

---

## DBSCAN comparison

- **Parameters**: haversine distance, `eps = 300 m`, `min_samples = 10`.
- **Clusters**: 21, covering 1.3% of severe crashes (341 of 26,643).
- **Clusters with ≥20 severe crashes**: 5, totalling 138 severe crashes.
- **Adjusted Rand index vs grid cells**: 0.67.

DBSCAN chains along road corridors (which is realistic) while the grid imposes
fixed squares. We keep the grid as the reporting unit because its cells are
uniform and easier to communicate, but DBSCAN is a useful sanity check that the
same corridors appear.

---

## Nine named hotspots (survive persistence check)

| # | Area | Severe | Total | Rate | Key detail |
|---|---|---:|---:|---:|---|
| 1 | **Central Westminster** | 115 | 464 | 24.8% | Largest; volume hotspot (rate slightly below national 26.2%) |
| 2 | **Hackney** (Shoreditch, Dalston, Stoke Newington) | 47 | 198 | 23.7% | Night-time economy corridor; high weekend share (28%) |
| 3 | **Southwark** (Borough, Elephant & Castle, Walworth, Peckham) | 44 | 158 | 27.8% | Arterial-plus-junction pattern; steady across halves |
| 4 | **City of London** (Bank/Moorgate, Aldgate) | 43 | 128 | 33.6% | Highest rate; morning peak at Aldgate (unique) |
| 5 | **Kensington & Chelsea** (Earl's Court, South Kensington) | 29 | 102 | 28.4% | A3220 corridor; above-national severity |
| 6 | **Wandsworth** (Putney, Battersea) | 28 | 117 | 23.9% | Most perfectly persistent pair (14 / 14 split) |
| 7 | **Haringey** (Harringay/Green Lanes, West Green) | 26 | 115 | 22.6% | Persistent in count, unremarkable severity |
| 8 | **Hammersmith & Fulham** (Hammersmith Broadway) | 16 | 56 | 28.6% | Single cell on gyratory; small numbers |
| 9 | **Liverpool city centre** | 16 | 58 | 27.6% | Only non-London survivor; weekend/night economy signature |

---

## Exposure-adjusted rates (DfT 2025 local-authority traffic)

| Authority | Severe crashes | Vehicle-km (bn) | Severe / bn vehicle-km |
|---|---:|---:|---:|
| City of London | 66 | 0.071 | **926** |
| Westminster | 255 | 0.456 | **559** |
| Hackney | 135 | 0.273 | **494** |
| Southwark | 204 | 0.434 | **470** |
| Islington | 96 | 0.225 | **427** |
| Lambeth | 187 | 0.448 | **417** |
| Kensington and Chelsea | 127 | 0.306 | **415** |
| Camden | 108 | 0.275 | **393** |
| Hammersmith and Fulham | 109 | 0.301 | **362** |
| Haringey | 110 | 0.326 | **338** |

**GB average**: 77 severe per billion vehicle-km.

- **Log-log elasticity** (severe ~ vehicle-km): **0.74**. Twice the traffic brings
  about 1.7× the severe crashes.
- **Raw-count vs exposure-adjusted rank correlation**: +0.44.
- **Force-standardised reranking** (SMR) leaves top 12 unchanged (ρ = 0.91).

### Caveats

1. Vehicle-km measures **motor traffic only**. Central London's excess is largely
   pedestrian and cyclist exposure, which vehicle-km cannot express. Because pedestrian
   and cyclist crashes are counted in the numerator but walking and cycling distance is
   not in the denominator, the per-vehicle-km rate is **inflated** — an overstatement,
   not a floor.
2. The denominator is a **modelled authority-level estimate**; it cannot be pushed
   to the 0.01° grid because AADF count points cover the major network only
   (all 4,393 minor-road points lack link lengths).
3. Severity coding differs by police force (18% to 47% severe). The
   force-standardised reranking confirms the London result is not a coding artefact.
4. 2025 DfT traffic figures are estimates; STATS19 2025 is provisional.

---

## Urban vs rural

| Type | Crashes | Severe | Rate |
|---|---:|---:|---:|
| Rural | 34,373 | 10,614 | **30.9%** |
| Urban | 67,148 | 16,028 | **23.9%** |

Rural severe rate is higher due to speed limits (60 mph: 36.7%) and darkness
(night: 37.1% vs 28.5% urban).

---

## Artefacts produced

| File | Description | Committed |
|---|---|---|
| `data/processed/hotspot_cells.parquet` | 36,662 cells with counts, rates, persistence, DBSCAN label | No (gitignored) |
| `data/processed/dbscan_hotspots.parquet` | 21 DBSCAN clusters with metadata | No (gitignored) |
| `data/processed/maps/*.html` | Folium heatmap, choropleths, marker maps | No (gitignored) |
| `notebooks/04_eda/eda_hotspots.ipynb` | Full analysis, reproducible | **Yes** |

The notebook downloads the DfT local-authority traffic CSV and the ONS Local
Authority District boundary GeoJSON to `data/raw/external/` on first run and
caches them. These external files are not committed.

---

## Traceability

- **Notebook**: `notebooks/04_eda/eda_hotspots.ipynb`
- **Issue**: #23
- **Commits**: `cf6ae5a` (first implementation), plus follow-up commits for
  persistence, DBSCAN, exposure, and maps.
- **Owner**: Ammar