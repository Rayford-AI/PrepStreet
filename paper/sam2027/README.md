# AAG 2027 SAM extended abstract (John Odland award)

**This abstract is the canonical storyline for PrepStreet.** Later writing (full paper, slides, talks) should follow its framing, numbers, and terminology unless a deliberate change is recorded here.

| File | Content |
| --- | --- |
| `2026-10-13_SAM2027_extended_abstract_final.docx` | **Final version, submitted to SAM on 2026-10-13** (Word, 8 pages, SAM 2027 template) |
| `2026-10-13_SAM2027_extended_abstract_final.pdf` | PDF of the submitted version |
| `abstract.md` | Plain-text extraction of the final version (tables and Equation 1 omitted) |
| `fig2_framework.png` | Fig. 2, the predict–generate–integrate framework (author's drawing) |

Earlier drafts (2026-10-08, 2026-10-10, and v3 of 2026-10-13, which responded to Lei Zou's comments) are kept in the git history only.

## Storyline

- **Title:** Seeing Hurricane Damage Before It Happens: Multimodal GeoAI for Street-Level Prediction and Visualization (shortened 2026-10-13 at Lei Zou's suggestion).
- **Two research questions.** RQ1: how far street-level damage can be predicted from pre-event information alone. RQ2: what complementary information the sources provide across viewpoints, damage types, and spatial extents, and whether it holds across hurricanes.
- **Two hurricanes.** Milton (Horseshoe Beach, 2,556 pre/post pairs, 40 street segments) and Ian (Lee County, 4,078 samples, 166 spatial blocks). The Eaton wildfire is out of scope.
- **Three stages.** A Predict (random forest on street view, AlphaEarth, NHC forecasts, context), B Generate (InstructPix2Pix conditioned on severity; Milton only), C Integrate (expected-severity aggregation, Equation 1, into inspection rankings, compared with FEMA flood zones).
- **Headline numbers.** Milton: pre-event model reaches 93% of the post-disaster oracle macro-F1 (0.599 vs 0.646); segment ranking ρ = 0.79 vs FEMA ρ = −0.27. Ian: pre-event models recover 86–93% of the oracle; block ranking ρ = 0.83 vs FEMA ρ = 0.47.

## Competition timeline

- 2026-10-15: extended abstract due (submitted 2026-10-13).
- 2026-11-15: notification of selection for the competition session.
- 2027-01-04: full paper (≤ 35 double-spaced pages, anonymized after the title page) and the advisor's statement of the student's lead contribution.
- Selected papers are invited to submit to *Geographical Analysis* after the conference.
