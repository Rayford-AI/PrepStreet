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

| Zou's question | Current status | Judgment |
| --- | --- | --- |
| AlphaEarth is already close to the full-stack model. What extra value do street-view images or hazard information add? | Mostly resolved, but the contribution needs to be reframed. | We should no longer claim that street-view imagery substantially improves aggregate accuracy in the Milton setting. Instead, AlphaEarth should be presented as a strong pre-event geospatial substrate. Street view adds value for household-level interpretation, local infrastructure conditions, scenario visualization, and post-disaster assessment. The weak marginal value of hazard features in Milton should be reported honestly. |
| Why were some street segments severely damaged while others were less impacted? | Partially resolved. | We have segment-level ranking, AlphaEarth features, street-view features, and candidate environmental variables, but we have not yet extracted explicit pre-disaster household-condition variables. The next step is to derive interpretable cues such as roof or facade condition, vegetation exposure, visible elevation, building setback, and other property-level vulnerability indicators. |
| We need more labeled datasets across events, regions, and disaster types. | Substantial progress. | We now have two hurricane datasets, Milton and Ian, as the primary evidence base. Eaton wildfire is available as an exploratory cross-hazard comparison. This directly reduces the single-event concern, while still keeping the main claim focused on hurricanes. |
| AI labeling may be good enough, but how can we justify that AI-annotated data are reliable? | Not fully resolved yet. | We can describe a validation framework, but we still need a formal human audit. The paper should include a stratified manual validation sample, inter-rater or human-AI agreement, class-wise error analysis, and calibration checks before relying heavily on GPT/Gemini/Claude annotations. |
| Beyond model accuracy, what is the final product or user-facing value? | Partially resolved. | The product framing should be a WebGIS or decision-support workflow: sample AlphaEarth for an affected area, rank streets or parcels by expected damage, use street-view imagery to explain vulnerable locations, and optionally produce scenario visualizations for preparedness communication. |
| Can AlphaEarth be tested on other datasets and downstream applications such as wildfire damage classification? | Resolved experimentally for the current revision. | AlphaEarth has now been tested on Milton, Ian, and Eaton. The hurricane results are strong, while the wildfire result is weaker. This is useful: it suggests AlphaEarth transfers well for hurricane coastal vulnerability, but structure-level wildfire burn severity requires more property imagery and event-process information. |

## Actionable Solution Plan

1. Reframe the manuscript around two primary hurricane events: Milton for the
   full in-domain study and Ian for external hurricane validation.
2. Use Eaton wildfire only as an exploratory cross-hazard discussion case. Do
   not make wildfire the main validation claim unless more wildfire labels and
   matched pre-event imagery are collected.
3. Add a clear "view-specific value" argument: AlphaEarth provides a scalable
   pre-event risk prior; street view provides household-scale evidence and
   interpretability; hazard forecasts provide event context but may not resolve
   within-community variation at small spatial scales.
4. Build a household-condition extraction module from pre-event street imagery.
   Candidate variables include visible building condition, roof/facade quality,
   vegetation or fuel exposure, obstruction, visible elevation/foundation cues,
   driveway/access condition, and surrounding debris or maintenance signals.
5. Add an AI-label validation subsection. Use a stratified manual audit across
   severity classes and events, compare human labels with GPT/Gemini/Claude
   labels, report macro-F1 or agreement by class, and use error analysis to
   define where AI labels are acceptable.
6. Make the final product concrete: a WebGIS-style pipeline that ingests an AOI
   and event context, samples AlphaEarth, ranks streets or parcels, surfaces
   explanatory street-view/property cues, and exports priority maps or scenario
   visuals for emergency-management use.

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
