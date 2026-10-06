% TITLE: Seeing Disaster Damage Before It Happens: Predicting and Visualizing Street-Level Impacts from Multimodal Pre-Event Information
% AUTHORS: Yifan Yang^a^, Lei Zou^a,*^
% AFFIL: ^a^ Department of Geography, Texas A&M University, College Station, TX, USA
% CORR: * Corresponding author.

# Abstract

Disaster preparedness requires knowing where damage will concentrate before a hazard arrives, yet street-view damage research is almost entirely retrospective, and the flood-hazard maps that guide preparedness cannot resolve damage between adjacent streets. We develop a preparedness-oriented GeoAI framework that predicts, prioritizes, and visualizes street-level hurricane damage from pre-event information only: pre-disaster street-view imagery, 10-m AlphaEarth satellite embeddings, National Hurricane Center (NHC) forecast products, and public geospatial context. On 2,556 co-located pre- and post-disaster panoramas from Horseshoe Beach, Florida, affected by Hurricane Milton (2024), leakage-audited cross-validation grouped by street segment shows that the pre-event sources reach a macro-F1 of 0.599, or 93% of a post-disaster image oracle (0.646). The satellite embedding is the strongest single source (0.597) and complements the street view: it better anticipates vegetation and structural damage, whereas the street view retains an edge for power infrastructure. Within the town, forecast products and FEMA flood zones carry little discriminative signal: 99.8% of sampling points lie inside the Special Flood Hazard Area, the VE zone was less damaged than the AE zone, and FEMA-based street rankings are negatively correlated with observed damage (Spearman ρ = −0.23), whereas model-based rankings reach ρ = 0.74–0.79. Across the multi-community extent of Hurricane Ian (2022), the flood map regains a weak ranking signal (ρ = 0.47) that the embedding-based model nearly doubles (ρ = 0.82–0.83), and on the subset with pre-event street imagery, pre-event models recover 86–93% of a post-disaster oracle. When predicted severity conditions a fine-tuned diffusion model, the generated scenes preserve the depicted street and their severity calibration improves with predictor quality. An exploratory test on the 2025 Eaton Fire lowers recovery to 70%, which bounds the approach to hurricanes. The discriminative value of forecasts and flood maps is therefore scale-dependent, and foundation-model embeddings identify high-risk streets that regulatory flood maps cannot.

**Keywords:** Disaster preparedness; Street-view imagery; Geospatial foundation model; Damage prediction; FEMA flood zones; Risk prioritization; Diffusion model; GeoAI

# 1. Introduction

Hurricanes remain among the most destructive and costly hazards in the United States, and their impacts are highly uneven at fine spatial scales. Within a single coastal community, one street may lose most of its structures and tree canopy while an adjacent street suffers little more than scattered debris (Zhai & Peng, 2020; Yang et al., 2025). Effective preparedness, including pre-positioning inspection crews, prioritizing debris clearance routes, and communicating risk to residents, therefore requires knowledge of where damage is likely to concentrate before a storm arrives, rather than after it has passed (Lindell & Perry, 2012; Highfield et al., 2014). Three families of information currently inform such decisions. Operational forecast products issued by the National Hurricane Center (NHC) describe a storm's track, intensity, wind field, and potential surge at community to regional scales. Loss-estimation frameworks such as Hazus translate hazard intensity into expected damage for building inventories (Vickery et al., 2006). And regulatory flood-hazard maps, above all the Flood Insurance Rate Maps of the Federal Emergency Management Agency (FEMA) and, increasingly, property-level flood-risk scores from the First Street Foundation, are the most widely consulted references for deciding which neighborhoods are "at risk" before any event (Federal Emergency Management Agency, 2023; First Street Foundation, 2020). None of these products, however, is designed to answer the street-level questions that residents and local emergency managers ask most directly: which streets will be hit hardest, and what will a given street look like after the storm? Flood maps delineate the 1% and 0.2% annual-chance floodplains for insurance and land-use regulation, not the combined wind, surge, and treefall damage that a specific hurricane inflicts, and their known limitations include coarse or outdated delineations and the omission of pluvial and compound flooding (Wing et al., 2018; Pralle, 2019; Xian et al., 2015).

Street-view imagery (SVI) has emerged as a valuable data source for addressing such questions. It records the built and natural environment from a human perspective and captures details, such as facade conditions, roadside vegetation, utility poles, and debris, that are difficult to observe from overhead sensors (Biljecki & Ito, 2021; Kang et al., 2020). A growing body of work uses SVI to classify hurricane damage, to audit building vulnerability, and to detect change between images captured before and after an event (Zhai & Peng, 2020; Xue et al., 2024; Li et al., 2025; Yang et al., 2025). This literature, however, is predominantly retrospective. Models consume post-disaster imagery to describe damage that has already occurred, which supports response and recovery but cannot be applied during the preparedness phase, when post-disaster imagery does not yet exist. Recent generative approaches that synthesize post-disaster street views share the same constraint, because they are conditioned on post-event satellite observations (Yang et al., 2026).

At the same time, the information available before a hurricane has expanded considerably. Pre-disaster street-view archives document the visible vulnerability of streets and buildings; official NHC forecast products quantify the threat in near real time; public geospatial datasets describe structures, terrain, land cover, and flood zones; and geospatial foundation models now compress years of multi-sensor Earth observation into compact per-location embeddings that are available globally at 10-m resolution (Brown et al., 2025; Mai et al., 2024). Each source carries a plausible pre-event signal of vulnerability, but they differ in viewpoint, spatial and temporal resolution, and cost of acquisition. To our knowledge, no study has directly compared these sources for predicting street-level damage, quantified how close a purely pre-event system can come to an observer who sees the actual outcome, benchmarked such predictions against the flood-hazard maps that preparedness practice already uses, or examined whether the predictions can be translated into place-specific visual scenarios that support preparedness communication.

Answering these questions also requires attention to two classic problems of spatial analysis. The first is spatial dependence. Neighboring sampling points share unobserved conditions, so validation designs that split them at random overstate predictive skill (Roberts et al., 2017; Meyer & Pebesma, 2021); a pre-event damage model must therefore be evaluated on streets it has not seen. The second is scale. The pre-event sources differ by orders of magnitude in their native spatial support, from a single photograph and a 10-m pixel to forecast fields resolved at kilometers, and whether a variable discriminates between places depends on how much it varies across the units being compared. Both problems shape the design of this study, which validates every model on held-out street segments and examines how the value of each source changes between a single town and a multi-community region.

The objective of this study is to develop and evaluate a preparedness-oriented GeoAI framework that transforms multimodal pre-disaster information and hazard forecasts into anticipatory knowledge of street-level disaster impacts, including damage prediction, spatial risk prioritization, and post-disaster scenario visualization. The framework formulates street-level damage anticipation as a supervised learning problem with a strict data-use boundary. The system learns from the consequences of past disasters, so post-disaster imagery, severity labels, and scene descriptions may be used for training; at inference, however, its inputs are restricted to information available before the event. Specifically, the task maps pre-disaster street-view imagery, pre-event satellite embeddings, hurricane forecast products, and auxiliary geospatial context to three outputs: a predicted damage severity, fine-grained damage semantics, and a generated post-disaster street-view scenario. We develop and evaluate this framework on 2,556 co-located pairs of pre-disaster (2023) and post-disaster (2024) panoramas from Horseshoe Beach, Florida, which was severely affected by Hurricane Milton in 2024, a setting we previously used to study bi-temporal damage assessment (Yang et al., 2025). Because any single-event study risks encoding place-specific artifacts, the framework is further evaluated on two external events: Hurricane Ian (2022), using an independently collected and labeled dataset of 4,078 street-view samples across southwest Florida (Li et al., 2025), and the 2025 Eaton Fire in Altadena, California, as an exploratory test of transfer to a different hazard.

Three research questions guide the study.

RQ1. To what extent can post-disaster street-level damage be anticipated using information available before an event, including pre-disaster street-view imagery, Earth observation foundation-model embeddings, hazard forecasts, and auxiliary geospatial context?

RQ2. What complementary information do different pre-event data sources contribute to damage prediction, and how do their relative contributions vary across spatial scales, damage types, events, and hazards?

RQ3. To what extent can pre-event damage predictions support disaster preparedness by improving spatial risk prioritization relative to established flood-risk maps and by enabling calibrated, controllable visualization of potential post-disaster conditions?

We hypothesize that pre-event information recovers most of the discriminative power available from post-disaster imagery (RQ1); that overhead and street-level views carry complementary signals and that the value of forecast products depends on the spatial extent of the analysis (RQ2); and that learned predictions, especially those built on foundation-model embeddings, identify high-risk streets more accurately than regulatory flood zones and can be rendered into severity-calibrated scenario imagery (RQ3).

This research makes four contributions. First, it provides a leakage-audited, spatially cross-validated comparison of four pre-event information sources at street scale and shows that a 10-m satellite foundation-model embedding is the strongest single pre-event input, exceeding the pre-disaster photograph of the same location. Second, it identifies a pattern of view-specific competence, in which the overhead and street-level views anticipate different damage categories, and it shows that the predictive value of both forecast products and flood-hazard zones is conditional on the spatial extent of analysis. Third, it benchmarks pre-event damage predictions against FEMA flood zones on two hurricanes and shows that embedding-based risk rankings identify the most damaged streets where flood zones are uninformative or inverted, while adding flood zones to the model yields no measurable gain. Fourth, it introduces a predict-then-generate pipeline in which predicted severity conditions a diffusion model, together with an evaluation framework that decomposes generation error into components attributable to the predictor and to the conditioning channel, and it evaluates the full framework on three events, establishing in-domain depth on Hurricane Milton, cross-event reproducibility on Hurricane Ian, and a transfer boundary on the Eaton Fire.

The remainder of the article is organized as follows. Section 2 reviews research on street-view imagery for damage assessment, hurricane risk information and flood-hazard maps, geospatial foundation models, and generative disaster scene synthesis. Section 3 describes the study area and data sources. Section 4 presents the methodological framework stage by stage: prediction, validation design, scenario generation, aggregation and flood-map benchmarking, and cross-event validation. Section 5 reports the results organized by research question. Section 6 discusses implications, ethical considerations, and limitations, and Section 7 concludes.

# 2. Related work

## 2.1. Street-view imagery for disaster damage assessment

Street-view imagery offers a ground-level perspective that complements aerial and satellite observation. It has been widely used in urban analytics to measure the physical environment and human perceptions of place (Zhang et al., 2018a; Kang et al., 2020; Biljecki & Ito, 2021), and the growth of crowdsourced platforms such as Mapillary has broadened its availability beyond commercial providers (Mahabir et al., 2020; Neuhold et al., 2017). In disaster research, Zhai and Peng (2020) demonstrated that Google Street View imagery can support damage assessment after Hurricane Michael in Mexico Beach, Florida. Xue et al. (2024) combined street-view imagery with structured building attributes and wind speed in a multimodal network for post-hurricane building damage classification. Li et al. (2025) coupled street-view and very-high-resolution satellite imagery for cross-view geolocalization and damage mapping after Hurricane Ian. Yang et al. (2025) showed that pairing pre- and post-disaster street views in dual-channel networks built on pre-trained vision models substantially improves hyperlocal damage classification relative to post-disaster imagery alone.

These studies establish that street-level imagery carries rich damage information, but they share a retrospective orientation: post-disaster imagery is the model input. Pre-disaster imagery, when used, serves as a reference against which change is measured. The present study inverts the direction of inference. Post-disaster imagery is used only as a training target and evaluation reference, and the question becomes how much of the eventual damage is already legible in what can be observed before the event.

## 2.2. Hurricane risk information and forecast products

Hurricane risk is conventionally conceptualized as a function of hazard, exposure, and vulnerability (Cutter et al., 2003; Highfield et al., 2014). On the hazard side, the NHC issues forecast advisories with track and uncertainty cones, 34-, 50-, and 64-kt wind radii, wind-speed probability grids, tropical-storm-force wind arrival times, and Potential Storm Surge Flooding maps (National Hurricane Center, 2024). Exposure and vulnerability are typically represented by structure inventories such as the U.S. Army Corps of Engineers National Structure Inventory (U.S. Army Corps of Engineers, 2024), terrain, and land cover, and combined with hazard intensity through damage functions in loss-estimation models (Vickery et al., 2006; Federal Emergency Management Agency, 2022). Such products are central to evacuation and protective-action decisions (Morss et al., 2016; Lindell & Perry, 2012), yet their native resolution, from kilometers to tens of kilometers, is coarse relative to the variation in damage observed between adjacent streets. How much forecast information resolves at the scale of a single small community has rarely been quantified, and this study provides such a test.

## 2.3. Flood-hazard maps as preparedness references

For pre-event planning, the most widely used spatial reference is the FEMA National Flood Hazard Layer (NFHL), which delineates Special Flood Hazard Areas (SFHA) subject to the 1% annual-chance flood, distinguishes coastal zones with wave action (VE) from riverine or coastal zones without it (AE), and marks the 0.2% annual-chance and minimal-hazard zones (X) (Federal Emergency Management Agency, 2023). These maps govern mandatory flood-insurance purchase, building elevation requirements, and local land-use regulation, and they are routinely used by emergency managers and residents as a proxy for which areas are at risk (Blessing et al., 2017). Their limitations as damage predictors are well documented. Many maps are decades old, model only fluvial and coastal flooding, and omit pluvial and compound flooding, so that a large share of flood losses occurs outside the SFHA (Wing et al., 2018; Pralle, 2019; Blessing et al., 2017). Property-level alternatives such as the First Street Foundation Flood Model incorporate pluvial processes and climate projections and have revealed substantially larger exposed populations than the FEMA maps (First Street Foundation, 2020; Wing et al., 2022). Flood maps are also, by design, hazard maps for a single process. Hurricane damage at street level additionally reflects wind, treefall, debris transport, and the construction standards that the flood maps themselves induce: structures in VE zones must be elevated on open foundations, which can make the highest-hazard zone the better-protected one (Xian et al., 2015). Whether learned, multimodal pre-event predictions can identify high-risk streets more accurately than these regulatory maps has not been tested, and this study provides such a comparison on two hurricanes.

## 2.4. Geospatial foundation models for Earth observation

Foundation models trained on large volumes of Earth observation data aim to produce general-purpose representations that transfer to diverse downstream tasks with limited labels (Mai et al., 2024). Examples include masked-autoencoder models for multispectral and temporal satellite imagery such as SatMAE (Cong et al., 2022) and Prithvi (Jakubik et al., 2023). AlphaEarth Foundations extends this paradigm to an embedding field: it assimilates optical, radar, LiDAR, and other sources across time into 64-dimensional annual embeddings at 10-m resolution with global coverage, and it reports strong performance on land-cover and land-use mapping from sparse labels (Brown et al., 2025). Applications of such representations to disasters have focused on post-event mapping. Whether annual pre-event embeddings carry a signal of street-scale damage susceptibility, how that signal compares with a co-located ground-level photograph, and whether it adds to the information already encoded in regulatory flood zones, has not been examined.

## 2.5. Generative models for disaster scene synthesis

Diffusion models have become the dominant approach to image synthesis (Ho et al., 2020; Rombach et al., 2022). Instruction-guided editing models such as InstructPix2Pix (Brooks et al., 2023) and conditional-control architectures such as ControlNet (Zhang et al., 2023) make it possible to transform an input image according to a textual or structural condition while preserving its layout. In the disaster domain, Yang et al. (2026) synthesized post-disaster street views from post-event satellite imagery using generative vision models. Such pipelines are informative for response but depend on post-event observation. Visualizations of future environmental conditions have long been recognized as powerful, and potentially manipulative, tools for risk communication (Sheppard, 2005), which places a premium on evaluating whether generated imagery depicts the right amount of damage rather than whether it merely looks realistic. Classifier-based evaluation, such as the Classification Accuracy Score (Ravuri & Vinyals, 2019), provides one route to such evaluation by measuring how classifiers trained on real data respond to generated data. We adopt and extend this idea with independent severity probes, a no-change floor, and a retrieval baseline.

# 3. Study area and data

## 3.1. Primary study area: Hurricane Milton in Horseshoe Beach, Florida

Horseshoe Beach is a small Gulf Coast town in Dixie County, Florida. The study area covers approximately 1.4 km × 1.0 km (83.2955°W–83.2815°W, 29.4370°N–29.4457°N; Fig. 1). The town was heavily affected during the 2024 hurricane season, including by Hurricane Milton (AL142024). The primary dataset comprises 2,556 co-located street-view panorama pairs (5,112 images at 1024 × 512 pixels). Each pair consists of a pre-disaster capture from 2023 and a post-disaster capture from 2024 at the same location and heading. The dataset extends the bi-temporal collection described in Yang et al. (2025).

[FIGURE fig1_study_area.png | **Fig. 1.** Study area. (a) Horseshoe Beach, Florida, with the 2,556 street-view sampling points colored by human-perceived damage severity. (b) Best track of Hurricane Milton (AL142024); the star marks the study area.]

## 3.2. Damage labels and scene descriptions

Each image pair carries four types of annotation. The first is a three-level damage severity label (Mild: 657; Moderate: 1,196; Severe: 703) assigned by human annotators who viewed the post-disaster image against its pre-disaster counterpart. This human-perceived severity is the sole severity target and evaluation reference throughout the study. A label audit that joined the annotation workbook with the location metadata matched all 2,556 records without conflict; a second severity-like field present in early metadata was found to be inconsistent with the human labels and was removed from all source tables. The second annotation type comprises four numeric semantic damage scores (0–100) for trees, debris, buildings, and water. The third is a human-written scene description listing visible objects and damage. The fourth is a damage summary and pre/post contrast text generated by a large language model (LLM), which is used only for auxiliary analysis.

## 3.3. Pre-event information sources

### 3.3.1. Pre-disaster street-view imagery

The 2023 panoramas constitute the ground-level information source. They record the visible condition of buildings, roads, vegetation, and power infrastructure roughly one year before landfall.

### 3.3.2. NHC forecast products

We assembled the complete NHC forecast record for Milton as it was available before impact (National Hurricane Center, 2024). The record includes 23 advisory cycles of five-day forecast points, lines, and uncertainty cones, together with intermediate advisories; advisory-level initial and forecast wind radii (34, 50, and 64 kt); 24 cycles of the 5-km wind-speed probability grids (from 00 UTC 5 October to 18 UTC 10 October 2024); 46 tropical-storm-force wind arrival-time files; per-advisory Potential Storm Surge Flooding rasters; and 274 parsed peak-surge statements from public advisories. Post-event best-track data were retained for evaluation only.

### 3.3.3. Auxiliary geospatial context

Auxiliary context includes the National Structure Inventory (553 structures; occupancy type, foundation height, ground elevation, number of stories, and value), from which nearest-structure and 50-m aggregate features were derived for each sampling point (U.S. Army Corps of Engineers, 2024); USGS 3DEP elevation (0.86–4.19 m across samples; U.S. Geological Survey, 2023); NLCD 2023 tree canopy (0–40%), impervious fraction (0–88%), and land-cover class (Dewitz, 2024); and OpenStreetMap roads (71 segments), buildings, and water features, from which distances to the coastline, water bodies, and major roads were computed. Tract-level socioeconomic variables from the American Community Survey were also compiled, but because the town lies within a single census tract they are constant across samples and are used only as descriptive context.

### 3.3.4. Satellite foundation-model embeddings

AlphaEarth Foundations embeddings (Brown et al., 2025) were sampled at the 10-m pixel of each sampling point for calendar year 2023, aligned with the pre-disaster street imagery. The 2,556 points map to 908 unique pixels. Each sample is represented by two 64-dimensional vectors: the embedding of the pixel that contains the point, and the mean embedding of all pixels within a 30-m radius of the point (approximately 28 pixels). Because the neighborhood is centered on the exact sampling location rather than on a pixel, it distinguishes points that share a pixel: the 2,556 samples yield 1,891 distinct neighborhood vectors against 908 distinct point vectors. The 30-m radius was fixed before analysis rather than tuned; it roughly spans the street and the adjacent lots visible in a panorama and absorbs positional error in the street-view coordinates. Section 5.2 reports the contribution of the two components. Because the 2024 annual composite integrates post-landfall observations, extraction was restricted to pre-event years by an enforced leakage guard.

### 3.3.5. FEMA flood-hazard zones

To benchmark the framework against the reference most commonly used in pre-disaster planning, FEMA NFHL flood-hazard polygons were retrieved from the agency's public map service for the extents of both hurricane study areas (Federal Emergency Management Agency, 2023). Each sampling point was assigned the flood zone of the polygon containing it and classified into four ordered tiers: X with minimal flood hazard, X with 0.2% annual-chance hazard, AE (1% annual-chance zone without wave action), and VE (1% annual-chance coastal zone with wave action), together with the binary SFHA flag. In Horseshoe Beach, 1,968 sampling points (77.0%) fall in zone AE, 583 (22.8%) in zone VE, and 5 (0.2%) in zone X, so 99.8% of the town's streets lie inside the SFHA. Across the Hurricane Ian study area, 3,744 of 4,078 samples (91.8%) fall in zone AE, 44 in VE, 114 in the 0.2% zone, 132 in the minimal-hazard zone, and 44 in open water. The flood zones are used primarily as an external reference for risk prioritization (Section 4.5); in a secondary experiment they are also added as model features to test whether they contribute information beyond the other pre-event sources. The First Street Foundation property-level scores were not used because they are not openly redistributable, but the comparison protocol applies to them without modification.

## 3.4. External evaluation events

Hurricane Ian (2022) serves as the external hurricane validation event. We used the CVIAN dataset (Li et al., 2025), which contains 4,078 post-disaster street-view samples across southwest Florida with three-level severity labels mapped to Mild, Moderate, and Severe, under a spatial-block split (3,253 training, 410 validation, and 415 test samples). AlphaEarth embeddings were sampled for 2021, the last complete annual embedding before Ian's landfall in September 2022; later years were treated only as leakage probes. Event-specific NHC forecast features, environmental context, and FEMA flood zones were constructed with the same procedures as for Milton. To obtain a pre-event ground-level source, we searched Mapillary for images captured before 28 September 2022 within 50 m of each sample and scored candidates by distance, heading difference, and image age. The search recovered 886 matched pre-event images (21.7% coverage), with a median match distance of 4.97 m and a median heading difference of 1.73°. As shown in Section 5.6, this coverage is biased toward lightly damaged areas, so results on the matched subset are always reported alongside the full-set results.

The 2025 Eaton Fire in Altadena, California, serves as an exploratory cross-hazard case. The dataset provides structure-level labels in three classes (no or trace damage, repairable damage, and destroyed) under fixed evaluation roles (6,755 model-fitting, 1,284 model-validation, and 5,484 spatial-confirmation samples), with a strongly under-represented middle class. AlphaEarth embeddings were sampled for 2024, and a Mapillary search for images captured before the ignition on 7 January 2025 matched 2,244 of 13,523 samples (16.6%). Because structure-level burn severity depends on defensible space, adjacent vegetation, construction materials, and fire progression, the Eaton case is used to delimit the transferability of the framework rather than to extend its claims.

## 3.5. Data-use boundary

Table 1 summarizes how each data type is used. Learning from historical post-disaster outcomes is compatible with the preparedness setting; the binding constraint, verified programmatically, is that no post-event observation enters inference.

**Table 1.** Data-use boundary of the framework.

| Data type | Training | Inference | Evaluation |
| --- | --- | --- | --- |
| Pre-disaster street-view imagery | Input | Input | Change reference |
| Pre-event NHC forecast products | Input | Input | Scenario interpretation |
| Auxiliary geospatial context | Input | Input | Stratified evaluation |
| AlphaEarth embeddings (pre-event years only) | Input | Input | Leakage-guarded |
| FEMA flood-hazard zones | Input (augmentation test only) | Input (augmentation test only) | Prioritization reference |
| Observed post-disaster street view | Generation target | Not used | Ground truth |
| Damage severity labels | Supervision | Not used | Ground truth |
| Human scene descriptions | Semantic supervision | Not used | Semantic reference |
| LLM-generated descriptions | Auxiliary supervision | Not used | Auxiliary analysis |
| Best track (post-event) | Excluded | Excluded | Evaluation only |

# 4. Methodology

## 4.1. Framework overview

Fig. 2 presents the framework. Four families of pre-event information, namely pre-disaster street-view imagery, AlphaEarth embeddings, NHC forecast products, and geospatial context, enter Stage A (prediction), which estimates damage severity in three classes, fine-grained damage semantics in seven categories, and four continuous semantic damage scores (RQ1 and RQ2). Every Stage A model is evaluated under the spatial validation design of Section 4.3. Stage A feeds two downstream stages. In Stage B (generation), an image-editing diffusion model transforms the pre-disaster panorama into a post-storm scenario according to a severity-encoded instruction that, at deployment, is selected by the Stage A prediction (RQ3). In Stage C (aggregation), point-level class probabilities are pooled to street segments to produce risk maps and ranked inspection lists, which are benchmarked against FEMA flood zones and terrain heuristics (RQ3). Post-disaster imagery, severity labels, and scene descriptions supervise training only, and the discriminative stage is further evaluated on Hurricane Ian and the Eaton Fire (Section 4.6).

[FIGURE fig2_method.png | **Fig. 2.** Methodological framework. Four pre-event inputs feed Stage A, which predicts damage severity under cross-validation grouped by street segment. Stage A's predictions condition the scenario generator in Stage B and are aggregated to street segments in Stage C, where they are benchmarked against FEMA flood zones. Post-disaster images and labels supervise training only; Stage A is further validated on Hurricane Ian and the Eaton Fire.]

Formally, let **x**~i~ denote the pre-event feature vector of sampling point *i*, composed of street-view features **z**~i~^SV^, satellite embedding features **z**~i~^AE^, hazard features **h**~i~, and context features **c**~i~. The prediction stage estimates class probabilities for severity *y*~i~ ∈ {Mild, Moderate, Severe}:

[EQUATION \hat{\mathbf{p}}_i = f(\mathbf{x}_i), \quad \mathbf{x}_i = [\mathbf{z}_i^{SV}, \mathbf{z}_i^{AE}, \mathbf{h}_i, \mathbf{c}_i] | (1)]

where *f* is trained on historical outcomes. The generation stage produces a post-disaster scenario image from the pre-disaster panorama *I*~i~^pre^:

[EQUATION \hat{I}_i^{post} = G(I_i^{pre}, \pi(\hat{y}_i)), \quad \hat{y}_i = \mathrm{argmax}_{c} \, \hat{p}_{ic} | (2)]

where π maps a severity class to a textual instruction and *G* is the diffusion model.

## 4.2. Stage A: feature representation and damage prediction

Each sample combines four groups of features. Image features comprise handcrafted color and texture statistics, used as a sanity baseline, and frozen DINOv2 ViT-B/14 embeddings (Oquab et al., 2024). Panoramas were resized to 224 × 448 pixels to preserve the 2:1 aspect ratio, and the normalized class token and the mean of the patch tokens were concatenated into a 1,536-dimensional vector. Hazard features include distance to the forecast track, coverage by the forecast cone and the 34-, 50-, and 64-kt wind radii, wind-speed probabilities, peak-surge aggregates, and point-sampled inundation categories. Context features include National Structure Inventory attributes, elevation, NLCD variables, and OpenStreetMap distances. Overhead features are the 128-dimensional AlphaEarth representation described in Section 3.3.4. In the flood-map augmentation experiment, the FEMA zone tier and SFHA flag are appended as two additional context features.

Class-balanced logistic regression and random forests (Breiman, 2001), preceded by median imputation and, for logistic regression, standardization, were compared across feature sets: hazard only, handcrafted image features, deep pre-disaster image features, environmental context, AlphaEarth embeddings, and their combinations (Pedregosa et al., 2011). Two reference models frame the results. The oracle is the same classifier trained on deep features of the post-disaster image; it represents what an observer of the actual outcome could discriminate and is itself bounded by label noise. The retrieval baseline assigns each sample the majority label of its three nearest neighbors in the pre-disaster embedding space and represents a system that matches historical visual analogs without learning a decision function. As an additional check on the oracle, a ResNet-50 (He et al., 2016) was fine-tuned end to end on real post-disaster images.

The four semantic damage scores were modeled with ridge and random-forest regression. The seven damage-semantic categories (fallen trees, structural damage, debris, power infrastructure, flooding, road blockage, and accessibility) were weakly labeled with negation-aware keyword rules applied to the human scene descriptions. The LLM-generated descriptions were not used for labeling because they mention damage vocabulary in more than 99% of samples regardless of severity and are therefore not discriminative. Categories with fewer than five positive out-of-fold (OOF) samples were excluded from evaluation. Feature contributions were assessed by family-wise permutation importance (Fisher et al., 2019), in which all columns belonging to a feature family are permuted jointly and the resulting drop in macro-F1 is recorded.

## 4.3. Validation design: leakage control and spatial cross-validation

Two forms of leakage were controlled. Temporal leakage was prevented by a column-prefix filter that excludes all retrospective best-track variables from every model input, backed by an automated regression test. This control is consequential: in an early run, three best-track columns entered the hazard feature set and inflated its macro-F1 from 0.31 to 0.43, and all results reported here are from the corrected pipeline. Spatial leakage, which arises because nearby observations share unobserved conditions (Roberts et al., 2017; Meyer & Pebesma, 2021), was controlled with five-fold grouped cross-validation in which samples were grouped by their nearest OpenStreetMap street segment (45 segments), so that no segment, and no image pair, spans training and test folds. We report the per-fold macro-F1 (mean ± standard deviation) and pooled OOF metrics. A fixed group-level split (1,789 training, 383 validation, and 384 test samples) was retained for training and evaluating the generation model.

## 4.4. Stage B: severity-conditioned scenario generation and its evaluation

Scenario generation fine-tunes InstructPix2Pix (Brooks et al., 2023), built on Stable Diffusion 1.5 (Rombach et al., 2022), on the 1,789 training pairs at 512 × 256 pixels for 12,000 steps with a 5% conditioning-dropout rate. Because Milton's forecast is spatially constant across the town, the storm scenario enters as a global instruction rather than as a spatially varying condition. Two variants were trained. The unconditioned variant uses a single instruction describing Milton's forecast conditions (e.g., 95-kt winds, hurricane-force wind field, and storm surge up to 15 ft). The severity-conditioned variant uses three instructions that differ only in the severity clause (e.g., "with MILD damage: vegetation and buildings mostly intact, scattered small debris only, roads passable"). During training, the instruction is indexed by the ground-truth label; at deployment, it is indexed by the Stage A prediction. Generation for held-out samples uses only pre-event inputs.

Each generated image was compared with the observed post-disaster image and with two reference candidates: the copied pre-disaster image, which represents a no-change floor, and the real post-disaster image of the retrieval neighbor, which represents a no-learning baseline. Evaluation covered four dimensions. Place preservation was measured by the structural similarity index (SSIM; Wang et al., 2004) and the learned perceptual image patch similarity (LPIPS; Zhang et al., 2018b). Severity consistency was measured by two independent probes trained on real post-disaster imagery, a frozen DINOv2 linear probe and the fine-tuned ResNet-50, by comparing the severity read from the generated image with the ground-truth label. Semantic consistency was measured by per-category probes. Controllability was measured by the probe-read severity of a stratified subset of 99 test streets generated under four instructions, including two out-of-distribution intensity wordings referring to Category 1 and Category 5 hurricanes.

## 4.5. Stage C: aggregation and benchmarking against flood-hazard maps

Decision utility was evaluated by aggregating OOF predictions to street segments. For segment *k* with sample set *S*~k~, the predicted segment risk is the mean expected severity (Eq. 3)

[EQUATION \hat{r}_k = \frac{1}{|S_k|} \sum_{i \in S_k} \sum_{c=0}^{2} c \, \hat{p}_{ic} | (3)]

where *c* = 0, 1, 2 encodes Mild, Moderate, and Severe. Predicted risks were compared with observed mean severity for the 40 segments with at least five samples using the Spearman rank correlation, top-k hit rates, and the Jaccard index of the top-20% hotspot sets.

Three families of reference rankings were compared with the model rankings. The first comprises two heuristics commonly used in practice, ranking by low elevation and by low foundation height. The second, and the principal benchmark, is the FEMA flood-hazard map, operationalized in two ways that mirror how practitioners read it: the share of a segment's sampling points inside the SFHA, and the mean zone tier (X-minimal = 0, X-0.2% = 1, AE = 2, VE = 3), with a three-tier rule (X → Mild, AE → Moderate, VE → Severe) used for point-level classification metrics. The third is the flood-map augmentation experiment, in which the FEMA tier and SFHA flag are appended to each pre-event feature set and the grouped cross-validation is repeated, so that the marginal information of the flood map given the other sources can be measured. The same protocol was applied to Hurricane Ian at the scale of its 0.005° spatial blocks (166 blocks with at least five samples), and to the Mapillary-matched Ian subset (74 blocks), where a same-fold post-disaster oracle is available. Because the FEMA benchmark is a separate experiment that does not require the image backbone, its model rows were re-estimated from the overhead, hazard, and context features under the identical five-fold grouped design; they differ from the corresponding rows of the main experiment by less than 0.01 macro-F1.

## 4.6. Cross-event validation

For the external events, the prespecified probes are class-balanced logistic regressions; random forests are reported as audits because they overfit both external training sets. The principal metric is the recovery ratio (Eq. 4),

[EQUATION R = \frac{F1_{pre}}{F1_{post}} | (4)]

where F1~pre~ is the macro-F1 of the pre-event model and F1~post~ is that of the event's post-disaster image baseline. Uncertainty was estimated with 2,000 bootstrap resamples (Efron & Tibshirani, 1993) drawn both over test samples and over spatial blocks; the latter is the more defensible scheme under spatial dependence. For the Ian Mapillary-covered subset, the Milton protocol was repeated without modification: five-fold grouped cross-validation by spatial block, with all models, including a post-disaster image oracle, fitted within the subset. To assess the effect of coverage bias, OOF predictions were additionally reweighted to the label distribution of the full Ian dataset, and a block-level ranking analysis mirroring Section 4.5 was performed.

# 5. Results

## 5.1. RQ1: How much street-level damage is anticipatable from pre-event information

Table 2 reports severity classification under five-fold grouped cross-validation. The best pre-event model, which combines all pre-event sources with the AlphaEarth embedding, attains a macro-F1 of 0.599, or 93% of the post-disaster oracle (0.646). The oracle is itself limited by label noise: a ResNet-50 fine-tuned end to end on real post-disaster images reaches only 0.659 on the held-out test split (per-class F1 of 0.47, 0.68, and 0.83), which places the attainable ceiling for this dataset in the mid-0.6 range. The pre-event model therefore approaches the practical ceiling of the task rather than an idealized one.

**Table 2.** Severity classification under five-fold spatially grouped cross-validation. Macro-F1 is reported as fold mean ± standard deviation for the best model per feature set; per-class F1 is pooled out-of-fold.

| Feature set | Model | Macro-F1 | Balanced accuracy | Per-class F1 (Mild / Moderate / Severe) |
| --- | --- | --- | --- | --- |
| Hazard only (forecast time) | RF | 0.305 ± 0.052 | 0.325 | 0.27 / 0.39 / 0.27 |
| FEMA flood zone only | RF | 0.239 ± 0.065 | 0.378 | 0.19 / 0.14 / 0.48 |
| Handcrafted image features | RF | 0.502 ± 0.090 | 0.504 | 0.49 / 0.61 / 0.48 |
| Retrieval, 3-NN on pre-image embeddings | — | 0.563 (OOF) | 0.552 | 0.53 / 0.62 / 0.54 |
| Deep pre-image (DINOv2) | RF | 0.564 ± 0.121 | 0.554 | 0.54 / 0.68 / 0.56 |
| Deep pre-image + environment | RF | 0.568 ± 0.116 | 0.559 | 0.54 / 0.68 / 0.57 |
| Deep pre-image + environment + hazard | RF | 0.569 ± 0.110 | 0.560 | 0.54 / 0.68 / 0.57 |
| AlphaEarth only (10 m, 2023) | RF | 0.597 ± 0.073 | 0.585 | 0.55 / 0.69 / 0.65 |
| Deep pre-image + AlphaEarth | RF | 0.588 ± 0.115 | 0.576 | 0.56 / 0.70 / 0.62 |
| All pre-event sources + AlphaEarth | RF | 0.599 ± 0.110 | 0.584 | 0.57 / 0.71 / 0.62 |
| Oracle: deep post-disaster image | RF | 0.646 ± 0.095 | 0.634 | 0.48 / 0.74 / 0.79 |

Four patterns emerge. First, the overhead foundation-model embedding is the strongest single pre-event input. The 10-m AlphaEarth embedding alone reaches 0.597, exceeding both the 1,536-dimensional street-view features (0.564) and the combination of street view, environment, and hazard features (0.569), and it has the smallest fold-to-fold variation of any feature set (± 0.073). Its advantage is largest for the Severe class (F1 of 0.65 versus 0.56). Second, among ground-level inputs, deep frozen features outperform handcrafted statistics by approximately six points, and adding environmental and hazard features to the pre-disaster image changes macro-F1 by less than one point, indicating that visible vulnerability cues dominate the ground-level signal. Third, the retrieval baseline nearly matches the trained street-view classifier (0.563 versus 0.564), showing that historical visual analogs carry most of the street-view signal; this sets a demanding reference for the generation stage. Fourth, the two references on which preparedness practice currently relies perform at or below chance within the town. Forecast-time hazard features reach a macro-F1 of 0.305 (balanced accuracy of 0.325 against a chance level of 0.333): within a single 1.4-km town affected by one storm, 44 of the 48 hazard variables are constant across samples, and the only varying forecast-time variable, distance to the forecast track, spans 0.7 km of a 168-km distance. The FEMA flood-zone tier performs worse still (0.239), because the zones partition the town into only two populated classes whose ordering does not follow observed damage (Section 5.3). Forecast products and flood maps therefore act as global conditions for the community rather than as within-community discriminators. As shown in Section 5.6, both results change when the analysis extent spans multiple communities.

## 5.2. RQ2: Complementary information across viewpoints, damage types, and drivers

Table 3 reports the anticipatability of fine-grained damage categories from pre-event street-view features. Fallen trees are the most anticipatable category (AUC = 0.604), consistent with the mechanism that tree exposure is directly visible before the storm. Structural damage and debris are weakly anticipatable, and power-infrastructure damage is close to chance. Flooding and road blockage are too rare in the human descriptions of this event to be evaluated. Regression of the continuous semantic scores corroborates this pattern: with deep features, every target attains a positive OOF R² (buildings 0.30, debris 0.29, trees 0.29, and water 0.13), whereas handcrafted features yield negative R² for all targets.

**Table 3.** Anticipatability of fine-grained damage semantics from pre-event street-view features (human-description reference; grouped cross-validation, out-of-fold).

| Category | Prevalence | AUC | Average precision | Interpretation |
| --- | --- | --- | --- | --- |
| Fallen trees | 0.19 | 0.604 | 0.269 | Most anticipatable |
| Structural damage | 0.38 | 0.556 | 0.449 | Weakly anticipatable |
| Debris | 0.81 | 0.541 | 0.821 | Weak (high base rate) |
| Power infrastructure | 0.45 | 0.507 | 0.458 | Not anticipatable |
| Flooding | 0.012 | — | — | Too rare to evaluate |
| Road blockage / accessibility | ≤ 0.004 | — | — | Too rare to evaluate |

The two viewpoints differ in which damage types they anticipate. The 10-m AlphaEarth embedding outperforms the street-view probe for fallen trees (AUC of 0.623 versus 0.604) and structural damage (0.613 versus 0.556), whereas the street view retains the only category whose evidence is visible exclusively from the ground, namely power infrastructure (0.507 versus 0.489; Fig. 3b). For continuous scores, the embedding alone reaches OOF R² values of 0.213, 0.168, and 0.160 for buildings, debris, and trees, roughly four-fifths of the street-view performance without any street-level input. The overhead and ground views therefore exhibit view-specific competence rather than a strict ranking.

The two components of the AlphaEarth representation contribute jointly. Under the re-estimation protocol of the flood-map benchmark (Section 4.5), the point embedding alone reaches a macro-F1 of 0.577 ± 0.085, the 30-m neighborhood mean alone 0.570 ± 0.092, and their combination 0.590 ± 0.075. The gain from combining them is small relative to fold-to-fold variation, so the result supports using both components but does not show that 30 m is the optimal radius.

Permutation importance clarifies the drivers (Fig. 3a). In a logistic probe on all pre-event features without AlphaEarth (baseline macro-F1 of 0.496), permuting the 1,536 image dimensions reduces macro-F1 by 0.154 ± 0.048, whereas permuting elevation (+0.001), hazard (−0.004), land cover (−0.005), or National Structure Inventory features (−0.009) has no appreciable effect. Environmental and structural features are individually predictive (macro-F1 of 0.546 when used alone) but redundant given the image, indicating that pre-disaster visual cues subsume the tabular context at the point level. When the AlphaEarth features are added, permuting its 128 dimensions reduces macro-F1 by 0.046 ± 0.025, the largest effect of any non-image family. A plausible physical interpretation is that an annual 10-m embedding integrates a year of multi-sensor observation of vegetation structure, impervious surface, and surface moisture, all of which relate to treefall and surge exposure and cannot be captured by a single facade-facing photograph.

[FIGURE fig3_importance.png | **Fig. 3.** Model explanation. (a) Family-wise permutation importance in the pre-event model (drop in macro-F1 when a feature family is permuted; error bars show one standard deviation across folds). (b) Out-of-fold ROC-AUC of damage-semantic categories predicted from pre-event street-view features (black) and from the 10-m AlphaEarth embedding (blue); the dashed line marks chance.]

Because the NHC Potential Storm Surge Flooding rasters are the only forecast product with sub-community spatial structure, we additionally sampled the per-advisory rasters at all 2,556 locations. The pre-landfall advisories 05–15, which were available during the preparedness lead time, fully cover the town, whereas the final advisory's raster window shifted toward Tampa Bay and excludes it. The sampled categories peak at level 1 (up to 1 ft at 10% exceedance) at only 54–85 points depending on the advisory, and 97% of the town falls in a single class. Adding surge features changes macro-F1 from 0.305 to 0.319 for the hazard-only model, from 0.546 to 0.552 for the environment-only model, and from 0.569 to 0.561 for the combined model, all within fold-to-fold variation. Even the most spatially resolved forecast product therefore adds no street-level discrimination within this community. The contribution of the pre-event sources across events and hazards, which completes RQ2, is reported in Section 5.6.

## 5.3. RQ3a: Spatial risk prioritization relative to FEMA flood-hazard maps

Table 4 and Fig. 4 evaluate whether point predictions support inspection prioritization. The AlphaEarth-augmented model ranks the 40 evaluable segments at a Spearman correlation of 0.79 with observed mean severity and identifies eight of the ten most damaged segments. The overhead-only model reaches ρ = 0.74 without any street-level input, which indicates that a usable inspection-priority map can be produced before any street-view survey wherever AlphaEarth coverage exists. In contrast, the low-elevation heuristic is negatively correlated with observed damage (ρ = −0.16). Within this uniformly low-lying town (0.9–4.2 m), elevation does not act as a damage proxy, so equating low elevation with high risk would misdirect inspection resources. Ranking by low foundation height performs better (ρ = 0.46) but remains well below the model-based rankings.

**Table 4.** Street-segment risk ranking compared with observed damage (40 segments with at least five samples).

| Ranking method | Spearman ρ | Top-5 hit rate | Top-10 hit rate | Top-20% hotspot Jaccard |
| --- | --- | --- | --- | --- |
| Model: street view + environment + hazard (OOF) | 0.770 | 0.60 | 0.70 | 0.60 |
| Model: all pre-event sources + AlphaEarth (OOF) | 0.792 | 0.60 | 0.80 | 0.60 |
| Model: AlphaEarth only (OOF) | 0.739 | 0.60 | 0.70 | 0.60 |
| Heuristic: low elevation | −0.159 | 0.00 | 0.00 | 0.00 |
| Heuristic: low foundation height | 0.465 | 0.20 | 0.50 | 0.33 |
| FEMA: share of segment inside SFHA | −0.229 | 0.00 | 0.30 | 0.14 |
| FEMA: mean flood-zone tier | −0.270 | 0.00 | 0.00 | 0.00 |

[FIGURE fig4_segment_maps.png | **Fig. 4.** Street-segment decision utility for the 40 evaluable segments. (a) Observed mean severity. (b) Out-of-fold expected severity from the pre-event model with AlphaEarth, environmental, and hazard features, re-estimated as in Table 5 (ρ = 0.77). (c) Low-elevation heuristic. (d) FEMA flood-zone tier. In (c) and (d), darker gray marks higher claimed risk. ρ is the Spearman correlation with observed mean severity.]

The FEMA flood-hazard map, the reference most widely used for pre-disaster preparedness, performs no better than the terrain heuristic within the town (Table 4, Table 5, and Fig. 5). Two properties of the map explain this result. First, it provides almost no spatial contrast: 99.8% of sampling points, and every one of the 40 evaluable segments, lie inside the SFHA, so the SFHA share is essentially constant and the only within-town contrast is between zones AE and VE. Second, that contrast runs opposite to observed damage. Streets in zone VE, nominally the highest-hazard zone, experienced a mean severity of 0.74 on the 0–2 scale, with 11.5% of samples rated Severe, whereas streets in zone AE experienced a mean severity of 1.10, with 32.2% rated Severe (Fig. 5b). At point level, the zone tier is negatively associated with severity (Spearman ρ = −0.21, p < 10⁻²⁶; AUC for the Severe class of 0.41), and a three-tier classification rule (X → Mild, AE → Moderate, VE → Severe) reaches a macro-F1 of 0.225. At segment level, ranking by mean zone tier yields ρ = −0.27 and places none of the ten most damaged segments in its top ten. The inversion is consistent with the regulatory function of the map rather than with a mapping error. Structures nearest to the VE-zone sampling points have a mean foundation height of 5.8 ft compared with 3.9 ft in zone AE, the VE streets have no NLCD tree canopy whereas the AE streets average 3.7%, and the impervious fraction is higher along the waterfront (60% versus 46%). The VE designation thus coincides with elevated, open-foundation construction and little vegetation, and the damage mechanisms that dominated in Horseshoe Beach, treefall and debris in the vegetated interior, concentrated in zone AE. A flood map captures surge exposure in a hypothetical 1% event; it does not capture the vegetation structure and construction standards that determined where Milton's street-level damage actually occurred.

**Table 5.** FEMA flood-zone benchmark under five-fold spatially grouped cross-validation (point-level macro-F1, fold mean ± SD) and segment- or block-level risk ranking (Spearman ρ with observed mean severity; top-20% hotspot Jaccard). Model rows are re-estimated from the overhead, hazard, and context features for this experiment (Section 4.5); FEMA features are the zone tier and SFHA flag.

| Feature set or ranking source | Milton: macro-F1 | Milton: segment ρ (n = 40) | Milton: Jaccard | Ian: macro-F1 | Ian: block ρ (n = 166) | Ian: Jaccard |
| --- | --- | --- | --- | --- | --- | --- |
| FEMA flood zone (tier + SFHA) only | 0.239 ± 0.065 | −0.27 (tier) / −0.23 (SFHA share) | 0.00 / 0.14 | 0.251 ± 0.050 | 0.42 (tier) / 0.47 (SFHA share) | 0.14 / 0.12 |
| Hazard (forecast) only | 0.305 ± 0.052 | — | — | 0.445 ± 0.024 | 0.60 | 0.38 |
| Hazard + FEMA | — | — | — | 0.446 ± 0.026 | 0.64 | 0.38 |
| Environment + hazard (tabular) | 0.556 ± 0.081 | 0.74 | 0.60 | — | — | — |
| Environment + hazard + FEMA | 0.546 ± 0.080 | 0.74 | 0.60 | — | — | — |
| AlphaEarth only | 0.590 ± 0.075 | 0.75 | 0.78 | 0.534 ± 0.026 | 0.82 | 0.47 |
| AlphaEarth + FEMA | 0.588 ± 0.075 | 0.75 | 0.78 | 0.536 ± 0.027 | 0.82 | 0.50 |
| AlphaEarth + environment + hazard | 0.603 ± 0.083 | 0.77 | 0.78 | 0.535 ± 0.024 | 0.83 | 0.47 |
| AlphaEarth + environment + hazard + FEMA | 0.601 ± 0.080 | 0.77 | 0.78 | 0.540 ± 0.021 | 0.83 | 0.50 |

[FIGURE fig5_fema.png | **Fig. 5.** FEMA flood-hazard zones compared with observed damage and model-based risk rankings. (a) Horseshoe Beach sampling points colored by observed severity over NFHL zones AE and VE; 99.8% of points lie inside the Special Flood Hazard Area. (b) Observed severity composition by flood zone for Hurricane Milton and Hurricane Ian (zones with at least 20 samples); labels give the Severe share. (c, d) Spearman correlation between observed mean severity and rankings derived from the FEMA map (gray) or from pre-event models (blue), including models with flood zones added as features, for the 40 Milton street segments and the 166 Ian spatial blocks.]

The flood-map augmentation experiment confirms that the map adds no information beyond the other pre-event sources. Appending the FEMA tier and SFHA flag to the tabular environment-and-hazard features lowers macro-F1 from 0.556 to 0.546, appending them to AlphaEarth changes it from 0.590 to 0.588, and appending them to the full non-image stack changes it from 0.603 to 0.601; all differences lie well within fold-to-fold variation, and the segment rankings are unchanged (ρ = 0.75–0.77; hotspot Jaccard of 0.78 against 0.00–0.14 for the FEMA rankings). The embedding-based model and the flood map therefore are not interchangeable sources of the same signal: the model recovers the within-community gradient of damage, including the fact that the vegetated AE interior was more vulnerable than the elevated VE waterfront, which the map by construction cannot express.

Section 5.6 reports the corresponding comparison on Hurricane Ian, where the flood map regains a positive but weak ranking signal at multi-community extent and the model nearly doubles it.

## 5.4. RQ3b: Scenario generation, place fidelity, and severity calibration

Table 6 and Fig. 6 summarize the generation results on the held-out test split. Generated scenarios are perceptually closest to the observed post-disaster images (LPIPS of 0.369–0.393 and SSIM of 0.461–0.467) while depicting the correct street. The retrieval baseline attains a competitive severity score but shows a different location, which defeats the purpose of place-specific preparedness communication.

**Table 6.** Generation evaluation on the test split (n = 384). Severity consistency is the macro-F1 of the DINOv2 probe applied to each candidate image.

| Candidate | LPIPS ↓ | SSIM ↑ | Severity consistency ↑ |
| --- | --- | --- | --- |
| Copied pre-disaster image (no-change floor) | 0.454 | 0.399 | 0.097 |
| Retrieval neighbor's real post-disaster image | 0.393 | 0.442 | 0.516 |
| Generated, unconditioned | 0.369 | 0.467 | 0.313 |
| Generated, conditioned on predicted severity (street-view predictor) | 0.393 | 0.463 | 0.366 |
| Generated, conditioned on predicted severity (AlphaEarth predictor) | 0.391 | 0.462 | 0.396 |
| Generated, conditioned on ground-truth severity | 0.392 | 0.461 | 0.483 |

[FIGURE fig6_generation.png | **Fig. 6.** Qualitative results for five held-out streets spanning the severity range (columns). Rows show the pre-disaster input, the observed post-disaster image, the unconditioned generation, the generation conditioned on ground-truth severity, and the generation conditioned on predicted severity. All generated rows use only pre-event inputs.]

The two independent probes agree that the unconditioned model under-represents damage (DINOv2 probe: 0.313; ResNet-50 probe: 0.289, compared with 0.659 on real images). The ResNet-50 confusion matrix shows that the error is directional: 139 of 207 Moderate samples and 64 of 112 Severe samples are rendered as Mild. With a constant instruction, the generator regresses toward the mildest plausible rendering. The probes themselves behave as expected, reading 365 of 384 copied pre-disaster images as Mild.

Severity conditioning corrects this bias. Conditioning on the ground-truth severity raises severity consistency from 0.313 to 0.483, a relative improvement of 54%, without loss of place fidelity. The deployable pipeline, in which the instruction is selected by OOF predictions, reaches 0.366 with the street-view predictor and 0.396 with the AlphaEarth predictor; the latter also yields the best place fidelity among the predicted configurations. These configurations form an error ladder (Fig. 7): 0.31 for unconditioned generation, 0.37 and 0.40 for the two predictors, 0.48 for ground-truth conditioning, and 0.65 for the real-image ceiling. Each gap can be attributed to a specific component. The gap between predicted and ground-truth conditioning reflects predictor error, and over the tested range the transfer from classifier to generator is approximately one to one: a 2.9-point improvement in classifier macro-F1 (0.569 to 0.597) yields a 3.0-point improvement in generation severity consistency. The remaining gap between ground-truth conditioning and the real-image ceiling reflects the limited expressiveness of three coarse severity instructions. All configurations were run once under the same protocol and random seed.

[FIGURE fig7_error_ladder.png | **Fig. 7.** The generation error ladder: severity consistency (DINOv2 probe macro-F1, test split, n = 384) of copied pre-disaster images, unconditioned generation, generation conditioned on severity predicted from street view or from AlphaEarth, generation conditioned on ground-truth severity, and real post-disaster images. The dashed line marks the retrieval baseline (0.516).]

Semantic consistency, measured as per-category probe F1 for the generated image, the copied pre-disaster image, and the retrieval neighbor, shows that generation performs best for fallen trees (0.32, 0.23, and 0.20) and power infrastructure (0.52, 0.16, and 0.42), whereas retrieval holds a slight advantage for debris (0.82, 0.69, and 0.86). For structural damage (0.33, 0.58, and 0.30), the copied pre-disaster image scores highest, an artifact of a high-prevalence probe that tends to read intact scenes as damaged; this case illustrates why probe-based metrics require human validation.

## 5.5. RQ3c: Scenario controllability

An interactive preparedness tool must be able to show the same street under different hypothetical conditions. Table 7 and Fig. 8 report the probe-read severity of the same 99 streets generated under four instructions. The trained severity instructions span nearly the full range: under the Mild instruction, all 99 streets are read as Mild, and under the Severe instruction, 85 are read as Severe. The two unseen intensity wordings, referring to Category 1 and Category 5 hurricanes, produce a monotonic response with a compressed dynamic range (mean severity of 0.43 and 0.65 on a 0–2 scale). The instruction space therefore generalizes beyond the trained tokens, although explicit intensity conditioning during training would be required for fully calibrated hypothetical scenarios.

**Table 7.** Probe-read severity of the same 99 test streets under four hypothetical instructions.

| Instruction | Mild / Moderate / Severe | Mean severity (0–2) |
| --- | --- | --- |
| Severity: Mild (trained) | 99 / 0 / 0 | 0.000 |
| Category 1 hurricane (unseen wording) | 60 / 35 / 4 | 0.434 |
| Category 5 hurricane (unseen wording) | 46 / 42 / 11 | 0.646 |
| Severity: Severe (trained) | 1 / 13 / 85 | 1.848 |

[FIGURE fig8_controllability.png | **Fig. 8.** Scenario controllability. (a) Probe-read severity of the same 99 stratified test streets generated under each of four instructions. (b) Mean probe-read severity per instruction on the 0–2 scale; the two unseen intensity wordings respond monotonically with a compressed range.]

## 5.6. Cross-event and cross-hazard validation: scale, events, and hazards

Table 8 and Fig. 9 compare the pre-event AlphaEarth probe with each event's post-disaster image baseline. On Hurricane Ian, the AlphaEarth probe reaches a macro-F1 of 0.569 [95% CI: 0.520–0.614 by sample; 0.443–0.673 by spatial block], recovering 87.5% of an independently trained post-disaster street-view baseline (0.650). The recovery ordering across events (92.5%, 87.5%, and 70.4%) holds under bootstrap uncertainty. The wide block-level interval for Ian reflects the fixed test split, which spans only six spatial blocks; this motivates the protocol-matched analysis below. Adding Ian hazard features raises the fixed-split probe to 0.584 (89.8% recovery), a first indication that forecast features behave differently at a multi-community extent.

**Table 8.** Pre-event AlphaEarth probe compared with each event's post-disaster image baseline. Bootstrap 95% confidence intervals (2,000 resamples) are shown for the external probes over test samples and over spatial blocks.

| Role | Event | Embedding year | AlphaEarth macro-F1 [95% CI: sample / block] | Post-disaster baseline | Recovery |
| --- | --- | --- | --- | --- | --- |
| Primary (grouped CV) | Milton 2024 | 2023 | 0.597 ± 0.073 (fold SD) | 0.646 ± 0.095 | 92.5% |
| External (fixed test split) | Ian 2022 | 2021 | 0.569 [0.520–0.614 / 0.443–0.673] | 0.650 ± 0.013 | 87.5% |
| Exploratory | Eaton 2025 | 2024 | 0.483 [0.466–0.499 / 0.429–0.524] | 0.686 ± 0.017 | 70.4% |

[FIGURE fig9_crossevent.png | **Fig. 9.** Cross-event recovery. (a) Pre-event 10-m AlphaEarth probe compared with each event's post-disaster image baseline, with the recovery ratio; error bars show the fold standard deviation (Milton) or the spatial-block bootstrap 95% confidence interval (Ian, Eaton). (b) Share of the same-fold post-disaster oracle recovered by each pre-event feature set on the Ian Mapillary-matched subset; black marks show the share after reweighting to the full-set label distribution.]

Table 9 reports the protocol-matched analysis on the 886 Ian samples with pre-event Mapillary imagery, in which the Milton design is repeated with a same-fold post-disaster oracle. Three results follow. First, the Milton result is reproduced: pre-event feature stacks recover 86–93% of the same-fold oracle, and the ordering holds on the subset of 651 high-quality matches (oracle 0.679; hazard + AlphaEarth 0.629, or 92.6%). Second, forecast features carry genuine weight at a multi-community extent. The combination of hazard features and AlphaEarth is the strongest pre-event stack on Ian. Because the Ian samples span 128 spatial blocks across southwest Florida, forecast variables vary substantially across samples, in contrast to their near-constancy within Horseshoe Beach. Together with the Milton result in Section 5.1, this pairing indicates that the discriminative value of forecast information depends on the size of the study unit relative to the spatial variation of the hazard field. Third, the conclusions are robust to coverage bias. Mapillary coverage favors lightly damaged areas (subset label shares of 57.8%, 32.5%, and 9.7% versus 34.2%, 37.3%, and 28.5% in the full dataset, so the Severe class is under-represented by 18.8 percentage points). Reweighting the OOF predictions to the full-set distribution strengthens rather than weakens the pre-event result, raising AlphaEarth alone to 95.8% of the oracle, because AlphaEarth's relative advantage is largest for the Severe class. The crowdsourced pre-event Mapillary image is, however, the weakest pre-event family on Ian (86.3%). Unlike Milton's same-provider panoramas captured one year before landfall, the Mapillary images are heterogeneous in age, viewpoint, and quality, so the contribution of pre-event ground imagery should be regarded as provider-dependent.

**Table 9.** Ian Mapillary-covered subset (n = 886) under five-fold grouped cross-validation with a same-fold post-disaster oracle. Macro-F1 is the fold mean ± standard deviation; shares are relative to the oracle fold mean, before and after reweighting OOF predictions to the full-set label distribution.

| Feature set | Model | Macro-F1 | Share of oracle | Share (reweighted) |
| --- | --- | --- | --- | --- |
| Oracle: post-disaster image (DINOv2) | LR | 0.603 ± 0.059 | 100% | 100% |
| Hazard + AlphaEarth | RF | 0.562 ± 0.085 | 93.2% | 95.7% |
| Pre-image + environment/hazard + AlphaEarth | LR | 0.543 ± 0.051 | 90.1% | 91.7% |
| AlphaEarth only | LR | 0.539 ± 0.073 | 89.4% | 95.8% |
| Pre-image + AlphaEarth | RF | 0.533 ± 0.097 | 88.5% | 89.1% |
| Pre-disaster Mapillary image | RF | 0.520 ± 0.095 | 86.3% | 84.0% |

The segment-level ranking result also transfers, and so does its advantage over the flood map. Applying the design of Section 4.5 to the Ian OOF expected severities, pre-event stacks rank the 74 evaluable spatial blocks of the matched subset at Spearman ρ = 0.73–0.77 (up to 0.82 on the high-quality subset), within a few points of the same-fold oracle (0.78–0.84). AlphaEarth alone reaches ρ = 0.749, close to its value of 0.739 on Milton, and the low-elevation heuristic again fails (ρ = 0.09–0.13). On the same 74 blocks, the FEMA map ranks at ρ = 0.35 by SFHA share and 0.27 by zone tier. Across the full Ian dataset (Table 5 and Fig. 5d), where 166 blocks have at least five samples and the sampled area spans the full range of flood zones, the flood map behaves differently from Horseshoe Beach. Its tiers are now ordered with observed damage at point level (Severe shares of 1.5%, 5.3%, 30.7%, and 11.4% in the X-minimal, X-0.2%, AE, and VE zones; point-level ρ = 0.18), and the SFHA share ranks blocks at ρ = 0.47, a usable but weak signal. The pre-event models nearly double it: AlphaEarth alone reaches ρ = 0.82 and the hazard-plus-AlphaEarth stack ρ = 0.83, with hotspot Jaccard indices of 0.47–0.50 against 0.12–0.14 for the flood map, and the ten most damaged blocks include none of the flood map's top ten. Appending the flood-zone features to any Ian model changes macro-F1 by at most 0.005 and the block ranking by at most 0.01. The VE zone is again less damaged than the AE zone on Ian (Severe share of 11.4% versus 30.7%), which indicates that the inversion observed in Horseshoe Beach reflects a general property of elevated coastal construction rather than a local artifact. In sum, flood-hazard maps, like forecast products, acquire discriminative value only when the extent of analysis spans the variation they encode, and even then the embedding-based prediction identifies high-risk areas substantially more accurately.

The Eaton Fire delimits the transferability of the approach. On the wildfire, pre-event AlphaEarth recovers only 70.4% of the post-disaster field-image baseline, and the ordering of modalities reverses. On the matched validation role (n = 320), the pre-event Mapillary image (0.530) outperforms AlphaEarth (0.486), and their fusion (0.519) does not improve on the image alone. On the reserved spatial-confirmation role, both pre-event probes decline further (0.415 and 0.381). These results are consistent with the physical processes involved. Coastal hurricane vulnerability is expressed in landscape-scale properties, such as vegetation structure, impervious surface, and moisture, that an annual overhead embedding integrates, whereas structure-level burn severity depends on construction details, defensible space, ember exposure, and suppression, which are property-scale and process-scale factors that such an embedding cannot represent.

# 6. Discussion

## 6.1. What pre-event information reveals about street-level damage (RQ1)

The results show that a substantial share of street-level hurricane damage is legible before the storm. Before landfall, from information that already exists, the framework predicts how severely a street will be damaged with most of the discriminative power available to an observer of the outcome, aggregates these predictions into inspection priorities that closely track observed damage, and renders them into place-faithful, severity-calibrated scenarios of the specific street. Because the post-disaster oracle is itself bounded by label noise, the relative measure of recovery is a more informative summary of the framework than the absolute macro-F1 values, which reflect the inherent ambiguity of three-level human severity judgments.

The most consequential finding concerns the source of the signal. A per-pixel annual satellite embedding, which requires no field collection, is a stronger predictor of street-level damage than a photograph of the street itself. This finding does not imply that the street view is redundant. The two views are complementary: the overhead embedding anticipates damage processes driven by landscape-scale exposure, such as treefall and structural damage, whereas the street view retains evidence visible only from the ground, such as power infrastructure, and provides the visual canvas on which scenarios are generated. The cross-hazard results reinforce this interpretation from the opposite direction. For wildfire, where vulnerability resides in property-scale details, the ordering of the two views reverses. The relative value of overhead and ground-level evidence therefore depends on the scale at which a hazard's damage mechanism operates.

## 6.2. The scale dependence of forecast products and flood maps (RQ2)

A counterintuitive result of this study is that NHC forecast products, including the spatially resolved surge rasters, contributed no discriminative signal within Horseshoe Beach, and that FEMA flood zones behaved in the same way. Neither result reflects a data-processing failure: variance was verified variable by variable, a leaked retrospective variable was identified and removed, the most spatially resolved forecast product available was point-sampled, and the flood-zone join was validated against the structure inventory. The appropriate interpretation is scale-conditional. Forecasts and flood maps determine whether a community is threatened and how severely, which is the global condition that justifies running the framework and the parameter that the controllability experiment varies. Within a small community, however, damage differentiation is carried by what is visible on the ground and from above. The Ian results provide direct evidence for this interpretation. Across a dataset spanning more than a hundred spatial blocks, forecast variables vary and hazard features join AlphaEarth in the strongest pre-event stack; the flood map, too, regains a positive ranking signal once the sampled area includes both floodplain and non-floodplain neighborhoods. Both references thus acquire discriminative value, chiefly at the level of spatial blocks, when the spatial extent of analysis is large relative to the variation they encode. The pattern is a dependence on scale, here the extent of the study area, related to the modifiable areal unit problem long recognized in spatial analysis (Openshaw, 1984): the explanatory value of a variable is not a fixed property of the variable but depends on how it varies across the units and extent of analysis. For practice, this finding implies that hyperlocal risk maps should combine forecast-driven event-level scenarios with vulnerability-driven within-community rankings rather than expecting forecast products or flood maps alone to resolve street-level differences.

## 6.3. Flood-hazard maps and GeoAI predictions are complementary, not interchangeable (RQ3)

The comparison with FEMA flood zones addresses the question that preparedness practitioners are most likely to ask of a new risk product: does it tell us anything the flood map does not? On both hurricanes the answer is affirmative, for two distinct reasons. The first is resolution. Flood maps are drawn to regulate land use and insurance in the 1% annual-chance floodplain, and in low-lying coastal towns they classify nearly every street identically; Horseshoe Beach is entirely inside the SFHA, and more than nine-tenths of the Ian samples are in zone AE. A map that assigns the same class to every street cannot prioritize among them. The second reason is mechanism. The flood map encodes a single hazard process, whereas observed hurricane damage integrates surge, wind, treefall, and debris with the construction standards that the map itself induces. The elevated, open-foundation structures required in zone VE performed better than the AE interior on both events, so the map's highest tier marked the better-protected streets. The embedding-based model, by contrast, learned from past outcomes where damage actually concentrated, which in Horseshoe Beach was the vegetated interior, and it reproduced that gradient on an independently labeled second hurricane. That appending the flood zones to the model changed neither accuracy nor rankings indicates that the information in the map is already subsumed by the other pre-event sources. The two products are therefore complementary in function rather than substitutable in content: the flood map defines regulatory exposure, and the learned prediction identifies where, within the exposed area, impacts are most likely. Property-level flood scores such as those of the First Street Foundation add pluvial and climate-adjusted hazard to the map but remain single-process hazard products, and we expect, though have not tested, that they would benchmark similarly.

The predict-then-generate design also makes the visualization component improvable by parts. Because generation quality tracks predictor quality approximately one to one over the tested range, improvements in damage prediction translate directly into better-calibrated imagery, while the remaining gap to the real-image ceiling identifies the conditioning channel as the next target for development. This decomposition responds to a broader concern in generative modeling, namely that perceptual realism is an insufficient criterion when generated images are used to inform decisions (Ravuri & Vinyals, 2019; Sheppard, 2005).

## 6.4. Implications for preparedness practice

The framework relies on data that are commonly available to coastal jurisdictions, including street-view archives, structure inventories, land cover, elevation, and flood maps, together with public NHC feeds and globally available satellite embeddings. A tiered deployment follows naturally. AlphaEarth embeddings alone provide first-pass regional coverage and inspection triage, with segment or block rankings at ρ ≈ 0.74–0.82 on both hurricane events and no street survey required. Where pre-event street imagery exists, it adds household-scale evidence and the canvas for scenario generation. Forecast products define the event-level scenario and, at regional extent, contribute to the ranking itself. Flood maps retain their regulatory role and define the exposed population, within which the learned ranking prioritizes. Such a system can be implemented as a web-based GIS in which precomputed embeddings and segment aggregates serve the risk map, flood zones are displayed as a reference layer, and the diffusion model renders on-demand scenarios with a severity or intensity control.

The repeated failure of the low-elevation heuristic and of flood-zone tiers on both hurricane events is itself actionable. In uniformly low-lying coastal communities, terrain-based and floodplain-based rules can misdirect inspection resources toward the elevated waterfront and away from the vegetated interior, and data-driven vulnerability assessment should complement them for inspection planning. The Eaton results add a deployment boundary: for wildfire, property-scale imagery rather than the overhead embedding is the more informative pre-event input, and the framework should not be transferred to other hazards without hazard-specific validation.

## 6.5. Ethical and communication considerations

Showing residents AI-generated images of destruction on their own street raises communication risks. Overly dramatic imagery may cause undue alarm or erode trust if the storm does not materialize as depicted, whereas mild renderings of streets that are actually at high risk may encourage complacency. Generated images may also be shared out of context and mistaken for real photographs. Visualizations of future environmental conditions are known to influence perception and behavior strongly (Sheppard, 2005), and protective-action decisions depend on how threat information is perceived and trusted (Lindell & Perry, 2012; Morss et al., 2016). A learned risk ranking that departs from the official flood map also carries institutional risk: residents outside a predicted hotspot may read the map as permission to relax, and residents inside one may question the regulatory designation of their property. We therefore recommend that operational deployments label generated images visibly and persistently as simulated scenarios, display the predicted severity and its uncertainty alongside each image, present contrasting scenarios rather than a single deterministic outcome, present the learned ranking alongside rather than instead of the flood map, and involve emergency managers in the design and evaluation of the communication interface. The framework is intended to support, not replace, professional judgment in preparedness planning.

## 6.6. Limitations and future directions

Several limitations should be noted. First, the evaluation covers two hurricanes and one wildfire. The full framework, including generation, was trained and evaluated only on Milton, whereas Ian and Eaton test the discriminative component. Broader coastal regions, storm regimes, and hazard types are needed before the findings can be generalized nationally, and multi-event training would be required to learn how damage distributions shift with storm intensity. Second, the external evaluations involve protocol asymmetries. The Ian fixed test split spans only six spatial blocks, which widens its block-level confidence interval; the matched analysis covers the 21.7% of Ian samples with Mapillary imagery, whose coverage bias reweighting mitigates but cannot fully eliminate; and crowdsourced pre-event imagery is heterogeneous in age and quality. Third, the flood-map benchmark uses the current NFHL, which may postdate the events' effective maps in some panels, and it treats the map as a ranking device, which is not its regulatory purpose; the comparison measures how the map performs when used as practitioners commonly use it, not whether it is correct as a floodplain delineation. Property-level products such as the First Street Foundation model were not evaluated. Fourth, the pre-disaster panoramas were captured approximately one year before landfall, so seasonal differences and changes in the built environment may affect predictions. Fifth, severity and semantic consistency of generated images are measured by classifiers rather than by people. A structured human evaluation, in which emergency managers rate the credibility and usefulness of generated scenarios, is the planned next step, and the structural-damage probe artifact reported in Section 5.4 illustrates why it is needed. Sixth, the seven damage-semantic categories derive from keyword rules applied to human descriptions; a stratified manual verification is pending. Seventh, generation is conditioned on three coarse severity instructions, and the storm scenario enters as a global instruction. Conditioning on continuous intensity, damage semantics, or surge depth is a natural extension. Eighth, the AlphaEarth neighborhood radius was fixed at 30 m rather than tuned; a sensitivity analysis over radii, together with coarser aggregation units, would show how the embedding's signal depends on spatial support. Finally, the oracle ceiling of approximately 0.65 suggests that label noise bounds all reported consistencies, and household-scale vulnerability mechanisms remain implicit in the learned embeddings; an interpretable module that extracts property attributes would improve explanation.

# 7. Conclusion

This study developed and evaluated a preparedness-oriented GeoAI framework that predicts and visualizes street-level hurricane damage solely from pre-event information. Using 2,556 real pre- and post-disaster panorama pairs from Hurricane Milton, with spatially grouped validation and an audited data-use boundary, we found that the street-scale signal is predominantly visual. Within one community, forecast products and FEMA flood zones carry none of it, the pre-disaster photograph carries much of it, and a 10-m satellite foundation-model embedding carries the most of any single source. Combined, the pre-event sources recover 93% of the discriminative power of a post-disaster oracle, produce street-segment inspection rankings that closely track observed damage, and, when used to condition a diffusion model, yield the best-calibrated scenario imagery among the configurations tested.

Benchmarked against the flood-hazard maps on which pre-disaster preparedness most often relies, the learned predictions identify high-risk streets that the maps cannot. In Horseshoe Beach the flood map assigns virtually every street to the Special Flood Hazard Area and ranks the elevated VE waterfront above the vegetated AE interior where damage actually concentrated; across the Hurricane Ian region the map regains a weak positive signal that the embedding-based model nearly doubles. Adding flood zones to the model changes nothing, which shows that the map's information is already contained in the other pre-event sources and that the two products are complementary in function rather than interchangeable in content.

The external evaluations clarify the scope of these findings. On Hurricane Ian, an independently labeled event, the same protocol reproduces the same structure, with pre-event stacks recovering 86–93% of a same-fold post-disaster oracle, robustly to coverage reweighting. It also reveals that at multi-community extent forecast features join the satellite embedding in the strongest pre-event stack, which indicates that the utility of forecast information, like that of flood maps, is scale-dependent rather than absent. The Eaton Fire bounds the claim: the pre-event substrate transfers across hurricanes but not, without adaptation, to wildfire.

Future work should enrich the conditioning of scenario generation, validate generated scenarios and weak labels with human experts, extend the flood-map benchmark to property-level products, and develop interpretable property-level vulnerability measures. More broadly, the framework demonstrates how lessons learned from past disasters can be converted into anticipatory, place-specific knowledge, so that residents and emergency managers in hurricane-prone coastal communities can see what their streets may look like after a storm while there is still time to act.

# CRediT authorship contribution statement

Yifan Yang: Conceptualization, Methodology, Software, Formal analysis, Investigation, Data curation, Visualization, Writing – original draft. Lei Zou: Conceptualization, Supervision, Resources, Funding acquisition, Writing – review & editing. [To be confirmed by all co-authors.]

# Declaration of competing interest

The authors declare that they have no known competing financial interests or personal relationships that could have appeared to influence the work reported in this paper.

# Acknowledgements

[Funding statement to be confirmed with the corresponding author.]

# Data availability

Code, derived feature tables, FEMA flood-zone joins, and evaluation artifacts are available at https://github.com/rayford295/PrepStreet. Raw street-view imagery is subject to the providers' terms of use and is available from the authors on reasonable request.

# References

Biljecki, F., & Ito, K. (2021). Street view imagery in urban analytics and GIS: A review. Landscape and Urban Planning, 215, Article 104217. https://doi.org/10.1016/j.landurbplan.2021.104217

Blessing, R., Sebastian, A., & Brody, S. D. (2017). Flood risk delineation in the United States: How much loss are we capturing? Natural Hazards Review, 18(3), Article 04017002. https://doi.org/10.1061/(ASCE)NH.1527-6996.0000242

Breiman, L. (2001). Random forests. Machine Learning, 45(1), 5–32. https://doi.org/10.1023/A:1010933404324

Brooks, T., Holynski, A., & Efros, A. A. (2023). InstructPix2Pix: Learning to follow image editing instructions. In Proceedings of the IEEE/CVF Conference on Computer Vision and Pattern Recognition (pp. 18392–18402).

Brown, C. F., Kazmierski, M. R., Pasquarella, V. J., Rucklidge, W. J., Samsikova, M., Zhang, C., … Ilyushchenko, S. (2025). AlphaEarth Foundations: An embedding field model for accurate and efficient global mapping from sparse label data. arXiv preprint arXiv:2507.22291.

Cong, Y., Khanna, S., Meng, C., Liu, P., Rozi, E., He, Y., Burke, M., Lobell, D. B., & Ermon, S. (2022). SatMAE: Pre-training transformers for temporal and multi-spectral satellite imagery. Advances in Neural Information Processing Systems, 35, 197–211.

Cutter, S. L., Boruff, B. J., & Shirley, W. L. (2003). Social vulnerability to environmental hazards. Social Science Quarterly, 84(2), 242–261. https://doi.org/10.1111/1540-6237.8402002

Dewitz, J. (2024). National Land Cover Database (NLCD) 2023 products [Data release]. U.S. Geological Survey.

Efron, B., & Tibshirani, R. J. (1993). An introduction to the bootstrap. Chapman & Hall.

Federal Emergency Management Agency. (2022). Hazus 5.1 hurricane model technical manual. FEMA.

Federal Emergency Management Agency. (2023). National Flood Hazard Layer (NFHL) [Data set]. FEMA Flood Map Service Center. https://www.fema.gov/flood-maps/national-flood-hazard-layer

First Street Foundation. (2020). The First National Flood Risk Assessment: Defining America's growing risk. First Street Foundation.

Fisher, A., Rudin, C., & Dominici, F. (2019). All models are wrong, but many are useful: Learning a variable's importance by studying an entire class of prediction models simultaneously. Journal of Machine Learning Research, 20(177), 1–81.

He, K., Zhang, X., Ren, S., & Sun, J. (2016). Deep residual learning for image recognition. In Proceedings of the IEEE Conference on Computer Vision and Pattern Recognition (pp. 770–778).

Highfield, W. E., Peacock, W. G., & Van Zandt, S. (2014). Mitigation planning: Why hazard exposure, structural vulnerability, and social vulnerability matter. Journal of Planning Education and Research, 34(3), 287–300. https://doi.org/10.1177/0739456X14531828

Ho, J., Jain, A., & Abbeel, P. (2020). Denoising diffusion probabilistic models. Advances in Neural Information Processing Systems, 33, 6840–6851.

Jakubik, J., Roy, S., Phillips, C. E., Fraccaro, P., Godwin, D., Zadrozny, B., … Ramachandran, R. (2023). Foundation models for generalist geospatial artificial intelligence. arXiv preprint arXiv:2310.18660.

Kang, Y., Zhang, F., Gao, S., Lin, H., & Liu, Y. (2020). A review of urban physical environment sensing using street view imagery in public health studies. Annals of GIS, 26(3), 261–275. https://doi.org/10.1080/19475683.2020.1791954

Li, H., Deuser, F., Yin, W., Luo, X., Walther, P., Mai, G., … Werner, M. (2025). Cross-view geolocalization and disaster mapping with street-view and VHR satellite imagery: A case study of Hurricane IAN. ISPRS Journal of Photogrammetry and Remote Sensing, 220, 841–854.

Lindell, M. K., & Perry, R. W. (2012). The protective action decision model: Theoretical modifications and additional evidence. Risk Analysis, 32(4), 616–632. https://doi.org/10.1111/j.1539-6924.2011.01647.x

Mahabir, R., Schuchard, R., Crooks, A., Croitoru, A., & Stefanidis, A. (2020). Crowdsourcing street view imagery: A comparison of Mapillary and OpenStreetCam. ISPRS International Journal of Geo-Information, 9(6), Article 341. https://doi.org/10.3390/ijgi9060341

Mai, G., Huang, W., Sun, J., Song, S., Mishra, D., Liu, N., … Lao, N. (2024). On the opportunities and challenges of foundation models for GeoAI (vision paper). ACM Transactions on Spatial Algorithms and Systems, 10(2), 1–46.

Meyer, H., & Pebesma, E. (2021). Predicting into unknown space? Estimating the area of applicability of spatial prediction models. Methods in Ecology and Evolution, 12(9), 1620–1633. https://doi.org/10.1111/2041-210X.13650

Morss, R. E., Demuth, J. L., Lazo, J. K., Dickinson, K., Lazrus, H., & Morrow, B. H. (2016). Understanding public hurricane evacuation decisions and responses to forecast and warning messages. Weather and Forecasting, 31(2), 395–417. https://doi.org/10.1175/WAF-D-15-0066.1

National Hurricane Center. (2024). Hurricane Milton (AL142024) advisory archive and GIS products. NOAA National Weather Service.

Neuhold, G., Ollmann, T., Rota Bulò, S., & Kontschieder, P. (2017). The Mapillary Vistas dataset for semantic understanding of street scenes. In Proceedings of the IEEE International Conference on Computer Vision (pp. 4990–4999).

Openshaw, S. (1984). The modifiable areal unit problem (Concepts and Techniques in Modern Geography No. 38). Geo Books.

Oquab, M., Darcet, T., Moutakanni, T., Vo, H., Szafraniec, M., Khalidov, V., … Bojanowski, P. (2024). DINOv2: Learning robust visual features without supervision. Transactions on Machine Learning Research.

Pedregosa, F., Varoquaux, G., Gramfort, A., Michel, V., Thirion, B., Grisel, O., … Duchesnay, É. (2011). Scikit-learn: Machine learning in Python. Journal of Machine Learning Research, 12, 2825–2830.

Pralle, S. (2019). Drawing lines: FEMA and the politics of mapping flood zones. Climatic Change, 152(2), 227–237. https://doi.org/10.1007/s10584-018-2287-y

Ravuri, S., & Vinyals, O. (2019). Classification accuracy score for conditional generative models. Advances in Neural Information Processing Systems, 32.

Roberts, D. R., Bahn, V., Ciuti, S., Boyce, M. S., Elith, J., Guillera-Arroita, G., … Dormann, C. F. (2017). Cross-validation strategies for data with temporal, spatial, hierarchical, or phylogenetic structure. Ecography, 40(8), 913–929. https://doi.org/10.1111/ecog.02881

Rombach, R., Blattmann, A., Lorenz, D., Esser, P., & Ommer, B. (2022). High-resolution image synthesis with latent diffusion models. In Proceedings of the IEEE/CVF Conference on Computer Vision and Pattern Recognition (pp. 10684–10695).

Sheppard, S. R. J. (2005). Landscape visualisation and climate change: The potential for influencing perceptions and behaviour. Environmental Science & Policy, 8(6), 637–654. https://doi.org/10.1016/j.envsci.2005.08.002

U.S. Army Corps of Engineers. (2024). National Structure Inventory (Version 2) [Data set].

U.S. Geological Survey. (2023). 3D Elevation Program (3DEP) digital elevation models [Data set].

Vickery, P. J., Skerlj, P. F., Lin, J., Twisdale, L. A., Young, M. A., & Lavelle, F. M. (2006). HAZUS-MH hurricane model methodology. II: Damage and loss estimation. Natural Hazards Review, 7(2), 94–103. https://doi.org/10.1061/(ASCE)1527-6988(2006)7:2(94)

Wang, Z., Bovik, A. C., Sheikh, H. R., & Simoncelli, E. P. (2004). Image quality assessment: From error visibility to structural similarity. IEEE Transactions on Image Processing, 13(4), 600–612. https://doi.org/10.1109/TIP.2003.819861

Wing, O. E. J., Bates, P. D., Smith, A. M., Sampson, C. C., Johnson, K. A., Fargione, J., & Morefield, P. (2018). Estimates of present and future flood risk in the conterminous United States. Environmental Research Letters, 13(3), Article 034023. https://doi.org/10.1088/1748-9326/aaac65

Wing, O. E. J., Lehman, W., Bates, P. D., Sampson, C. C., Quinn, N., Smith, A. M., … Kousky, C. (2022). Inequitable patterns of US flood risk in the Anthropocene. Nature Climate Change, 12(2), 156–162. https://doi.org/10.1038/s41558-021-01265-6

Xian, S., Lin, N., & Hatzikyriakou, A. (2015). Storm surge damage to residential areas: A quantitative analysis for Hurricane Sandy in comparison with FEMA flood map. Natural Hazards, 79(3), 1867–1888. https://doi.org/10.1007/s11069-015-1937-x

Xue, Z., Zhang, X., Prevatt, D. O., Bridge, J., Xu, S., & Zhao, X. (2024). Post-hurricane building damage assessment using street-view imagery and structured data: A multi-modal deep learning approach. arXiv preprint arXiv:2404.07399.

Yang, Y., Zou, L., & Jepson, W. (2026). Satellite-to-Street: Synthesizing post-disaster views from satellite imagery via generative vision models. arXiv preprint arXiv:2603.20697.

Yang, Y., Zou, L., Zhou, B., Li, D., Lin, B., Abedin, J., & Yang, M. (2025). Hyperlocal disaster damage assessment using bi-temporal street-view imagery and pre-trained vision models. Computers, Environment and Urban Systems, 121, Article 102335. https://doi.org/10.1016/j.compenvurbsys.2025.102335

Zhai, W., & Peng, Z.-R. (2020). Damage assessment using Google Street View: Evidence from Hurricane Michael in Mexico Beach, Florida. Applied Geography, 123, Article 102252. https://doi.org/10.1016/j.apgeog.2020.102252

Zhang, F., Zhou, B., Liu, L., Liu, Y., Fung, H. H., Lin, H., & Ratti, C. (2018a). Measuring human perceptions of a large-scale urban region using machine learning. Landscape and Urban Planning, 180, 148–160. https://doi.org/10.1016/j.landurbplan.2018.08.020

Zhang, L., Rao, A., & Agrawala, M. (2023). Adding conditional control to text-to-image diffusion models. In Proceedings of the IEEE/CVF International Conference on Computer Vision (pp. 3836–3847).

Zhang, R., Isola, P., Efros, A. A., Shechtman, E., & Wang, O. (2018b). The unreasonable effectiveness of deep features as a perceptual metric. In Proceedings of the IEEE Conference on Computer Vision and Pattern Recognition (pp. 586–595).
