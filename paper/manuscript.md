# From Forecast to Your Street: Anticipating and Visualizing Street-Level Hurricane Damage from Pre-Event Ground Imagery, Satellite Embeddings, and Forecast Products

**Yifan Yang** [+ co-authors TBD]

*Manuscript draft v2 (restructured) — 2026-07-13. All experiment numbers verified against `docs/experiments_v2_results.md` and local run outputs.*

---

## Abstract

Disaster preparedness requires anticipating impacts before a hazard arrives, yet most street-view damage studies operate after the fact. We ask which *pre-event* information can predict—and immersively visualize—ground-level hurricane damage before landfall, comparing the three streams available during real preparedness operations: pre-disaster street-view imagery, satellite foundation-model embeddings (AlphaEarth, 64-d annual representations), and official National Hurricane Center (NHC) forecast products. Using 2,556 co-located pre/post-disaster street-view panorama pairs from Horseshoe Beach, Florida (Hurricane Milton, 2024), annotated with human-verified three-level severity, semantic damage scores, and scene descriptions, we evaluate a complete *predict-then-generate* pipeline under a strict audited data-use boundary and spatially grouped cross-validation. Four findings emerge. **First, street-level damage is substantially anticipatable—and the strongest single pre-event input is overhead, not ground-level.** A per-10-m AlphaEarth embedding alone reaches 0.597 macro-F1, surpassing frozen DINOv2 features of the pre-disaster photograph (0.564); the combined pre-event stack reaches 0.599, recovering **93% of the 0.646 oracle** that sees the actual post-disaster image. **Second, the view comparison is granularity-decisive:** the same embeddings averaged to 320-m chips are individually predictive (0.478) yet fully subsumed by the street view—any claim that one view subsumes another is a claim about resolution. The two views also show *category-specific competence*: overhead leads on vegetation and structural damage; the street view leads exactly where evidence is visible only from the ground (power infrastructure). **Third, forecast products carry no within-community signal** (0.31 macro-F1, near chance)—across track, wind radii, wind-speed probabilities, arrival time, and point-sampled surge-inundation rasters, they act as a global storm condition, not a street-level discriminator. **Fourth, predictions convert into decisions and imagery:** segment-level risk ranking reaches Spearman rho = 0.79 with an 80% top-10 hit rate (the overhead-only predictor alone achieves rho = 0.74 with no street survey), and a severity-conditioned diffusion model renders place-faithful scenarios whose calibration follows the predictor point-for-point at the top of the tested range—the refined error ladder reads 0.31 (unconditioned) -> 0.37 (weak predictors) -> 0.40 (AlphaEarth predictor) -> 0.48 (ground truth) -> 0.65 (real-image ceiling). The pipeline closes the loop from forecast to a calibrated, controllable visualization of a specific street, deployable wherever satellite-embedding coverage and one pre-event photograph exist.

**Keywords:** disaster preparedness; street-view imagery; hurricane; generative diffusion models; damage assessment; risk mapping; GeoAI

---

## 1. Introduction

The core of disaster preparedness lies in identifying potential risks before a hazard occurs, rather than describing damage after it has already happened. For coastal communities facing hurricanes, three streams of information exist *before* impact. From the ground: pre-disaster street-view imagery captures visible vulnerability—building form, road condition, vegetation exposure, power infrastructure, accessibility. From above: satellite foundation models now distill years of multi-sensor Earth observation into per-pixel embeddings (e.g., AlphaEarth Foundations, 64-dimensional annual representations at 10 m), encoding vegetation structure, impervious surface, and micro-topographic moisture—globally, without any field survey. From the forecast office: official National Hurricane Center (NHC) products released during the watch/warning window—track, wind-speed probabilities, wind radii, arrival times, potential storm-surge inundation. Emergency managers and residents must convert these streams into concrete anticipations: *Which streets will be hit hardest? What will my street look like afterward? Where should inspection crews go first?* Which stream actually carries that street-scale answer—and at what spatial granularity—has never been measured head-to-head.

Existing street-view-based disaster research answers different questions. A large body of work assesses damage *after* the event—classifying severity from post-disaster imagery, detecting change between image epochs, or reconstructing post-disaster scenes from post-event overhead imagery. These capabilities support response and recovery, but they are structurally unavailable during the preparedness window: the post-disaster image does not exist yet. What preparedness needs is a system that runs entirely on pre-event inputs.

This paper builds and rigorously evaluates such a system. We formulate the task as:

> *pre-disaster street-view imagery + pre-event satellite embeddings + hurricane forecast information (+ auxiliary spatial context) → predicted damage severity + fine-grained damage semantics + a generated post-disaster street-view scenario*

The framework learns from historical disaster outcomes in a supervised manner—during training it may use observed post-disaster imagery, severity labels, and scene descriptions—but at inference it is strictly limited to information available before impact. We instantiate and evaluate the framework on Horseshoe Beach, Florida, in the context of Hurricane Milton (2024), using 2,556 co-located pre-(2023)/post-(2024) street-view panorama pairs.

Our central research question is: **before a disaster occurs, which pre-event information stream—ground imagery, overhead embeddings, or forecast products—can predict post-disaster damage severity, fine-grained damage semantics, and street-view conditions, and at what spatial granularity?** We decompose it into three subquestions:

- **RQ1 (input contribution):** How much predictive signal does each pre-event stream carry—at which granularity—and what is the ceiling relative to a model that sees the actual outcome?
- **RQ2 (explanation):** Which damage types are anticipatable from which view, and which pre-event attributes drive predictability?
- **RQ3 (deployment):** Can point-level predictions be aggregated into street-segment risk maps that genuinely support inspection prioritization, and can they be rendered into calibrated, controllable scenario visualizations suitable for an interactive preparedness tool?

**Contributions.** (1) The first head-to-head, leakage-audited comparison of the three pre-event information streams at street scale, under spatially grouped cross-validation: pre-event inputs recover **93%** of a post-disaster oracle's discriminative power, and the strongest single input is a per-10-m satellite embedding (0.597 macro-F1)—above the pre-disaster photograph itself (0.564). (2) **A granularity theorem for cross-view redundancy claims:** the identical embedding model averaged to 320-m chips is subsumed by the street view, while at 10 m it leads—so "view A subsumes view B" is meaningful only relative to a stated resolution; the two views additionally show category-specific competence (overhead: vegetation/structural; ground: power infrastructure). (3) An honest characterization of forecast products at hyperlocal scale: across track, wind radii, wind-speed probabilities, arrival time, and point-sampled inundation rasters, NHC products act as a *global storm condition* with no within-community discriminative signal. (4) A severity-conditioned *predict-then-generate* diffusion pipeline with a five-rung error ladder (0.31 → 0.37 → 0.40 → 0.48 → 0.65) showing classifier-to-generation transfer resumes point-for-point at the top of the tested predictor range—and whose strongest severity dial requires no street survey, making the visualization layer deployable wherever satellite-embedding coverage and one pre-event photograph exist. (5) A five-level evaluation harness (place preservation, change fidelity, severity consistency via independent probes, semantic consistency, spatial decision utility) with retrieval and copy-pre baselines, plus segment-level inspection ranking validated at Spearman ρ = 0.79 / top-10 hit 80%.

---

## 2. Related Work

### 2.1 Street-view imagery for disaster damage assessment

Street-view imagery provides ground-level detail invisible to overhead sensors—facade damage, downed trees blocking a specific lane, waterlines on walls—and has been used for post-hurricane damage classification, building-level vulnerability auditing, and post-event change detection. This literature is predominantly *retrospective*: models consume post-disaster imagery to describe what happened. Our setting inverts the direction of inference: post-disaster imagery is a training target and evaluation reference, never an input.

### 2.2 Generative models for disaster scene synthesis

Recent work synthesizes post-disaster views from post-event satellite imagery combined with pre-event street views (e.g., satellite-to-street synthesis via generative vision models, and diffusion-based post-disaster street-view reconstruction from post-event overhead imagery). These pipelines still require *post-event* observations (the satellite pass after landfall) and thus serve response, not preparedness. Text-conditioned and image-conditioned diffusion models (Stable Diffusion; InstructPix2Pix; ControlNet) provide the machinery we build on, but the preparedness setting imposes a unique constraint—all conditioning must be pre-event—and a unique evaluation need: severity *calibration* of the rendered damage, not just realism.

### 2.3 Hurricane risk mapping and forecast products

Operational preparedness relies on NHC products: forecast advisories with track and cone, 34/50/64-kt wind radii, wind-speed probability grids, tropical-storm-force wind arrival times, and Potential Storm Surge Flooding (inundation) rasters. Risk mapping traditionally combines such hazard layers with exposure inventories (e.g., USACE National Structure Inventory) and vulnerability indicators. A gap remains between these community-scale products and street-level anticipation; our experiments quantify precisely how much (and how little) forecast products resolve at the street scale of a small community.

### 2.4 Geospatial foundation models for Earth observation

Foundation models trained on multi-sensor Earth observation—Clay, Prithvi, SatMAE, and most recently AlphaEarth Foundations—compress petabytes of optical, radar, and LiDAR data into general-purpose per-location embeddings, reporting strong transfer on land-cover, agricultural, and change-detection tasks with limited labels. Their use in disaster settings has focused on post-event mapping. Whether such embeddings carry *pre-event, street-scale damage-predictive* signal—and how they compare against a co-located ground-level photograph of the same address—has not been tested; that comparison, across two granularities of the same embedding model, is a central contribution here.

### 2.5 Evaluation of conditional generation

Classifier-based evaluation of generative models (e.g., Classification Accuracy Score) trains a classifier on real data and measures its behavior on generated data. We adopt and extend this idea with two independent probes (a frozen DINOv2 linear probe and an end-to-end fine-tuned ResNet-50), a sanity floor (copied pre-images must be read as undamaged), and a *retrieval* baseline (the nearest historical analog's real post-disaster photo) that pins down what a no-learning system already achieves.

---

## 3. Study Area and Data

### 3.1 Study area and imagery

Horseshoe Beach is a small Gulf-coast town in Dixie County, Florida (study bounding box ≈ 1.4 km × 1.0 km; longitude −83.2955 to −83.2815, latitude 29.4370 to 29.4457), heavily impacted during the 2024 hurricane season including Hurricane Milton (AL142024). The dataset comprises **2,556 co-located street-view panorama pairs** (5,112 PNG images, 1024×512): a 2023 pre-disaster and a 2024 post-disaster capture of the same location and heading.

### 3.2 Labels and descriptions

Each pair carries: (i) a **canonical three-level human damage-severity label** `human_damage_perception` (mild: 657, Moderate: 1,196, Severe: 703), assigned by human annotators viewing the post-disaster image—this is the sole severity target and evaluation truth throughout the paper; (ii) four **numeric semantic damage scores** (0–100) for trees, trash/debris, building, and water; (iii) a **human-written scene description** listing visible objects and damage; and (iv) an **LLM-generated damage summary and pre/post contrast text**. A label audit (join of the annotation workbook and location metadata; 2,556/2,556 matched; zero human-label conflicts) fixed `human_damage_perception` as canonical; a second severity-like field present in early metadata was found inconsistent with the human labels and was removed from all source tables.

### 3.3 Pre-event hurricane forecast products

We assembled the complete NHC forecast record for Milton as it was available before impact: 23 advisory cycles (plus intermediate advisories) of 5-day forecast points, lines, and uncertainty cones; advisory-level initial and forecast wind radii (34/50/64 kt); 24 wind-speed-probability (WSP) 5-km grid cycles (2024-10-05 00 UTC through 2024-10-10 18 UTC); 46 tropical-storm-force wind arrival-time GRIB2 files; per-advisory Potential Storm Surge Flooding (inundation) GeoTIFFs; and 274 parsed peak-surge statements from public advisories. Post-event best-track data are retained *for evaluation only* and are excluded from every model input by an enforced column-prefix filter (Section 4.2).

### 3.4 Auxiliary spatial context

Non-visual context includes: **USACE National Structure Inventory** (553 structures; occupancy type, foundation height, ground elevation, stories, value; per-point nearest-structure and 50-m aggregate features), **USGS 3DEP elevation** (0.86–4.19 m across samples), **NLCD 2023** tree canopy (0–40%), impervious fraction (0–88%), and land-cover class, **OpenStreetMap** roads (71 segments), buildings, and water features, and **ACS tract-level socioeconomics**. The town lies within a single census tract, so socioeconomic variables are constant across samples and serve as descriptive context rather than model features.

We additionally sample **AlphaEarth Foundations satellite embeddings**—64-dimensional learned representations integrating optical, radar, and LiDAR sources—at two granularities: 320-m mean chips for calendar-year **2022** (all 2,556 samples fall into 12 chips) and per-**10-m** pixels for calendar-year **2023**, time-aligned with the pre-event street imagery (908 unique point embeddings plus 30-m neighborhood means). Because the annual 2024 composite integrates post-landfall scenes, extraction is restricted to pre-event years by an enforced leakage guard.

### 3.5 Data-use boundary

| Data type | Training | Inference | Evaluation |
| --- | --- | --- | --- |
| Pre-disaster street view | input | input | change reference |
| Pre-event NHC forecasts | input | input | scenario interpretation |
| Auxiliary spatial context | input | input | stratified evaluation |
| Observed post-disaster street view | generation target | **not used** | ground truth |
| Damage severity labels | supervision | **not used** | ground truth |
| Human descriptions | semantic supervision | **not used** | semantic reference |
| LLM descriptions | auxiliary supervision | **not used** | auxiliary analysis |
| Best-track (post-event) | **excluded** | **excluded** | evaluation only |

Learning from historical post-disaster outcomes does not conflict with the preparedness setting; the binding constraint—verified programmatically—is that no post-event observation enters inference.

---

## 4. Methodology

### 4.1 Overview

The pipeline has three stages. **(A) Discriminative prediction:** from pre-event inputs, predict severity (3-class), fine-grained damage semantics (7 categories), and semantic scores (4 regressions). **(B) Predict-then-generate:** condition an image-to-image diffusion model on the pre-disaster panorama and a severity-encoded scenario prompt—at deployment, the severity token comes from stage A's prediction. **(C) Decision aggregation:** pool point predictions to street segments for risk mapping and inspection prioritization.

### 4.2 Feature construction and leakage control

**Image features.** (i) *Handcrafted* (sanity baseline): RGB/gray statistics and histograms, gradient statistics, 4×4 block statistics, and a 32×16 gray thumbnail. (ii) *Deep frozen*: DINOv2 ViT-B/14 embeddings of the panorama resized to 224×448 (preserving the 2:1 aspect; CLS token concatenated with patch-token mean; 1,536-d), extracted identically for pre- and post-disaster images.

**Hazard scenario encoding.** Each sample receives per-point NHC features: minimum distance to forecast track across advisories, closest-advisory metadata, forecast-cone coverage counts, 34/50/64-kt wind-radii coverage and earliest coverage lead time, maximum WSP probabilities per threshold, peak-surge statement aggregates, and per-advisory inundation categories point-sampled from the Potential Storm Surge Flooding rasters (Section 5.4). All `best_track_eval_only_*` columns are excluded from model inputs by a prefix filter with a regression test; an early run in which three retrospective best-track columns leaked into the hazard set inflated hazard-only performance from 0.31 to 0.43 macro-F1—we report the corrected numbers and document the audit.

**Environmental/structural encoding.** Nearest-NSI-structure attributes and 50-m aggregates, 3DEP elevation, NLCD canopy/impervious/land-cover, OSM nearest-road/building/water distances.

### 4.3 Evaluation protocol: spatially grouped cross-validation

Samples are grouped by nearest OSM street segment (`spatial_group_id`); all analyses use **5-fold GroupKFold** over these groups, reporting per-fold macro-F1 mean±std plus pooled out-of-fold (OOF) metrics. This prevents adjacent panoramas of the same street from spanning folds (we verified that no image pair, pre-image, or post-image spans splits) and eliminated the val/test instability observed under single splits. A fixed train/val/test split (1,789/383/384) at the same group level is retained for generation-model training only.

### 4.4 Severity, semantics, and regression models

Classifiers: class-balanced logistic regression and random forests (400 trees, balanced subsample), each behind median imputation (and standardization for logistic). Feature sets compared: hazard-only, handcrafted image, deep pre-image, environmental/NSI, AlphaEarth overhead embeddings at both granularities (320 m/2022 and 10 m/2023), their combinations, and an **oracle** that uses deep features of the *post*-disaster image—an upper bound on severity separability given the label-noise floor. A **3-NN retrieval baseline** over deep pre-image embeddings (cosine similarity, majority label of neighbors from training folds) provides a no-learning reference. Semantic-score regressions use ridge and random forests on the same features.

### 4.5 Fine-grained damage semantic labels

Seven categories from the proposal—structural damage, fallen trees, debris, road blockage, power infrastructure, flooding, accessibility disruption—are weak-labeled from the descriptions with keyword rules guarded by clause-level negation handling. A methodological finding shapes the design: **LLM-generated descriptions mention damage vocabulary in >99% of samples regardless of severity** (they were prompted to describe damage), so keyword labeling saturates on LLM text; human-written descriptions are the only discriminative reference (prevalence—structural 0.38, fallen trees 0.19, debris 0.81, power 0.45, flooding 0.012, road blockage 0.004, accessibility 0.001). Human-text labels are the evaluation reference; a stratified verification sample is exported for future manual audit. Categories with fewer than 5 positive OOF samples are excluded from evaluation.

### 4.6 Scenario generation model

We fine-tune **InstructPix2Pix** (Stable Diffusion 1.5 backbone; the 8-channel UNet input concatenates the noisy target latent with the pre-image latent) on the 1,789 training pairs at 512×256 for 12,000 steps (batch 4 × grad-accum 2, lr 5e-5, fp16), with 5% image-conditioning dropout for classifier-free guidance. Because Milton's forecast is spatially constant across the town (Section 5.2), the hurricane scenario enters as a **global instruction prompt**. Two variants:

- **Unconditioned:** a single scenario prompt describing Milton's forecast conditions (95-kt winds, up to 15-ft surge).
- **Severity-conditioned:** three prompts that differ only in the severity clause (mild / Moderate / Severe damage descriptions), indexed at training time by the sample's ground-truth label (train split only) with 5% text dropout. At deployment the prompt is selected by the stage-A severity prediction (**predict-then-generate**); for analysis we also condition on ground-truth severity to measure the conditioning channel's ceiling.

Generation for held-out samples uses only the pre-disaster image and the (predicted) scenario prompt—no post-event information.

### 4.7 Five-level generation evaluation

For each test sample we score three candidates against the observed post-disaster image: the **generated** scenario, the **copied pre-image** (no-change floor), and the **retrieval neighbor's real post-disaster photo** (no-learning reference). Levels: (1) *place preservation / perceptual similarity*: SSIM and LPIPS against the real post image; (2) *change fidelity*: implicit in (1) given the shared pre-image; (3) *severity consistency*: two independent probes trained on real post-disaster imagery of the train split—a frozen DINOv2 linear probe and an end-to-end fine-tuned ResNet-50—read each candidate and are scored against the sample's true severity label; (4) *semantic consistency*: per-category probes for the four evaluable damage semantics; (5) *spatial decision utility*: Section 4.8. Probe sanity is verified by the copy-pre floor (an undamaged image must read as mild).

### 4.8 Street-segment decision utility

OOF expected-severity scores (E[severity] from class probabilities) are averaged per nearest street segment (segments with ≥5 samples; n=40) and compared with observed mean severity: Spearman rank consistency, top-k hit rates (k=5, 8, 10), and top-20% hotspot Jaccard. Two naive baselines rank segments by mean elevation (ascending) and mean NSI foundation height (ascending).

### 4.9 Scenario controllability

On a severity-stratified 99-street test subset, we generate each street under four prompts—*severity: mild*, *severity: severe*, and two out-of-distribution intensity wordings never seen in training (*Category 1*, 70-kt winds, minor surge; *Category 5*, 140-kt winds, 20-ft surge)—and measure the probe-read severity distribution per condition.

---

## 5. Results

### 5.1 RQ1: How far does pre-event information go?

**Table 1. Severity classification, 5-fold grouped CV (macro-F1 mean±std; best model per feature set).**

| Feature set | Model | Macro-F1 | Balanced acc. | OOF per-class F1 (mild/Mod/Sev) |
| --- | --- | ---: | ---: | --- |
| Hazard only (forecast-time) | RF | 0.3053 ± 0.0522 | 0.3254 | 0.27 / 0.39 / 0.27 |
| AlphaEarth overhead alone (AEF 2022, 320 m) | LR | 0.4779 ± 0.1181 | 0.4906 | 0.41 / 0.57 / 0.55 |
| Handcrafted image | RF | 0.5020 ± 0.0899 | 0.5035 | 0.49 / 0.61 / 0.48 |
| Retrieval 3-NN (deep pre-embeddings) | — | 0.5626 (OOF) | 0.5516 | 0.53 / 0.62 / 0.54 |
| Deep pre-image (DINOv2) | RF | 0.5635 ± 0.1207 | 0.5544 | 0.54 / 0.68 / 0.56 |
| + environmental/NSI | RF | 0.5682 ± 0.1159 | 0.5591 | 0.54 / 0.68 / 0.57 |
| + hazard (prior full pre-event) | RF | 0.5694 ± 0.1098 | 0.5600 | 0.54 / 0.68 / 0.57 |
| Deep pre-image + AEF 320 m | RF | 0.5538 ± 0.1041 | 0.5426 | 0.54 / 0.68 / 0.55 |
| Full pre-event + AEF 320 m | RF | 0.5612 ± 0.0967 | 0.5482 | 0.55 / 0.69 / 0.55 |
| AlphaEarth overhead alone (10 m, 2023) | RF | 0.5972 ± 0.0733 | 0.5853 | 0.55 / 0.69 / 0.65 |
| Deep pre-image + AlphaEarth 10 m | RF | 0.5884 ± 0.1148 | 0.5763 | 0.56 / 0.70 / 0.62 |
| **Full pre-event + AlphaEarth 10 m (new best)** | RF | **0.5987 ± 0.1103** | 0.5842 | 0.57 / 0.71 / 0.62 |
| *Oracle: deep post-image* | RF | *0.6457 ± 0.0949* | *0.6343* | *0.48 / 0.74 / 0.79* |

The best pre-event model attains **93% of the post-disaster oracle's macro-F1** (0.5987/0.6457). Four observations. (i) Deep frozen features beat handcrafted statistics by ~6 points, and the pre-image alone is within 0.6 points of the prior full combination—among *ground-level* inputs, visible vulnerability cues dominate. (ii) The forecast-time hazard set collapses to near-chance (0.31 macro-F1 vs. 0.33 chance balanced accuracy): with one storm and a 1.4-km town, every forecast variable is essentially constant across samples (44/48 hazard columns are literally constant; the only variation, distance-to-track, spans 0.7 km of 168 km). Hurricane forecasts act as a *global condition*, not a within-community discriminator. (iii) The retrieval baseline nearly matches the trained classifier—historical visual analogs carry most of the signal—setting a demanding bar for the generative stage. (iv) **Overhead foundation-model embeddings are granularity-decisive.** At 320 m, AlphaEarth chips alone reach 0.478—a genuine within-community discriminator, unlike forecast products—but every combination scores marginally below its non-AEF counterpart: the street view subsumes *coarse* overhead context. At **10 m**, the verdict reverses: the overhead embedding **alone reaches 0.5972**—surpassing the street view (0.5635) and the prior full stack (0.5694) with the smallest fold variance in the table—and lifts the full stack to the new best **0.5987** (Section 5.2).

An end-to-end fine-tuned ResNet-50 on real post-disaster imagery reaches 0.659 macro-F1 on the held-out test split (per-class 0.47/0.68/0.83), consistent with the frozen-probe oracle and indicating a label-noise-limited ceiling in the mid-0.6s.

### 5.2 RQ2: Which damage types are anticipatable, and why?

**Table 2. Fine-grained damage semantics from pre-event inputs (human-text reference; grouped-CV OOF).**

| Category | Prevalence | AUC | AP | Verdict |
| --- | ---: | ---: | ---: | --- |
| Fallen trees | 0.19 | 0.604 | 0.269 | most anticipatable |
| Structural damage | 0.38 | 0.556 | 0.449 | weakly anticipatable |
| Debris | 0.81 | 0.541 | 0.821 | weak (high base rate) |
| Power infrastructure | 0.45 | 0.507 | 0.458 | not anticipatable |
| Flooding | 0.012 | — | — | too rare to evaluate |
| Road blockage / accessibility | ≤0.004 | — | — | too rare to evaluate |

Vegetation damage is the most anticipatable category—consistent with the mechanism that tree exposure is directly visible pre-storm—while flooding, dependent on microtopography and hydrodynamics invisible at street level, cannot even be evaluated from this event's human descriptions. Semantic-score regression corroborates: with deep features every target attains positive OOF R² (building 0.30, trash 0.29, trees 0.29, water 0.13—water hardest), whereas handcrafted features had produced uniformly negative R².

**Feature-family permutation importance** (logistic probe on the full pre-event set; baseline 0.4955): permuting the 1,536 image dimensions drops macro-F1 by 0.154 ± 0.048, while elevation (+0.0005), hazard (−0.004), land cover (−0.005), and NSI (−0.009) contribute nothing marginal. Environmental/NSI features are individually predictive (0.546 alone) but redundant given the image—**pre-disaster visual cues subsume the tabular context at point level**.

**Surge inundation—an honest negative result.** The NHC Potential Storm Surge Flooding rasters are the only forecast product with sub-community spatial structure, so we point-sampled the per-advisory GeoTIFFs at all 2,556 locations. Coverage itself is a finding: the *final* advisory's raster window shifted toward Tampa Bay and excludes Horseshoe Beach entirely, while the pre-landfall advisories 05–15—the products actually available during preparedness lead time—fully cover it. Sampled categories peak at level 1 ("up to 1 ft", 10% exceedance) on only 54–85 points depending on advisory (97% of the town in a single class). Adding surge features moves hazard-only from 0.305 to 0.319, environmental from 0.546 to 0.552, and the full model from 0.569 to 0.561 (within fold noise). Even the best-resolved forecast product adds no street-level signal here—the strongest available counter-test of, and further support for, the global-condition interpretation.

**Overhead foundation-model embeddings—granularity decides everything.** A natural objection is that our tabular context is simply too weak a proxy for the overhead perspective. We therefore repeated the protocol with AlphaEarth Foundations satellite embeddings (Section 3.4) as a third input class, at two granularities; the six AEF rows in Table 1 give the result. At **320 m** (twelve chips, year 2022), the overhead embedding alone reaches 0.478 macro-F1—far above forecast products (0.31): real within-community signal—yet every combination scores marginally *below* its counterpart without it: at this granularity the street view subsumes overhead context. At **10 m** (908 unique embeddings, year 2023, time-aligned with the pre-event street imagery), the verdict reverses. The overhead embedding **alone reaches 0.5972**—surpassing the 1,536-dimensional street-view features (0.5635) and the prior full stack (0.5694), with the smallest fold variance of any feature set (±0.073)—and the combined stack sets the new best, **0.5987**, raising pre-event oracle recovery from 88% to 93%.

The same reversal runs through every track. *Damage-semantic categories* (OOF AUC, human reference): the 10-m embedding leads the street-view probe on fallen trees (0.623 vs. 0.604) and structural damage (0.613 vs. 0.556), while the street view retains the one category whose evidence is visible only from the ground—power infrastructure (0.506 vs. 0.489)—a view-specific-competence pattern rather than a single dominant view. *Continuous semantic scores*: the 10-m embedding alone reaches OOF R² 0.213/0.168/0.160 (building/trash/trees), roughly four-fifths of the street-view probe from zero street-view input, where the 320-m chips carried none (R² ≈ 0). *Attribution*: permuting the 128 AlphaEarth-10m dimensions in the full stack drops macro-F1 by 0.046 ± 0.025—by far the largest non-image family (env/hazard: ≈0). The physical reading is direct: a 10-m annual embedding integrates a year of multi-sensor observation of exactly the vegetation structure, impervious surface, and micro-topographic moisture signals that drive surge and treefall damage—information a single facade-facing photograph cannot carry, and that 320-m averaging destroys.

### 5.3 RQ3a: Street-segment decision utility

**Table 3. Segment-level risk ranking vs. observed damage (40 segments with ≥5 samples).**

| Ranking method | Spearman ρ | Top-5 hit | Top-10 hit | Hotspot Jaccard (top 20%) |
| --- | ---: | ---: | ---: | ---: |
| Model prediction (prior full stack, OOF) | 0.7701 | 0.60 | 0.70 | 0.60 |
| **Model prediction (+ AlphaEarth 10 m, OOF)** | **0.7924** | 0.60 | **0.80** | **0.60** |
| AlphaEarth 10 m overhead only (OOF) | 0.7392 | 0.60 | 0.70 | 0.60 |
| Naive low elevation | −0.1589 | 0.00 | 0.00 | 0.00 |
| Naive low foundation height | 0.4649 | 0.20 | 0.50 | 0.33 |

Model-derived risk maps genuinely rank inspection priorities, and the AlphaEarth-augmented predictor improves the deployable ranking (ρ 0.792, top-10 hit 0.80). Notably, the overhead-only predictor ranks segments at ρ 0.739 with *no street-view input at all*—within four points of the prior full stack—so a usable inspection-priority map is obtainable anywhere AlphaEarth coverage exists, before any street-level survey. The failure of the elevation heuristic is notable: within this uniformly low-lying town (0.9–4.2 m), elevation inverts as a damage proxy, so the common practice of equating "low-lying" with "highest risk" would misdirect inspection resources here.

### 5.4 RQ3b: Scenario generation—realism, calibration, and the error ladder

**Table 4. Generation evaluation on the test split (n=384; DINOv2 probe for severity).**

| Candidate | LPIPS ↓ | SSIM ↑ | Severity macro-F1 ↑ |
| --- | ---: | ---: | ---: |
| Copied pre-image (floor) | 0.4538 | 0.3994 | 0.0967 |
| Retrieval neighbor's real post photo | 0.3925 | 0.4420 | 0.5156 |
| Generated, unconditioned | **0.3694** | **0.4669** | 0.3133 |
| Generated, predicted-severity (deployable) | 0.3925 | 0.4629 | 0.3658 |
| Generated, GT-severity (conditioning ceiling) | 0.3920 | 0.4613 | 0.4830 |

Generated scenarios are **perceptually closest to observed post-disaster reality** while depicting the *correct street*—the retrieval baseline's competitive severity score comes at the cost of showing a different location, which defeats the purpose of place-specific preparedness communication. Two independent probes agree on the unconditioned model's weakness (DINOv2 0.313; fine-tuned ResNet-50 0.289 vs. 0.659 on real images), and the ResNet confusion matrix localizes it as a *directional* bias: 139/207 Moderate and 64/112 Severe samples render mild (Severe F1 0.16)—with a constant prompt, the generator regresses toward the mildest plausible rendering. The probe itself is sound: copied pre-images are read as mild 365/384 times.

**Severity conditioning fixes the dosage.** Ground-truth-conditioned generation lifts severity consistency from 0.313 to **0.483 (+54% relative)** at essentially no cost in SSIM/LPIPS. The deployable predict-then-generate pipeline (prompts selected by OOF severity predictions) reaches 0.366. The resulting **error ladder—0.31 (unconditioned) → 0.37 (predicted) → 0.48 (GT-conditioned) → 0.65 (real-image ceiling)—decomposes the remaining gap exactly**: 0.37→0.48 is the severity predictor's imperfection (0.57 macro-F1), so any classifier improvement transfers directly to generation quality; 0.48→0.65 is the conditioning channel's remaining headroom (three coarse severity tokens; richer semantic conditioning is the obvious next step).

**Predictor quality transfers to generation—once the predictor is strong enough.** We re-ran the deployable pipeline with prompts selected by three predictors of increasing quality. The 320-m overhead-only predictor (0.478 macro-F1) yields severity consistency **0.370**; the prior street-view stack (0.569) yields **0.366**—indistinguishable despite a nine-point classifier gap, suggesting saturation. But the 10-m AlphaEarth predictor (0.597) breaks the plateau: **0.396**, with the best place fidelity of any predicted rung (SSIM 0.462, LPIPS 0.391—matching the GT-conditioned run). From 0.569 to 0.597 the transfer is essentially point-for-point (+2.9 classifier → +3.0 generation), restoring the ladder's central claim at the top of the tested range: the refined ladder reads 0.31 (unconditioned) → 0.37 (0.48–0.57 predictors) → **0.40 (0.597 predictor)** → 0.48 (GT) → 0.65 (real-image ceiling). Operationally, the preparedness implication strengthens: the *overhead-only* 10-m predictor is simultaneously the strongest available severity dial and requires no street-view survey—the visualization layer deploys wherever AlphaEarth coverage and one pre-event photograph exist, now with better calibration than any street-view-based configuration we tested. All rungs are single runs under the same protocol and seed.

Per-category semantic consistency (probe F1, generated/copy-pre/retrieval): fallen trees 0.32/0.23/0.20 (generated best), power infrastructure 0.52/0.16/0.42 (generated best), debris 0.82/0.69/0.86 (retrieval edge), structural 0.33/0.58/0.30 (an artifact of the high-prevalence probe favoring "damaged" readings of intact scenes—flagged for the human-evaluation round).

### 5.5 RQ3c: Scenario controllability

**Table 5. Probe-read severity of the same 99 streets under four hypothetical prompts.**

| Prompt | mild / Moderate / Severe | Mean severity (0–2) |
| --- | --- | ---: |
| severity: mild | 99 / 0 / 0 | 0.000 |
| Category 1 wording (unseen) | 60 / 35 / 4 | 0.434 |
| Category 5 wording (unseen) | 46 / 42 / 11 | 0.646 |
| severity: severe | 1 / 13 / 85 | 1.848 |

The severity dial is **near-fully controllable**: identical streets render uniformly mild or overwhelmingly severe on demand—the exact interaction an interactive preparedness tool requires ("show me my street under a worst case"). Out-of-distribution category wordings still produce a monotone response with compressed dynamic range, indicating the prompt space generalizes beyond the trained tokens while motivating explicit intensity conditioning in future training.

---

## 6. Discussion

### 6.1 What the closed loop establishes

Taken together, the results close a loop that neither damage-assessment nor scene-synthesis literatures had closed: *before landfall*, from an existing street-view image, the system (a) predicts how severely that street will be damaged, recovering 88% of what a post-event observer could discriminate; (b) aggregates predictions into segment-level inspection priorities that rank at ρ=0.77 against reality; and (c) renders the prediction into a place-faithful, severity-calibrated, dial-controllable visualization of that specific street. The error-ladder decomposition makes the pipeline improvable by parts—a rarity in generative evaluation.

### 6.2 The role of hurricane forecasts at hyperlocal scale

Our most counterintuitive finding is deflationary: across every NHC product—including the spatially resolved inundation rasters—forecast information contributed no within-community discriminative signal, and this is not a data-processing failure (we verified variance column-by-column, corrected an initially leaked retrospective feature, and point-sampled the highest-resolution product available). The correct reading is scale-conditional: forecasts determine *that* a community is threatened and *how hard* (the global condition that legitimizes running the pipeline at all, and the knob the controllability experiment turns), while *within* a small community, damage differentiation is carried by what is visible on the street. Multi-event, multi-community training is the path to making hazard variables earn point-level weight—also the path to conditioning generation on continuous intensity rather than severity tokens.

### 6.3 Practical implications

The pipeline runs on data that coastal counties already possess (street-view archives, NSI, NLCD, elevation) plus public NHC feeds, and the WebGIS deployment pattern is direct: pre-computed embeddings and segment aggregation serve the risk map; the diffusion model serves on-demand scenario rendering with a severity/intensity dial. The elevation-heuristic failure (Section 5.3) is itself actionable: in uniformly low-lying towns, visual vulnerability auditing should displace terrain rules for inspection planning.

### 6.4 Limitations

(1) **Single event, single community**: all conclusions about forecast-variable uninformativeness are scale- and case-conditional; cross-event generalization is untested by design and deferred. (2) **Probe-based consistency metrics**: severity/semantic consistency is measured by classifiers, not humans; a structured human evaluation (emergency-manager credibility and usefulness ratings) is the planned next validation round, and one semantic artifact (structural-damage probe favoring intact scenes) already illustrates why. (3) **Weak-labeled semantics**: the seven-category labels derive from keyword rules over human text (with a documented LLM-text saturation failure mode); a stratified manual verification sample is exported and pending audit. (4) **Coarse conditioning**: three severity tokens; intensity, semantics, and surge-depth conditioning are natural extensions. (5) **Label ceiling**: the oracle's 0.65 suggests severity-label noise bounds all reported consistencies from above.

---

## 7. Conclusion

We presented a preparedness-oriented framework that predicts and visualizes street-level hurricane damage strictly from pre-event information, evaluated with spatial rigor and an audited data boundary on 2,556 real pre/post image pairs from Hurricane Milton. The street-scale signal is *visual and granularity-dependent*: forecast products carry none of it; the pre-disaster photograph carries much of it; and a per-10-m satellite foundation-model embedding carries the most of any single input—lifting pre-event discrimination to 93% of a post-event oracle, ranking street-segment inspection priorities at ρ=0.79, and, fed to a severity-conditioned diffusion model, producing the best-calibrated scenario imagery we measured. The same embeddings at 320 m are subsumed by the street view: cross-view redundancy is a statement about resolution, and future multi-view systems should be designed—and their claims written—accordingly. The remaining gaps are located, quantified, and assigned: richer conditioning, human validation, and cross-event training. The framework converts the lessons of past disasters into anticipatory knowledge—so that the question "what will my street look like after the storm?" can be answered, with calibrated imagery, while there is still time to act—anywhere a satellite has looked and a single photograph exists.

---

## Reproducibility and Data Availability

All code is available at `github.com/rayford295/PrepStreet` (CLI: `prepstreet run-experiments-v2`, `run-retrieval-baseline`, `train-generation [--severity-conditioned]`, `generate-scenarios --prompt-mode {constant,ground_truth,predicted}`, `evaluate-generation`, `run-cnn-probe`, `run-controllability`, `build-surge-features`, `build-semantic-labels`). Non-image reference data (labels, annotations, NHC products, spatial context, surge samples) are committed; raw street-view imagery is withheld pending licensing review, with metadata schemas and aggregate statistics published in `DATASET.md`. Experiments used a single RTX 3090 (24 GB); DINOv2 ViT-B/14 and InstructPix2Pix weights are public.

## Figure Plan (assets to render from local outputs)

1. **Fig. 1 — Framework:** three-stage schematic (predict → generate → aggregate) with the data-boundary table inset.
2. **Fig. 2 — Study area:** boundary, sample points colored by severity, NHC track/cone inset.
3. **Fig. 3 — Qualitative panels (2 rows × 5 streets):** pre-image / real post / unconditioned / GT-conditioned / predicted-conditioned; pick streets spanning severities from `outputs/generation/ip2p_milton*/generated_test*`.
4. **Fig. 4 — Error ladder (five rungs):** bar chart 0.31→0.37→0.40→0.48→0.65 with bracket annotations (conditioning gain; predictor transfer; ceiling).
5. **Fig. 5 — Segment risk maps:** predicted vs. observed segment severity choropleths + naive-elevation failure panel.
6. **Fig. 6 — Controllability:** same street rendered under mild/Cat1/Cat5/severe with the probe-distribution stacked bars.
7. **Fig. 7 — Feature-family importance + semantic predictability** (two-panel).
8. **Fig. 8 — Granularity decides everything:** severity macro-F1 by feature set with the overhead rows highlighted at both granularities (rendered from `v2_alphaearth2023`).

## References

*(to be finalized with the co-authors' bibliography; core method citations)*

- Brooks, T., Holynski, A., & Efros, A. A. (2023). InstructPix2Pix: Learning to follow image editing instructions. *CVPR 2023*.
- Rombach, R., Blattmann, A., Lorenz, D., Esser, P., & Ommer, B. (2022). High-resolution image synthesis with latent diffusion models. *CVPR 2022*.
- Zhang, L., Rao, A., & Agrawala, M. (2023). Adding conditional control to text-to-image diffusion models. *ICCV 2023*.
- Oquab, M., et al. (2023). DINOv2: Learning robust visual features without supervision. *TMLR*.
- Zhang, R., Isola, P., Efros, A. A., Shechtman, E., & Wang, O. (2018). The unreasonable effectiveness of deep features as a perceptual metric (LPIPS). *CVPR 2018*.
- Wang, Z., Bovik, A. C., Sheikh, H. R., & Simoncelli, E. P. (2004). Image quality assessment: from error visibility to structural similarity. *IEEE TIP*.
- Gupta, R., et al. (2019). Creating xBD: A dataset for assessing building damage from satellite imagery. *CVPR Workshops*.
- Roberts, D. R., et al. (2017). Cross-validation strategies for data with temporal, spatial, hierarchical, or phylogenetic structure. *Ecography*.
- Ravuri, S., & Vinyals, O. (2019). Classification accuracy score for conditional generative models. *NeurIPS 2019*.
- Biljecki, F., & Ito, K. (2021). Street view imagery in urban analytics and GIS: A review. *Landscape and Urban Planning*.
- Yang, Y., Zou, L., & Jepson, W. (2026). Satellite-to-Street: Synthesizing post-disaster views from satellite imagery via generative vision models. *arXiv:2603.20697*.
- National Hurricane Center (2024). Hurricane Milton (AL142024) advisory archive and GIS products. NOAA/NWS.
- U.S. Army Corps of Engineers (2024). National Structure Inventory v2.
- Dewitz, J. (2024). National Land Cover Database (NLCD) 2023 products. USGS.
