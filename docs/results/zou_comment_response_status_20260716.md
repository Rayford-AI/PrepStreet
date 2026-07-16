# Zou Comment Response Status

Date: 2026-07-16

This note records how the current PrepStreet + AlphaEarth experiments respond to
Professor Zou's July feedback. The manuscript direction is now centered on two
primary hurricane cases, Milton and Ian, with Eaton wildfire used as an
exploratory cross-hazard discussion case.

## Current Cross-Event Table

| Dataset / event | Hazard | Post-disaster street baseline | AlphaEarth pre-event year | AlphaEarth macro-F1 | Post-disaster street macro-F1 | Recovery ratio | Gap |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| PrepStreet / Milton 2024 | Hurricane | `oracle_post_image_deep` | 2023 | 0.5972 +/- 0.0733 | 0.6457 +/- 0.0949 | 92.5% | -0.0485 |
| CVIAN / Ian 2022 | Hurricane | `street_only` post-SVI test | 2021 | 0.5687 | 0.6500 +/- 0.0131 | 87.5% | -0.0812 |
| Eaton / Altadena 2025 | Wildfire | `street_only` post-disaster field image | 2024 | 0.4825 | 0.6856 +/- 0.0168 | 70.4% | -0.2030 |

Ian Mapillary matched subset, n=50:

| Feature setting | Macro-F1 |
| --- | ---: |
| Pre-event Mapillary image only | 0.6296 |
| Pre-event Mapillary image + AlphaEarth | 0.7079 |
| Post-disaster street image baseline | 0.7331 +/- 0.0207 |
| Post-disaster cross-view stack | 0.7405 +/- 0.0279 |

Eaton matched validation subset:

| Split / setting | Macro-F1 |
| --- | ---: |
| Model validation, pre-event image only | 0.5301 |
| Model validation, AlphaEarth only | 0.4862 |
| Model validation, pre-event image + AlphaEarth | 0.5185 |
| Model validation, post-disaster street image | 0.6638 +/- 0.0191 |
| Model validation, post-disaster remote image | 0.7481 +/- 0.0190 |
| Spatial confirmation, pre-event image only | 0.4145 |
| Spatial confirmation, AlphaEarth only | 0.3813 |
| Spatial confirmation, pre-event image + AlphaEarth | 0.3537 |

## Response To Feedback

| Feedback theme | Current status | Evidence | Remaining work |
| --- | --- | --- | --- |
| AlphaEarth is already close to the best model; what do street view and hazard add? | Mostly resolved. The main value is now framed as view-specific complementarity and interpretability, not simple accuracy gain. | Milton AlphaEarth-only nearly equals full stack (0.5972 vs. 0.5987). Ian matched subset shows pre-event image + AlphaEarth improves over pre-image alone (0.7079 vs. 0.6296) and approaches the post-street baseline. Hazard-only features remain weak in Milton after leakage fixes. | Make the manuscript explicit that AlphaEarth is the strongest low-cost risk prior, while street view is needed for household-scale conditions and post-event assessment. |
| Why are some street segments more damaged than others? | Partially resolved. We now have a stronger argument for household- and property-level vulnerability, but not yet a full causal explanation. | Pre-event street imagery, Mapillary matching, NSI/environmental variables, and semantic damage labels provide candidate explanatory features. Milton segment-level ranking improves with AlphaEarth stack (Spearman 0.792). | Add interpretable household-condition extraction from pre-event imagery, e.g., structure condition, vegetation/fuel exposure, visible elevation, roof/material cues, and defensible space where applicable. |
| Need more data across events, regions, and disaster types. | Resolved for a first paper revision, with caveats. | Added Ian hurricane external validation and Eaton wildfire exploratory validation. Hurricane transfer is strong; wildfire transfer is weaker and hazard-dependent. | Keep Milton + Ian as primary hurricane evidence. Treat Eaton as discussion/failure-mode evidence unless more wildfire labels and matched imagery become available. |
| AI-annotated data may be good enough, but how do we justify it? | Partially resolved conceptually, not fully validated. | Existing workflow separates human labels, LLM descriptions, and semantic labels; prior note identified a manual audit sample. | Add a validation protocol: stratified human audit, agreement metrics, calibration by severity class, and error analysis against GPT/Gemini/Claude labels. |
| What is the final product or user-facing value? | Partially resolved. | Current evidence supports a deployable street-segment risk-ranking and scenario-visualization workflow. AlphaEarth can prioritize locations without requiring pre-event street imagery everywhere. | Write this more concretely as a WebGIS / emergency-management product: upload event footprint, sample AlphaEarth, rank street segments, inspect uncertain cases, and optionally generate scenario visuals. |
| Test AlphaEarth on different datasets and downstream applications, e.g. wildfire. | Resolved experimentally for the current revision. | AlphaEarth was tested on Milton, Ian, and Eaton. Results support cross-event hurricane generalization and show a weaker wildfire limit. | Position wildfire as exploratory discussion rather than the main claim, because wildfire structure-level burn severity differs from hurricane coastal damage. |

## Manuscript Framing

Recommended paper framing after these experiments:

1. Primary claim: AlphaEarth is a transferable pre-event geospatial substrate for
   hurricane damage anticipation, validated on Milton and Ian.
2. Secondary claim: street-view imagery remains important because it supplies
   household-scale condition evidence and supports interpretation, even when
   AlphaEarth dominates aggregate accuracy.
3. Discussion claim: wildfire validation is informative but not equivalent to
   hurricane validation; the weaker Eaton result shows that AlphaEarth transfer is
   hazard-dependent and that structure-level burn severity needs additional
   property imagery and event-process data.

## Local Artifacts

The full rewritten report is kept local because `paper/*.docx` is ignored by
repository policy for manuscript files that may contain street-view-derived
imagery:

```text
C:\Users\yyang295\Downloads\07.16-PrepStreet+AlphaEarth-report.docx
```

Related tracked result notes:

```text
docs/results/alphaearth_external_validation.md
docs/results/ian_mapillary_pre_event.md
docs/results/ian_mapillary_subset_validation.md
docs/results/ian_nonstreet_stack_validation.md
```
