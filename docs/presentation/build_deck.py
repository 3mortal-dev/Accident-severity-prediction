"""Build the Accident Severity Prediction presentation as a .pptx file.

Charts are produced by make_charts.py first. This script lays them out with
titles, minimal text, speaker notes, and two appendix slides.

Usage (from the repo root):
    .venv/bin/python docs/presentation/make_charts.py
    .venv/bin/python docs/presentation/build_deck.py
"""
from pathlib import Path
import json

from PIL import Image
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

HERE = Path(__file__).resolve().parent
ASSETS = HERE / "assets"
OUT = HERE / "Accident_Severity_Prediction.pptx"

# ---------------------------------------------------------------- palette
NAVY = RGBColor(0x0F, 0x2A, 0x44)
TEAL = RGBColor(0x1F, 0x9E, 0x8F)
AMBER = RGBColor(0xE8, 0xA3, 0x3D)
RED = RGBColor(0xC8, 0x55, 0x3D)
GRAY = RGBColor(0x5B, 0x67, 0x70)
LIGHT = RGBColor(0xE9, 0xEE, 0xF2)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
PALE_TEAL = RGBColor(0xE4, 0xF2, 0xF0)
PALE_AMBER = RGBColor(0xFB, 0xF0, 0xDF)

FONT = "Calibri"
SW, SH = 13.333, 7.5

numbers = json.loads((ASSETS / "appendix_numbers.json").read_text())

prs = Presentation()
prs.slide_width = Inches(SW)
prs.slide_height = Inches(SH)
BLANK = prs.slide_layouts[6]


# ---------------------------------------------------------------- helpers
def add_slide():
    return prs.slides.add_slide(BLANK)


def rect(slide, x, y, w, h, fill, line=None, shape=MSO_SHAPE.RECTANGLE, radius=None):
    shp = slide.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    shp.fill.solid()
    shp.fill.fore_color.rgb = fill
    if line is None:
        shp.line.fill.background()
    else:
        shp.line.color.rgb = line
        shp.line.width = Pt(1)
    shp.shadow.inherit = False
    if radius is not None and shape == MSO_SHAPE.ROUNDED_RECTANGLE:
        shp.adjustments[0] = radius
    return shp


def text(slide, x, y, w, h, value, size=18, bold=False, color=NAVY,
         align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, italic=False, spacing=1.0):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = anchor
    p = tf.paragraphs[0]
    p.alignment = align
    p.line_spacing = spacing
    run = p.add_run()
    run.text = value
    f = run.font
    f.name = FONT
    f.size = Pt(size)
    f.bold = bold
    f.italic = italic
    f.color.rgb = color
    return box


def bullets(slide, x, y, w, h, items, size=18, space_after=10, bullet_color=TEAL,
            body_color=NAVY, spacing=1.08):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(space_after)
        p.line_spacing = spacing
        r1 = p.add_run()
        r1.text = "•  "
        r1.font.name = FONT
        r1.font.size = Pt(size)
        r1.font.bold = True
        r1.font.color.rgb = bullet_color
        r2 = p.add_run()
        r2.text = item
        r2.font.name = FONT
        r2.font.size = Pt(size)
        r2.font.color.rgb = body_color
    return box


def header(slide, kicker, title, number=None):
    rect(slide, 0.55, 0.50, 0.07, 1.12, TEAL)
    text(slide, 0.80, 0.42, 11.9, 0.30, kicker.upper(), size=12, bold=True, color=TEAL)
    text(slide, 0.80, 0.72, 11.9, 0.95, title, size=30, bold=True, color=NAVY)
    # Use the actual slide position so inserted slides never break the numbering.
    footer(slide, len(prs.slides))


def footer(slide, number):
    rect(slide, 0.70, 7.06, 11.93, 0.012, LIGHT)
    text(slide, 0.70, 7.13, 8.0, 0.22,
         "Accident Severity Prediction  ·  UK STATS19 2025", size=9, color=GRAY)
    text(slide, 11.2, 7.13, 1.43, 0.22, str(number), size=9, color=GRAY,
         align=PP_ALIGN.RIGHT)


def image(slide, name, x, y, max_w, max_h, caption=None):
    path = ASSETS / name
    iw, ih = Image.open(path).size
    scale = min(max_w / iw, max_h / ih)
    w, h = iw * scale, ih * scale
    px = x + (max_w - w) / 2
    py = y + (max_h - h) / 2
    slide.shapes.add_picture(str(path), Inches(px), Inches(py), Inches(w), Inches(h))
    if caption:
        text(slide, x, y + max_h + 0.05, max_w, 0.28, caption, size=11,
             color=GRAY, align=PP_ALIGN.CENTER, italic=True)
    return px, py, w, h


def card(slide, x, y, w, h, heading, items, accent=TEAL, fill=LIGHT, size=15):
    rect(slide, x, y, w, h, fill, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.06)
    rect(slide, x, y, 0.06, h, accent)
    text(slide, x + 0.28, y + 0.18, w - 0.5, 0.35, heading, size=17, bold=True, color=accent)
    bullets(slide, x + 0.28, y + 0.62, w - 0.5, h - 0.75, items, size=size,
            space_after=6, bullet_color=accent)


def kpi(slide, x, y, w, h, value, label, accent=TEAL):
    rect(slide, x, y, w, h, LIGHT, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.10)
    text(slide, x + 0.18, y + 0.10, w - 0.36, h * 0.52, value, size=26, bold=True,
         color=accent, anchor=MSO_ANCHOR.MIDDLE)
    text(slide, x + 0.18, y + h * 0.56, w - 0.36, h * 0.36, label, size=10,
         color=GRAY, anchor=MSO_ANCHOR.MIDDLE)


def table(slide, data, x, y, w, col_fractions, row_h=0.42, header_row=True,
          font_size=12.5, header_fill=NAVY):
    rows, cols = len(data), len(data[0])
    shape = slide.shapes.add_table(rows, cols, Inches(x), Inches(y), Inches(w),
                                   Inches(row_h * rows))
    tbl = shape.table
    tbl.first_row = header_row
    for j, frac in enumerate(col_fractions):
        tbl.columns[j].width = Inches(w * frac)
    for i, row in enumerate(data):
        tbl.rows[i].height = Inches(row_h)
        for j, value in enumerate(row):
            cell = tbl.cell(i, j)
            cell.margin_left = Inches(0.10)
            cell.margin_right = Inches(0.06)
            cell.margin_top = Inches(0.02)
            cell.margin_bottom = Inches(0.02)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.fill.solid()
            if i == 0 and header_row:
                cell.fill.fore_color.rgb = header_fill
            else:
                cell.fill.fore_color.rgb = WHITE if i % 2 else LIGHT
            tf = cell.text_frame
            tf.word_wrap = True
            p = tf.paragraphs[0]
            p.text = ""
            run = p.add_run()
            run.text = str(value)
            run.font.name = FONT
            run.font.size = Pt(font_size)
            run.font.bold = bool(i == 0 and header_row)
            run.font.color.rgb = WHITE if (i == 0 and header_row) else NAVY
    return tbl


def notes(slide, value):
    slide.notes_slide.notes_text_frame.text = value.strip()


def pct(v):
    return f"{v * 100:.0f}%"


# ---------------------------------------------------------------- 1. title
s = add_slide()
rect(s, 0, 0, SW, SH, NAVY)
rect(s, 0, 0, 0.16, SH, TEAL)
rect(s, 0.85, 1.62, 1.5, 0.06, AMBER)
text(s, 0.85, 1.85, 11.4, 1.5,
     "Accident Severity\nPrediction", size=46, bold=True, color=WHITE, spacing=0.95)
text(s, 0.85, 3.55, 10.8, 0.9,
     "Ranking severe collisions from UK STATS19 2025 data",
     size=21, color=TEAL)
text(s, 0.85, 4.45, 11.4, 0.62,
     "Ammar (@3mortal)  ·  Abdelrahman Walid Elmarsafawy (@abdelrahman390)\n"
     "Jana Mahmoud (@Jana-Badr)  ·  Abdelrhman (@abdelrhman8707)  ·  Sara Mahmoud (@sarahmahmoudmohamed485-lab)",
     size=10.5, color=RGBColor(0xC9, 0xD4, 0xDE), spacing=1.15)
text(s, 0.85, 5.15, 10.8, 0.4, "Graduation project  ·  December 2026",
     size=13, color=RGBColor(0x9F, 0xB0, 0xBF))

chips = [("101,525", "collisions"), ("31", "features"), ("1.57×", "lift over base rate")]
cx = 0.85
for value, label in chips:
    rect(s, cx, 5.95, 2.55, 0.78, RGBColor(0x16, 0x3A, 0x5C),
         shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.12)
    text(s, cx + 0.20, 6.03, 1.1, 0.6, value, size=20, bold=True, color=AMBER,
         anchor=MSO_ANCHOR.MIDDLE)
    text(s, cx + 1.30, 6.03, 1.15, 0.6, label, size=10, color=WHITE,
         anchor=MSO_ANCHOR.MIDDLE)
    cx += 2.75
notes(s, """
Open with the one-sentence pitch: we built a model that ranks collisions by the
probability that they are fatal or serious, using only information available when
the collision is reported. Emphasise that this is a risk ranker, not a real-time
crash predictor. Keep the title slide brief — about 20 seconds.
""")

# ---------------------------------------------------------------- 2. problem
s = add_slide()
header(s, "The problem", "Severe crashes are rare. That is the problem.", 2)
text(s, 0.82, 2.05, 4.15, 1.95, "26.2%", size=78, bold=True, color=TEAL,
     anchor=MSO_ANCHOR.MIDDLE)
text(s, 0.90, 4.18, 4.05, 0.9, "of collisions are\nfatal or serious", size=18,
     color=NAVY, spacing=1.05)
bullets(s, 4.75, 2.05, 7.7, 4.4, [
    "26,644 of 101,525 collisions are severe — 74% are only slight.",
    "Predicting “slight” every time already scores 73.8% accuracy.",
    "Road-safety teams cannot investigate everything, so they need a ranked shortlist.",
    "Accuracy rewards the wrong behaviour. Ranking quality is what matters.",
], size=18, space_after=14)
notes(s, """
The hook: severe collisions are the minority. If we optimise for accuracy, the model
quickly learns to say “slight” and looks good while missing the crashes that matter.
That framing drives the rest of the deck. Say the 26.2% figure once, clearly.
""")

# ---------------------------------------------------------------- 3. what we built
s = add_slide()
header(s, "Scope", "What we built — and what we did not", 3)
card(s, 0.75, 1.95, 5.85, 4.55, "What it is", [
    "A severe-collision risk ranker",
    "Trained on 2025 STATS19 data",
    "Scores an already-reported collision",
    "Uses report-time road, time, and vehicle features",
    "Evaluated on a chronological holdout",
    "Shipped as a Streamlit decision-support demo",
], accent=TEAL, fill=PALE_TEAL, size=14)
card(s, 6.85, 1.95, 5.85, 4.55, "What it is not", [
    "Real-time crash prediction",
    "A causal model",
    "A casualty-level model",
    "Not yet deployed to production",
], accent=GRAY, fill=LIGHT, size=14)
notes(s, """
Draw the boundary clearly. The model scores a collision that has already happened,
from features known at report time. It does not forecast where a crash will occur,
and it does not claim that changing a feature would change severity. This slide
prevents the most common misunderstanding in Q&A.
""")

# ---------------------------------------------------------------- 4. data
s = add_slide()
header(s, "Data", "Three linked tables, one code guide", 4)
table(s, [
    ["Table", "Rows", "Grain", "Role"],
    ["Collisions", "101,525", "One per collision", "Target + road features"],
    ["Vehicles", "183,948", "One per vehicle", "Aggregated to collision flags"],
    ["Casualties", "127,883", "One per casualty", "Excluded — leaks the outcome"],
    ["Code guide", "—", "One per field/code", "Decodes numeric codes"],
], 0.80, 2.05, 11.75, [0.17, 0.14, 0.24, 0.45], row_h=0.62, font_size=14)
text(s, 0.82, 5.55, 11.6, 0.6,
     "All 2025. Joined on collision_index. Raw files are downloaded by the scripts in src/01_data_preparation/.",
     size=12, color=GRAY, italic=True)
text(s, 0.82, 6.10, 11.6, 0.5,
     "Casualties describe the outcome of the crash, so they are used for EDA only — never for modelling.",
     size=13, color=NAVY)
notes(s, """
Keep this factual. Three tables plus a code guide, all for 2025. The key design
decision is already visible: the casualties table is excluded from modelling because
it describes outcomes. Vehicles are aggregated to one row per collision.
""")

# ---------------------------------------------------------------- 5. imbalance
s = add_slide()
header(s, "Target", "The class imbalance that drives every decision", 5)
image(s, "class_balance.png", 0.75, 1.85, 11.85, 3.35)
rect(s, 0.85, 5.55, 11.65, 0.95, PALE_AMBER,
     shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.12)
text(s, 1.10, 5.68, 11.15, 0.7,
     "Severe = fatal + serious: 1,453 fatal, 25,191 serious, 74,881 slight.",
     size=17, bold=True, color=NAVY, anchor=MSO_ANCHOR.MIDDLE)
text(s, 0.90, 6.62, 11.5, 0.3,
     "Predicting “slight” for every collision would already score 73.8% accuracy.",
     size=12, color=GRAY, italic=True)
notes(s, """
This is the slide that sets up the accuracy paradox. The bar is deliberately simple:
three quarters of the data is the negative class. Pause on the 74.3% statement. The
audience should feel that accuracy is a trap before they see any model result.
""")

# ---------------------------------------------------------------- 6. pipeline
s = add_slide()
header(s, "Method", "From raw files to a tested model", 6)
image(s, "pipeline.png", 0.75, 1.95, 11.85, 2.85)
bullets(s, 0.90, 5.15, 11.6, 1.5, [
    "Cleaning fixes fake nulls and builds the target; no imputation or scaling before the split.",
    "Decoding adds readable labels; feature engineering turns them into 31 model inputs.",
], size=16, space_after=8)
notes(s, """
Walk left to right, not through every script. The point is that this is a pipeline,
not a single notebook: data preparation, cleaning, decoding, EDA, feature engineering,
the chronological split, and only then the model. Stress that preprocessing happens
after the split to avoid leakage.
""")

# ---------------------------------------------------------------- 7. cleaning
s = add_slide()
header(s, "Cleaning", "Fix what is always wrong — and log it", 7)
bullets(s, 0.85, 2.00, 7.1, 4.3, [
    "Fake nulls → NaN using the 2025 code guide (-1 and per-column unknown codes).",
    "Rebuilt every _label column so codes and labels agree.",
    "Parsed date + time into one datetime; built the binary severe target.",
    "Verified keys and row counts; no imputation, scaling, or resampling.",
    "Every replacement logged with counts, owner, and PR reference.",
], size=16.5, space_after=12)
table(s, [
    ["Table", "Rows kept"],
    ["Collisions", "101,525"],
    ["Vehicles", "183,948"],
    ["Casualties", "127,883"],
], 8.35, 2.15, 4.35, [0.60, 0.40], row_h=0.58, font_size=14)
notes(s, """
The cleaning policy is intentionally narrow: fix values that are always wrong, and
leave judgement calls to EDA. Every change is logged. The row-count table shows that
cleaning did not silently add or drop rows. If asked, mention that the vehicles
script is the strictest: it validates every code against the guide before changing it.
""")

# ---------------------------------------------------------------- 8. EDA
s = add_slide()
header(s, "Exploratory analysis", "Four questions before modelling", 8)
card(s, 0.75, 1.90, 5.80, 2.15, "1 · Data quality", [
    "Missingness is structural, not random.",
    "Dropped 100%-null and historic fields.",
], accent=NAVY, fill=LIGHT, size=13.5)
card(s, 6.75, 1.90, 5.80, 2.15, "2 · Target & time", [
    "26.2% severe; stable across 2025.",
    "A chronological split is safe.",
], accent=TEAL, fill=PALE_TEAL, size=13.5)
card(s, 0.75, 4.25, 5.80, 2.15, "3 · Road & environment", [
    "Ranked categories by severe rate.",
    "Road class, speed, light, surface.",
], accent=AMBER, fill=PALE_AMBER, size=13.5)
card(s, 6.75, 4.25, 5.80, 2.15, "4 · Vehicles & people", [
    "Vehicle-presence flags for the model.",
    "Casualty table analysed, not modelled.",
], accent=GRAY, fill=LIGHT, size=13.5)
notes(s, """
Summarise, do not present four more decks. Task 1 found that most missingness is
structural; Task 2 confirmed the target rate is stable and motivated the split;
Task 3 ranked road and environment categories by severe rate; Task 4 studied vehicles
and people but kept the casualty table out of the model. Each task had an owner and a PR.
""")

# ---------------------------------------------------------------- 9. hotspots
s = add_slide()
header(s, "Spatial analysis", "Nine named hotspots survive the persistence check", 9)
image(s, "hotspot_named.png", 0.42, 1.72, 6.15, 4.35,
      caption="Nine named areas; 25 grid cells pass the persistence check.")
image(s, "hotspot_persistence.png", 6.78, 1.72, 6.15, 4.35,
      caption="Each dot is a 0.01° cell with ≥10 crashes in each half-year.")
rect(s, 0.75, 6.30, 11.85, 0.58, PALE_TEAL,
     shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.14)
text(s, 0.98, 6.38, 11.4, 0.42,
     "DBSCAN (300 m) finds 21 clusters; its five largest hold 138 severe crashes and agree with the grid (ARI 0.67).",
     size=12, bold=True, color=NAVY, anchor=MSO_ANCHOR.MIDDLE)
notes(s, """
Two results in one slide. Left: nine named hotspots selected from the half-year
persistence check, with counts and rates. Right: the proof. Each dot is a grid cell with at
least ten crashes in each half; 25 cells are top-20% on severe count in both halves and the
amber dots show them. Spearman
is +0.35 for severe count and +0.63 for total crashes — real but not deterministic. DBSCAN
at 300 m agrees with the grid (adjusted Rand index 0.67) but chains along corridors, so we
keep the grid as the reporting unit. Note that Central Westminster is a volume hotspot:
its severe rate is 24.8%, slightly below the national 26.2%.
""")

# ---------------------------------------------------------------- 10. exposure
s = add_slide()
header(s, "Exposure", "Counts map traffic. Rates map risk.", 10)
image(s, "hotspot_exposure.png", 0.42, 1.78, 6.55, 4.55,
      caption="DfT 2025 local-authority traffic; GB average 77 per bn vehicle-km.")
card(s, 7.20, 1.85, 5.55, 4.35, "Two different questions", [
    "Where do severe crashes happen? Kent 839, Lancashire 720, Essex 714 — each carries 8–10 bn vehicle-km.",
    "Where is a vehicle-km most likely to end in a severe crash? City of London 926, Westminster 559, Hackney 494.",
    "Twice the traffic brings about 1.7× the severe crashes (log-log elasticity 0.74).",
    "Reranking by force-standardised severity leaves the top 12 unchanged (ρ = 0.91).",
], accent=AMBER, fill=PALE_AMBER, size=11.5)
text(s, 0.78, 6.42, 11.8, 0.55,
     "Caveat: vehicle-km counts motor traffic only. Pedestrian and cyclist crashes are in the "
     "numerator, but walking and cycling distance is not in the denominator — so central "
     "London's rate is inflated, an overstatement rather than a floor.",
     size=10.5, color=GRAY, italic=True, spacing=1.05)
notes(s, """
This is the slide that stops the audience reading raw counts as risk. Kent, Lancashire and
Essex top the severe-crash count because they carry huge traffic volumes. Once you divide by
vehicle-km, the order inverts: the City of London is 926 per billion against a GB average of
77. The elasticity is 0.74, so exposure matters but does not explain everything. The
force-standardised check (rho 0.91) rules out the idea that London just codes severity more
harshly. Be explicit about the limitation: vehicle-km misses pedestrian and cyclist exposure,
so the central London rate is inflated, not conservative.
""")

# ---------------------------------------------------------------- 11. leakage
s = add_slide()
header(s, "Leakage control", "We removed anything the future knows", 11)
table(s, [
    ["Category", "Examples", "Why removed"],
    ["Target relatives", "collision_severity, enhanced_severity_collision",
     "Derived from the outcome"],
    ["Post-crash fields", "number_of_casualties, police attendance, casualties table",
     "Known only after the crash"],
    ["Duplicates", "all _label columns, *_historic fields", "Redundant"],
    ["Identifiers", "collision_index, LSOA, police_force",
     "No generalisation / regional shortcut"],
], 0.75, 1.95, 11.85, [0.20, 0.47, 0.33], row_h=0.72, font_size=13)
rect(s, 0.85, 5.75, 11.65, 0.80, PALE_TEAL,
     shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.12)
text(s, 1.10, 5.86, 11.15, 0.58,
     "A strict guard raises an error if an unregistered feature reaches the preprocessor.",
     size=15, bold=True, color=NAVY, anchor=MSO_ANCHOR.MIDDLE)
notes(s, """
This is the slide that earns technical credibility. Leakage is the easiest way to get
a beautiful but useless model. We removed target relatives, post-crash fields, label
duplicates, and high-cardinality identifiers. The strict guard is important: a silent
drop previously hid a leaked column, so now the pipeline fails loudly.
""")

# ---------------------------------------------------------------- 10. features
s = add_slide()
header(s, "Features", "31 features, all known at report time", 12)
image(s, "feature_groups.png", 0.55, 1.80, 5.9, 4.7)
bullets(s, 6.55, 1.95, 6.1, 4.4, [
    "6 numeric: latitude, longitude, speed limit, hour, vehicle counts.",
    "13 boolean: night, rush hour, dark, high speed, vehicle-type flags.",
    "12 categorical: road class, junction, light, weather, surface, rurality.",
    "Dropped junction_control and special_conditions_at_site; kept veh_count.",
    "sin/cos hour features were tested - the gain was negligible, so they are off.",
], size=14.5, space_after=10)
notes(s, """
Do not read all 31 names. Group them and give one example per group. The 31-feature
set is the one selected during Optuna tuning; it drops junction_control and
special_conditions_at_site and keeps veh_count. The sin/cos point is a nice detail if
the committee asks about feature engineering: we tried the textbook cyclical encoding
on the baseline split and it changed PR-AUC only in the fourth decimal, so we kept the
simpler representation.
""")

# ---------------------------------------------------------------- 11. validation design
s = add_slide()
header(s, "Validation design", "5 blocked-month folds, then a held-out test", 13)
image(s, "split_timeline.png", 0.65, 1.70, 12.05, 3.75)
bullets(s, 0.90, 5.65, 11.6, 1.3, [
    "Blocked-month CV over Jan–Oct: 5 folds, each validates on a 2-month block and trains on the other 8 months.",
    "Final pipeline refits on Jan–Oct; Nov–Dec (17,593 rows) is touched once for the final test.",
], size=14.5, space_after=8)
notes(s, """
Explain the validation design: five folds over Jan-Oct, each holding out a different
two-month block, so every month is validated once while the preprocessor is refit per
fold. This gives a distribution across folds rather than one tiny validation window.
The Nov-Dec months are never used for CV or tuning; they are used exactly once after
the threshold is selected by F2 on the out-of-fold predictions. Time order matters
because near-duplicate road segments and adjacent periods would otherwise inflate scores.
""")

# ---------------------------------------------------------------- 12. models
s = add_slide()
header(s, "Models", "Optuna tuning across 5 CV folds", 14)
image(s, "model_comparison.png", 0.65, 1.75, 12.0, 4.35)
bullets(s, 0.90, 6.20, 11.6, 0.7, [
    "XGBoost Trial 24: 31 features, mean CV PR-AUC 0.441 (ROC-AUC 0.688); threshold chosen by F2 on out-of-fold predictions.",
], size=13.5, space_after=4)
notes(s, """
Hyperparameters were searched with Optuna using the same blocked-month CV setup;
Trial 24 won with a mean PR-AUC of 0.4412 on the Kaggle GPU run. The chart shows the
per-fold PR-AUC values from the local CPU retrain (mean 0.4398, with the notebook mean
as the dashed line). The final model keeps 31 features and selects its operating
threshold by F2 on the out-of-fold predictions, not by validation accuracy.
""")

# ---------------------------------------------------------------- 13. results
s = add_slide()
header(s, "Results", "Held-out test: real but modest signal", 15)
image(s, "pr_curve.png", 0.55, 1.80, 6.95, 4.75)
cards = [
    ("0.403", "PR-AUC (base 0.257)", TEAL),
    ("0.667", "ROC-AUC", NAVY),
    ("1.57×", "lift over base rate", AMBER),
    ("93.8%", "recall at t = 0.099", TEAL),
    ("29.0%", "precision at t = 0.099", GRAY),
]
cy = 1.90
for value, label, colour in cards:
    kpi(s, 7.85, cy, 4.65, 0.86, value, label, accent=colour)
    cy += 0.94
text(s, 7.85, 6.62, 4.7, 0.3,
     "Test: Nov–Dec 2025 · 17,593 collisions", size=10, color=GRAY, italic=True)
notes(s, """
Lead with the ranking numbers, not accuracy. PR-AUC 0.403 against a base rate of
0.257 is a 1.57-times lift; ROC-AUC is 0.667. At the F2-selected threshold the model
catches 94% of severe collisions with 29% precision. Say "modest but real" - do not
oversell a 0.40 PR-AUC.
""")

# ---------------------------------------------------------------- 13b. what the model learned
s = add_slide()
header(s, "Model interpretation", "What the model learned", 0)
image(s, "feature_importance.png", 0.45, 1.68, 7.35, 4.72,
      caption="Permutation importance · 8,000 validation rows, 5 repeats · PR-AUC drop when shuffled.")
card(s, 8.02, 1.82, 4.75, 4.42, "What drives the score", [
    "Motorcycle involvement is the strongest signal: shuffling it costs 0.078 PR-AUC.",
    "More vehicles and pedal cycles follow — crash scale matters.",
    "Location, junction, and speed add signal, but less than vehicle type.",
    "Association, not causation: these flags describe the collision, not its cause.",
], accent=AMBER, fill=PALE_AMBER, size=12.5)
notes(s, """
This is the “what did it learn?” slide. The top three features are all vehicle-presence
flags: motorcycle, number of vehicles, and pedal cycle. That is a road-safety story, not a
black box: motorcycle and cycle involvement are strong severity markers, and multi-vehicle
crashes are more severe on average. Location, junction detail, and speed limit matter, but
less. Stress the caveat: permutation importance is association, not causation, and it is
measured on validation PR-AUC.
""")

# ---------------------------------------------------------------- 14. accuracy paradox
s = add_slide()
header(s, "The accuracy paradox", "Why the model reports 39%, not 74%", 16)
image(s, "threshold_tradeoff.png", 0.60, 1.75, 12.1, 3.55)
rect(s, 0.85, 5.45, 11.65, 0.78, PALE_AMBER,
     shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.12)
text(s, 1.10, 5.55, 11.15, 0.58,
     "Accuracy rewards predicting “slight”. Recall rewards finding severe crashes.",
     size=16, bold=True, color=NAVY, anchor=MSO_ANCHOR.MIDDLE)
bullets(s, 0.90, 6.35, 11.6, 0.6, [
    "At t = 0.099 the model flags 83% of collisions and catches 94% of severe ones; at t = 0.50 recall falls to 2.6%.",
], size=12.5, space_after=2)
notes(s, """
This is the most important slide. The threshold was chosen on out-of-fold predictions
to maximise F2, which gives t about 0.099. That flags 83% of collisions and catches
94% of severe ones, but accuracy drops to 39%, below the 74% majority baseline. That is
deliberate: the threshold trades accuracy for recall. At t = 0.50 accuracy looks
respectable again, but recall collapses to under 3%. Never present 39% as a failure.
""")

# ---------------------------------------------------------------- 15. operating point
s = add_slide()
header(s, "Operating point", "The threshold is a decision, not a property", 17)
image(s, "confusion_matrix.png", 0.55, 1.85, 5.0, 4.5)
rows = [["t", "Flagged", "Precision", "Recall", "Accuracy"]]
for row in numbers["threshold_table"]:
    rows.append([
        f"{row['t']:.2f}", pct(row["flagged"]), pct(row["precision"]),
        pct(row["recall"]), pct(row["accuracy"]),
    ])
table(s, rows, 5.95, 1.85, 6.55, [0.14, 0.18, 0.22, 0.20, 0.26], row_h=0.43, font_size=12.5)
text(s, 5.95, 5.55, 6.55, 0.85,
     "Choose high recall for triage; choose high precision for enforcement. There is no single best threshold.",
     size=12.5, color=GRAY, italic=True)
notes(s, """
Use the table to show that the model is not stuck at one operating point. At 0.10 it
catches 94% of severe collisions but flags 83% of all rows. At 0.30 it flags 12% and
catches 23%. At 0.50 it flags 1% and catches 3%. The right choice depends on the cost
of a missed severe crash versus the cost of a false alarm. The confusion matrix is at
the F2-selected threshold (0.099).
""")

# ---------------------------------------------------------------- 16. decision-support app
s = add_slide()
header(s, "Decision support", "A working Streamlit demo", 0)
image(s, "app_screenshot.png", 0.45, 1.65, 7.55, 4.75)
card(s, 8.20, 1.80, 4.55, 4.55, "What it does", [
    "Risk checker: one collision → probability and threshold decision.",
    "Batch scoring: CSV upload → scored table, map, and download.",
    "Performance and insights: live PR/ROC curves and 2025 severity patterns.",
    "Reuses the same preprocessing and saved pipeline.",
], accent=TEAL, fill=PALE_TEAL, size=11.5)
text(s, 0.78, 6.55, 11.8, 0.3,
     "Local decision-support demo · not a production deployment",
     size=10, color=GRAY, italic=True)
notes(s, """
This is the shipped artefact, not a mock-up. The app has four pages: a single-record risk
checker, batch CSV scoring with a downloadable result table and map, live model-performance
curves, and 2025 data insights. It imports the same preprocessing module and saved pipeline
as the notebook, so there is no duplicate scoring logic. Be clear that it is a local
decision-support demo, not a production deployment.
""")

# ---------------------------------------------------------------- 17. contributions
s = add_slide()
header(s, "Team", "Every area had an owner", 0)
table(s, [
    ["Contributor", "Primary ownership", "Evidence"],
    ["Ammar", "Data preparation, cleaning infrastructure, features, split/preprocess, modelling, docs",
     "Repo owner and maintainer; modelling notebook; CI"],
    ["Abdelrahman Walid Elmarsafawy", "Merging/decoding, casualty cleaning, EDA Task 1",
     "PRs #1, #8–#10, #27, #32, #35; reviewer/merger"],
    ["Jana Mahmoud", "Vehicle decoding/cleaning, EDA Task 2",
     "PRs #2, #18, #34"],
    ["Abdelrhman", "Casualty cleaning (batch 2), EDA Task 3",
     "PRs #24, #30, #36"],
    ["Sara Mahmoud", "EDA Task 4, vehicle-cleaning review",
     "PR #33; review of PR #31"],
], 0.75, 1.78, 11.85, [0.23, 0.47, 0.30], row_h=0.72, font_size=11.5)
text(s, 0.80, 6.35, 11.7, 0.5,
     "5 contributors · 102 meaningful commits · 24 pull requests (23 merged) · 12 issues. "
     "Full evidence: docs/contributions.md.",
     size=11, color=GRAY, italic=True)
notes(s, """
Keep this brief — one slide, not a credits reel. The point is coverage: every part of
the pipeline had an owner, and the work went through pull requests and review. The table
shows ownership and evidence, not a commit scoreboard. The full evidence-based breakdown
is in docs/contributions.md if the committee wants it.
""")

# ---------------------------------------------------------------- 17. limitations
s = add_slide()
header(s, "Honest assessment", "Limitations and what we would do next", 19)
card(s, 0.75, 1.90, 5.85, 4.55, "Limitations", [
    "Single year of data; one two-month held-out test window.",
    "Probabilities are ranks, not calibrated risks.",
    "Static report-time features only.",
    "Seasonal drift: Nov–Dec is darker and wetter than Jan–Aug training (52% vs 22% dark; 28% vs 10% adverse weather).",
    "Hotspot analysis is partial.",
    "No causal claims: importance is association.",
], accent=RED, fill=RGBColor(0xF7, 0xE9, 0xE7), size=13.5)
card(s, 6.85, 1.90, 5.85, 4.55, "Next steps", [
    "Probability calibration (isotonic or Platt).",
    "Publish the hotspot maps and notebook outputs.",
    "Deploy and harden the Streamlit app.",
    "Wire the new tests into CI.",
    "A reproducible training command, not only a notebook.",
], accent=TEAL, fill=PALE_TEAL, size=13.5)
notes(s, """
Honesty scores points. Say plainly that this is one holdout, not cross-validation;
that the probabilities rank rows but are not calibrated risks; and that the hotspot work
is not finished. The seasonal-drift point is concrete: 52% of test collisions are in dark
conditions versus 22% in training, and 28% have adverse weather versus 10%. That is a
large shift and helps explain why PR-AUC falls from 0.429 to 0.402. Then give a concrete,
prioritised next-step list. Do not apologise for the result — frame it as the next milestone.
""")

# ---------------------------------------------------------------- 20. takeaway
s = add_slide()
header(s, "Close", "A modest, honest ranker", 20)
rect(s, 0, 0, SW, SH, NAVY)
rect(s, 0, 0, 0.16, SH, TEAL)
text(s, 0.85, 1.30, 11.6, 0.4, "TAKEAWAY", size=13, bold=True, color=TEAL)
text(s, 0.85, 1.85, 11.6, 2.4,
     "A modest, honest ranker:\n1.57× lift over the base rate,\n94% recall at a deliberate operating point.",
     size=32, bold=True, color=WHITE, spacing=1.08)
rect(s, 0.85, 4.65, 1.5, 0.06, AMBER)
text(s, 0.85, 4.95, 11.6, 0.45,
     "github.com/3mortal-dev/Accident-severity-prediction",
     size=16, color=RGBColor(0xC9, 0xD4, 0xDE))
text(s, 0.85, 5.85, 11.6, 0.8, "Thank you — questions?", size=26, bold=True, color=TEAL)
notes(s, """
End on the honest claim: a 1.57-times lift over the base rate and 94% recall at a
recall-oriented operating point. Do not add new numbers in the closing. Pause, then
invite questions.
""")

# ---------------------------------------------------------------- 19. appendix numbers
s = add_slide()
header(s, "Appendix", "Numbers you may cite", 21)
table(s, [
    ["Metric", "Blocked-month CV", "Held-out test"],
    ["PR-AUC", "0.4412", "0.4032"],
    ["ROC-AUC", "0.6883", "0.6666"],
    ["Precision", "0.2972*", "0.2895"],
    ["Recall", "0.9471*", "0.9380"],
    ["F1", "0.4512", "0.4424"],
    ["Accuracy", "0.3967*", "0.3931"],
    ["Majority accuracy", "-", "0.7433"],
], 0.85, 1.95, 7.4, [0.44, 0.28, 0.28], row_h=0.48, font_size=13.5)
bullets(s, 8.60, 2.05, 4.0, 4.2, [
    "CV: 5 folds over Jan-Oct; notebook GPU mean PR-AUC/ROC-AUC/F1 shown.",
    "* CV precision/recall/accuracy from the local CPU artifact retrain.",
    "Test base rate: 0.2567; threshold: 0.0992 (F2 on OOF predictions).",
    "Test rows: 17,593; severe: 4,516.",
    "Operating point: 77.4% recall, 32.7% precision.",
], size=13.5, space_after=10)
text(s, 8.60, 5.95, 4.0, 0.65,
     "Deck numbers use the repository artifact (t = 0.2225). The Streamlit demo uses a "
     "redeployed copy (t = 0.2181); metrics differ in the fourth decimal.",
     size=9, color=GRAY, italic=True, spacing=1.05)
notes(s, """
Reference slide. Keep it in the appendix and jump to it only if someone asks for the
exact validation-versus-test numbers. Every value here is traceable to
models/experiment_results.csv, models/test_results.csv, and docs/evaluation.md.
The deployed app uses a separately re-exported copy of the same pipeline, so its
threshold (0.2181) and fourth-decimal metrics differ slightly; say so if asked.
""")

# ---------------------------------------------------------------- 20. Q&A
s = add_slide()
header(s, "Appendix", "Anticipated questions", 22)
qa_left = [
    ("Is 53% accuracy bad?", "It is below the test majority (74.3%) by design. Ranking quality is PR-AUC 0.402 vs 0.257."),
    ("Why not a random split?", "It leaks near-duplicate roads and periods; we score future collisions."),
    ("Can it predict crashes?", "No - it scores an already-reported collision, not a future event."),
]
qa_right = [
    ("Why XGBoost?", "Optuna Trial 24 won blocked-month CV (mean PR-AUC 0.441) with 31 features."),
    ("What about leakage?", "Target relatives and post-crash fields removed; a strict guard fails loudly."),
    ("What is next?", "Hyperparameter search, calibration, hotspot maps, and a hardened Streamlit app."),
]
for col, qas in enumerate([qa_left, qa_right]):
    x = 0.80 + col * 6.05
    y = 1.95
    for q, a in qas:
        text(s, x, y, 5.65, 0.34, q, size=14, bold=True, color=TEAL)
        text(s, x, y + 0.36, 5.65, 0.85, a, size=12, color=NAVY)
        y += 1.50
notes(s, """
Use these as prompts, not a script. The two questions that matter most are the
accuracy question and the “can it predict crashes” question. Answer both with the
same framing: it is a ranker for reported collisions, and accuracy is the wrong lens.
""")

prs.save(OUT)
print(f"Saved {OUT} ({len(prs.slides)} slides)")
