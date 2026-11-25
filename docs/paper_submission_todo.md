# Paper Submission TODO

Status as of **2026-08-18**. Working text: `paper/manuscript.md` (v4, synced from `paper/reports/2026-08-18_PrepStreet_AlphaEarth_report.docx`). Goal: submit as soon as possible.

## Fixed in the v4 sync (manuscript.md only — the archived docx is unchanged)

1. **Three/four-stream consistency.** Central RQ now lists all four streams (added auxiliary spatial context); Contribution (1) says "four" instead of "three"; Section 5.2 "as a third input class" → "as a fourth input class".
2. **Data-use boundary table (3.5)** gained the missing AlphaEarth row (input / input / leakage-guarded to pre-event years).
3. **Stale section reference** in 5.6: "Section 4.8 design" → "Section 4.6 design" (methods were condensed from 10 to 7 subsections).
4. **Figure renumbering to citation order** (text only): importance/semantics 7→3, segment maps 5→4, qualitative 3→5, error ladder 4→6, controllability 6→7. Study area is Figure 1, framework is Figure 2 (note: this is *swapped* relative to the old file names).
5. **Figure 2 caption** restored the data-boundary sentence ("At inference the pipeline uses only pre-event inputs...").
6. **Abstract wording** ("auxiliary spatial content"→context; "10-meter intervals"→10-m resolution; garbled error-ladder and point-for-point sentences rewritten; wildfire "aerial imagery embeddings"→satellite embeddings).
7. **Severity label capitalization** standardized to Mild/Moderate/Severe in prose and tables. Literal prompt strings ("severity: mild", "severity: severe") intentionally left lowercase — verify against the actual training prompts before changing anything further.

## Remaining before submission (priority order)

### Blocking

- [ ] **Figure files**: rename `paper/figures/*` to match the new numbering (fig1↔fig2 swap; fig7_importance→fig3, fig5_segment→fig4, fig3_qualitative→fig5, fig4_error_ladder→fig6, fig6_controllability→fig7; fig8 unchanged), and regenerate any captions baked into the images.
- [ ] **In-text citations + bibliography**: the body currently has zero in-text citations; References are placeholders. Each Related Work subsection (2.1–2.5) needs 3–5 real citations; the strong claim in 6.1 ("neither literature had closed") must be backed by specific works.
- [ ] **Shorten the Abstract** to journal limit (typically ≤300 words; currently ~600 in two paragraphs). Each of the four findings → 1–2 sentences, each number appears once.
- [ ] **Risk/ethics paragraph** (add to 6.3 or 6.4): communication risks of showing residents AI-generated destruction imagery of their own street (over-alarm vs. complacency, decontextualized sharing of generated images), mitigation (visible "simulated scenario" labeling, uncertainty display, emergency-manager-in-the-loop evaluation — ties into the planned human-evaluation round). Reviewers in GIScience/disaster journals will ask.

### Strongly recommended

- [ ] **De-duplicate numbers across 5.x / 6.1 / 7**: 93%, ρ=0.79, 86–93%, ρ=0.74–0.82 each appear 3–4 times. Cut 6.1 to the conceptual closed-loop claim; strip repeated figures from the Conclusion.
- [ ] **Split the Conclusion** (one ~250-word paragraph) into 2–3 paragraphs: framework + core finding / external validation + boundary / outlook + closing line.
- [ ] **Scope the final sentence**: "anywhere a satellite has looked and a single photograph exists" — add "for hurricane coasts" (the paper itself scopes the claim to hurricanes two sentences earlier).
- [ ] **Soften or cite** "a rarity in generative evaluation" (6.1); reduce self-evaluative phrasing ("honest negative", "instructive inversion", "deflationary") to 1–2 occurrences total.
- [ ] **6.3 accuracy**: "data that coastal counties already possess (street-view archives...)" is in tension with Ian's 21.7% Mapillary coverage → "commonly available".
- [ ] **Title decision**: "Street-Level *Disaster* Damage Prediction" vs. the hurricane-scoped claim. Keep "Disaster" (two hazards tested) but be prepared for reviewers requesting "Hurricane".

### Pending experiments / audits (already flagged in the text)

- [ ] Stratified manual audit of the weak-labeled semantic categories (export exists).
- [ ] Structured human evaluation of generated scenarios (emergency-manager credibility/usefulness) — planned next validation round.
- [ ] Target venue + formatting decision (determines abstract length, reference style, figure limits).
