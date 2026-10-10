# AAG 2027 SAM extended abstract (John Odland award)

**This abstract is the canonical storyline for PrepStreet.** Later writing (full paper, slides, talks) should follow its framing, numbers, and terminology unless a deliberate change is recorded here.

| File | Content |
| --- | --- |
| `2026-10-10_SAM2027_extended_abstract.docx` | Source of truth (Word, 8 pages, 1,482 words from abstract through conclusion) |
| `2026-10-10_SAM2027_extended_abstract.pdf` | PDF render of the .docx |
| `abstract.md` | Plain-text extraction for diffing (tables flattened, Equation 1 omitted) |
| `fig2_framework.png` | Fig. 2 framework, drawn by hand by the author (replaces `../figures/sam2027_v2/fig2_framework`) |

## Storyline

- **Title:** Seeing Hurricane Damage Before It Happens: A Multimodal GeoAI Framework for Predicting, Generating, and Prioritizing Street-Level Impacts.
- **Two research questions.** RQ1: how far street-level damage can be predicted from pre-event information alone. RQ2: what complementary information the sources provide across viewpoints, damage types, and spatial extents, and whether it holds across hurricanes.
- **Two hurricanes.** Milton (Horseshoe Beach, 2,556 pre/post pairs, 40 street segments) and Ian (Lee County, 4,078 samples, 166 spatial blocks). The Eaton wildfire is out of scope.
- **Three stages.** A Predict (random forest on street view, AlphaEarth, NHC forecasts, context), B Generate (InstructPix2Pix conditioned on severity; Milton only), C Integrate (expected-severity aggregation, Equation 1, into inspection rankings, compared with FEMA flood zones).
- **Headline numbers.** Milton: pre-event model reaches 93% of the post-disaster oracle macro-F1 (0.599 vs 0.646); segment ranking ρ = 0.79 vs FEMA ρ = −0.27. Ian: pre-event models recover 86–93% of the oracle; block ranking ρ = 0.83 vs FEMA ρ = 0.47.

## Changes

- **2026-10-10:** Fig. 2 replaced with the hand-drawn framework, which drops the per-event stage table, so the caption now states that Stage B is evaluated on Milton only.
- **2026-10-10:** Manuscript v7 (`paper/manuscript_v7.md`, branch `manuscript-v7`) rewritten from manuscript v6 to follow this storyline: two RQs, Milton + Ian only (Eaton removed), Stage A/B/C results order, about 7,000 words from abstract through conclusion.
