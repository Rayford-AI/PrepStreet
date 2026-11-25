% TITLE: Seeing Hurricane Damage Before It Happens: Multimodal GeoAI for Street-Level Prediction and Visualization
% AUTHORS: Yifan Yang^a^, Lei Zou^a,*^
% AFFIL: ^a^ Department of Geography, Texas A&M University, College Station, TX, USA
% CORR: * Corresponding author.

# Abstract

Hurricane damage varies sharply between neighboring streets. Street-view damage research nonetheless remains retrospective, and preparedness products such as Federal Emergency Management Agency (FEMA) flood maps cannot separate damage on adjacent streets. We present a three-stage GeoAI framework that uses multimodal pre-event information, including pre-disaster street-view imagery, 10-m AlphaEarth foundation-model embeddings, National Hurricane Center forecasts, and geospatial context, to predict, generate, and visualize street-level hurricane damage before landfall. Stage A predicts damage severity, Stage B generates a severity-conditioned post-disaster image of each street, and Stage C integrates both into risk maps and inspection rankings. All models are validated with leakage audits and cross-validation grouped by street segment or spatial block. On Hurricane Milton (2,556 co-located pre- and post-event panoramas), pre-event information recovers 93% of the macro-F1 of a model that sees the post-disaster image, and the AlphaEarth embedding is the strongest single source. The overhead and street-level views are complementary: the embedding better anticipates fallen trees and structural damage, whereas the street view retains an advantage for power lines. Street-segment rankings reach a Spearman ρ of 0.79, whereas FEMA flood zones rank damage in reverse (ρ = −0.27). On Hurricane Ian (4,078 samples across Lee County), pre-event models recover 86–93% of the post-disaster model and rank spatial blocks at ρ = 0.83, against 0.47 for flood zones. Severity conditioning makes generated scenarios more faithful to observed damage while preserving the depicted street. The value of forecasts and flood maps thus depends on the study extent relative to the hazard field. Learned pre-event predictions prioritize streets within the exposure that regulatory maps define.

**Keywords:** Disaster preparedness; Street-view imagery; Geospatial foundation model; Damage prediction; FEMA flood zones; Risk prioritization; Diffusion model; GeoAI

# 1. Introduction

Hurricanes are among the most destructive hazards in the United States, and their impacts are strongly uneven at fine spatial scales. Within one coastal town, a street may lose most of its tree canopy and several homes while the next street suffers little more than scattered debris (Zhai & Peng, 2020; Yang et al., 2025). Street-view imagery (SVI) captures these ground-level differences. It records facades, roadside vegetation, utility poles, and debris from a human perspective that overhead sensors miss (Biljecki & Ito, 2021; Kang et al., 2020), and post-disaster street views have been used to classify hurricane damage and to detect change between images captured before and after an event (Zhai & Peng, 2020; Li et al., 2025; Yang et al., 2025; Zhang et al., 2026). This literature, however, is retrospective: models consume post-disaster imagery to describe damage that has already occurred. They support response and recovery but cannot inform preparation, when post-disaster imagery does not exist. Growing hurricane intensity and frequency call for a shift from reactive response toward proactive preparedness, in which protective actions are planned before a storm arrives (Lindell & Perry, 2012; Highfield et al., 2014). Pre-landfall information can help responders and communities anticipate risks, prioritize resources, and act before damage occurs: where to pre-position inspection crews, which routes to clear first, and how to communicate risk to residents.

The information available for these decisions is coarse. National Hurricane Center (NHC) forecasts describe the track, wind field, and potential surge at community to regional scales. Federal Emergency Management Agency (FEMA) flood-hazard maps, the pre-event reference that emergency managers and residents consult most often (Blessing et al., 2017), delineate the 1% annual-chance floodplain for insurance and land-use regulation (Federal Emergency Management Agency, 2023). Such conventional preparedness products have documented limitations in capturing hurricane and flood losses (Blessing et al., 2017; Wing et al., 2018) and are not designed to forecast street-level damage from an approaching storm. Meanwhile, pre-disaster conditions are becoming increasingly observable. Regularly updated street-view archives document the visible condition of streets, operational forecasts quantify the threat in near real time, and geospatial foundation models now compress years of multi-sensor Earth observation into 10-m embeddings with global coverage (Brown et al., 2025; Mai et al., 2024). Integrating these sources links local built and natural conditions with the characteristics of an anticipated storm. To our knowledge, however, no study has compared them for predicting street-level damage, measured how close a purely pre-event system comes to an observer of the actual outcome, or tested such predictions against the flood maps that preparedness practice already relies on.

This study develops a GeoAI framework that integrates multimodal pre-disaster information with machine learning and generative AI to accomplish three tasks: (1) predict the location and severity of street-level damage before hurricane landfall; (2) generate severity-conditioned street-view images depicting potential post-disaster conditions to support risk awareness; and (3) integrate damage forecasts and generated imagery into risk maps to inform disaster preparedness. The investigation is guided by two research questions. **RQ1:** To what extent can pre-hurricane information predict street-level damage? **RQ2:** How do different pre-hurricane data sources contribute to street-level damage prediction, across viewpoints, damage types, and spatial extents, and does their contribution hold across hurricanes? The three tasks correspond to Stages A, B, and C of a predict–generate–integrate framework, and the Stage C rankings are benchmarked against FEMA flood zones. The framework is developed on Hurricane Milton in Horseshoe Beach, Florida, where co-located panoramas were captured before and after the storm, and replicated on Hurricane Ian across Lee County, Florida, an independently collected dataset at a much larger extent. By linking damage forecasting, scenario visualization, and risk mapping, the framework translates pre-hurricane information into actionable insights about potential local impacts, helping responders and communities identify vulnerable locations, prioritize resources, and plan protective actions.

The study makes three contributions. First, it provides a leakage-audited, spatially grouped comparison of four pre-event sources at street scale. This comparison shows that a 10-m foundation-model embedding is the strongest single source and that the overhead and street-level views anticipate different damage types. Second, it shows on two hurricanes that the discriminative value of forecasts and flood maps depends on the study extent relative to the hazard field. Learned rankings prioritize streets and blocks that the flood map ranks in reverse or only weakly. Third, it couples prediction with severity-conditioned scenario generation. The remaining generation error is decomposed into a predictor component and a conditioning component, so that each stage can be improved separately.

# 2. Related work

## 2.1. Street-view imagery for damage assessment

Street-view imagery has been widely used in urban analytics to measure the physical environment and perceptions of place (F. Zhang et al., 2018; Kang et al., 2020; Biljecki & Ito, 2021). Crowdsourced platforms such as Mapillary have broadened its availability beyond commercial providers (Mahabir et al., 2020; Neuhold et al., 2017). In disaster research, Zhai and Peng (2020) showed that Google Street View supports damage assessment after Hurricane Michael. Zhang et al. (2026) combined street views with building attributes and wind speed to classify post-hurricane building damage. Li et al. (2025) coupled street-view and satellite imagery for cross-view damage mapping after Hurricane Ian, and Yang et al. (2025) showed that pairing pre- and post-disaster street views improves hyperlocal damage classification. In all of these studies, post-disaster imagery is the model input, and pre-disaster imagery, when used, is a reference for measuring change. The present study inverts the direction of inference. Post-disaster imagery serves only as a training target and evaluation reference, and the question becomes how much of the eventual damage is already legible before the event.

## 2.2. Forecasts and flood maps as pre-event references

Hurricane risk is conventionally framed as a function of hazard, exposure, and vulnerability (Cutter et al., 2003; Highfield et al., 2014). On the hazard side, the NHC issues advisories with forecast tracks and uncertainty cones, wind radii, wind-speed probability grids, and Potential Storm Surge Flooding maps (National Hurricane Center, 2024). These products drive evacuation and protective-action decisions (Morss et al., 2016), and loss models such as Hazus combine them with structure inventories through damage functions (Vickery et al., 2006; Federal Emergency Management Agency, 2022). Their native resolution, from kilometers to tens of kilometers, is coarse relative to the variation in damage between adjacent streets.

The FEMA National Flood Hazard Layer (NFHL) delineates Special Flood Hazard Areas (SFHA) subject to the 1% annual-chance flood (Federal Emergency Management Agency, 2023). It distinguishes coastal zones with wave action (VE) from zones without it (AE) and marks lower-hazard areas as zone X. The maps govern insurance requirements and building codes, and emergency managers and residents routinely read them as a proxy for where risk lies (Blessing et al., 2017). Their limits as loss predictors are well documented: many delineations are outdated, pluvial and compound flooding are omitted, and a large share of flood losses occurs outside the SFHA (Wing et al., 2018; Pralle, 2019; Blessing et al., 2017). Property-level alternatives such as the First Street Foundation model add pluvial processes and climate projections (First Street Foundation, 2020; Wing et al., 2022). All of these remain single-process hazard maps. Street-level hurricane damage also reflects wind, treefall, debris, and the construction standards that the maps themselves induce (Xian et al., 2015). Whether learned pre-event predictions rank streets better than these maps has not been tested.

## 2.3. Geospatial foundation models

Foundation models trained on large volumes of Earth observation data produce general-purpose representations that transfer to new tasks with few labels (Mai et al., 2024), as in SatMAE (Cong et al., 2022) and Prithvi (Jakubik et al., 2023). AlphaEarth Foundations assimilates optical, radar, LiDAR, and other sources into 64-dimensional annual embeddings at 10-m resolution with global coverage (Brown et al., 2025). Disaster applications of such representations have focused on post-event mapping. Whether a pre-event annual embedding carries a signal of street-scale damage susceptibility, and how that signal compares with a ground-level photograph of the same place, has not been examined.

## 2.4. Generative scene synthesis for disasters

Diffusion models dominate image synthesis (Ho et al., 2020; Rombach et al., 2022). Instruction-guided editors such as InstructPix2Pix (Brooks et al., 2023) and control architectures such as ControlNet (Zhang et al., 2023) transform an input image according to a text or structural condition while preserving its layout. Yang et al. (2026) synthesized post-disaster street views from post-event satellite imagery, a design that is informative for response but depends on post-event observation. Because visualizations of future conditions strongly shape risk perception (Sheppard, 2005), generated disaster imagery must be judged by whether it depicts the right amount of damage, not only by whether it looks realistic. Classifier-based evaluation, such as the Classification Accuracy Score (Ravuri & Vinyals, 2019), offers one route; we extend it with independent severity probes, a no-change floor, and a retrieval baseline.

# 3. Study areas and data

## 3.1. Two hurricane case studies

The two cases differ in extent, imagery, and validation unit (Table 1; Fig. 1). Horseshoe Beach is a 1.4 km × 1.0 km Gulf Coast town in Dixie County, Florida, heavily affected during the 2024 hurricane season, including by Hurricane Milton (AL142024). Its dataset comprises 2,556 co-located street-view panorama pairs (1024 × 512 pixels), extending the collection of Yang et al. (2025). Each pair consists of a pre-disaster capture from 2023 and a post-disaster capture from 2024 at the same location and heading. Human annotators assigned each pair a three-level severity label (Mild, Moderate, or Severe) by comparing the post-disaster image with its pre-disaster counterpart, and wrote a scene description listing visible damage. A label audit matched all 2,556 records to the location metadata without conflict.

The Hurricane Ian (AL092022) case spans Lee County, from the barrier islands to inland neighborhoods. We used the CVIAN dataset (Li et al., 2025), which contains 4,078 post-disaster street-view samples with severity labels mapped to the same three classes. To obtain a pre-event ground-level source, we searched Mapillary for images captured before landfall on 28 September 2022 within 50 m of each sample, scoring candidates by distance, heading difference, and image age. The search matched 886 samples (21.7%), with a median distance of 4.97 m and a median heading difference of 1.73°.

Validation and ranking units follow the geometry of each dataset. In Horseshoe Beach, each sample is assigned to its nearest OpenStreetMap street segment, a unit at which inspection crews can be dispatched. In Lee County, where samples are scattered across a county rather than along a few streets, samples are assigned to 0.005° (≈ 500 m) grid blocks. Units with fewer than five samples are excluded from ranking, leaving 40 segments and 166 blocks (Table 1).

**Table 1.** Datasets for the two hurricanes.

| Attribute | Hurricane Milton (2024) | Hurricane Ian (2022) |
| --- | --- | --- |
| Study area | Horseshoe Beach, FL; 1.4 × 1.0 km | Lee County, FL; ≈ 37 × 34 km |
| Street-view samples | 2,556 pre/post pairs (same provider) | 4,078 post-event; 886 with pre-event Mapillary |
| Mild / Moderate / Severe | 657 / 1,196 / 703 | 1,394 / 1,522 / 1,162 |
| Pre-event inputs | AlphaEarth 2023; NHC AL142024; context | AlphaEarth 2021; NHC AL092022; context |
| Validation unit | Nearest OSM street segment; 40 with ≥ 5 samples | 0.005° (≈ 500 m) grid block; 166 with ≥ 5 samples |
| Stages evaluated | A, B, C | A, C |

[FIGURE fig1_study_areas.png | **Fig. 1.** Study areas. (a) Best tracks of Hurricanes Milton and Ian. (b) Horseshoe Beach and (c) Lee County sampling points colored by observed damage severity.]

## 3.2. Pre-event information sources

**Pre-disaster street view.** For Milton, the 2023 panoramas record buildings, roads, vegetation, and power infrastructure roughly one year before landfall. For Ian, the matched Mapillary images are heterogeneous in age, viewpoint, and quality.

**NHC forecasts.** We assembled the complete forecast record available before each landfall (National Hurricane Center, 2024). For Milton it comprises 23 advisory cycles of forecast tracks and cones, advisory wind radii (34, 50, and 64 kt), and 24 cycles of 5-km wind-speed probability grids. It also includes tropical-storm-force wind arrival times, per-advisory Potential Storm Surge Flooding rasters, and peak-surge statements parsed from public advisories. The Ian record was constructed with the same procedures. Post-event best tracks were retained for evaluation only.

**Geospatial context.** Context comprises National Structure Inventory attributes of the nearest structure and of structures within 50 m (occupancy, foundation height, ground elevation, stories, and value; U.S. Army Corps of Engineers, 2024), USGS 3DEP elevation (U.S. Geological Survey, 2023), NLCD 2023 tree canopy, impervious fraction, and land cover (Dewitz, 2024), and distances to coastline, water, and major roads from OpenStreetMap.

**Foundation-model embeddings.** AlphaEarth embeddings (Brown et al., 2025) were sampled for the last complete year before each event: 2023 for Milton and 2021 for Ian. Each sample is represented by two 64-dimensional vectors, the embedding of the 10-m pixel containing the point and the mean embedding within a 30-m radius. Because the radius is centered on the sampling point rather than on a pixel, it separates points that share a pixel: Milton's 2,556 samples map to 908 distinct pixels but 1,891 distinct neighborhood vectors. The radius was fixed before analysis to span the street and adjacent lots visible in a panorama. An enforced guard restricted extraction to pre-event years, since the 2024 composite integrates post-landfall observations.

## 3.3. FEMA flood zones and the data-use boundary

NFHL polygons were retrieved for both study areas. Each sample was assigned the zone that contains it, ordered into four tiers (X minimal hazard, X 0.2% annual chance, AE, and VE), together with the binary SFHA flag. In Horseshoe Beach, 77.0% of samples fall in zone AE, 22.8% in VE, and 0.2% in X, so 99.8% of the town lies inside the SFHA. Across Lee County, 91.8% of samples fall in AE, with the remainder in VE, the X zones, and open water. Flood zones serve as a benchmark rather than as model inputs, except in one augmentation test (Section 4.4).

The framework learns from the outcomes of past disasters, so post-disaster images and labels may supervise training. Its binding constraint, verified programmatically, is that no post-event observation enters inference (Table 2).

**Table 2.** Data-use boundary.

| Data | Training | Inference | Evaluation |
| --- | --- | --- | --- |
| Pre-disaster street view; AlphaEarth (pre-event years); NHC forecasts; context | Input | Input | — |
| FEMA flood zones | Augmentation test only | Augmentation test only | Ranking benchmark |
| Post-disaster street view | Generation target | Not used | Ground truth |
| Severity labels and scene descriptions | Supervision | Not used | Ground truth |
| Post-event best track | Excluded | Excluded | Evaluation only |

# 4. Methods

## 4.1. Framework overview

Fig. 2 summarizes the framework. Let **x**~i~ = [**z**~i~^SV^, **z**~i~^AE^, **h**~i~, **c**~i~] denote the pre-event feature vector of sample *i*, composed of street-view features, AlphaEarth features, hazard features, and context features. Stage A estimates class probabilities for severity *y*~i~ ∈ {Mild, Moderate, Severe}:

[EQUATION \hat{\mathbf{p}}_i = f(\mathbf{x}_i) | (1)]

where *f* is trained on historical outcomes. Stage B produces a scenario image from the pre-disaster panorama *I*~i~^pre^ and an instruction selected by the predicted class:

[EQUATION \hat{I}_i^{post} = G(I_i^{pre}, \pi(\hat{y}_i)), \quad \hat{y}_i = \mathrm{argmax}_{c} \, \hat{p}_{ic} | (2)]

where π maps a severity class to a text instruction and *G* is the diffusion model. Stage C aggregates the class probabilities to street segments or blocks, ranks them for inspection, and attaches each street's scenario. Because Ian lacks co-located pre- and post-event pairs from the same provider, Stage B was evaluated on Milton only.

[FIGURE fig2_framework.png | **Fig. 2.** The predict–generate–integrate framework. Four families of multimodal pre-event inputs (left) feed Stage A, a random-forest classifier validated under leakage-audited, spatially grouped cross-validation and benchmarked against a model that sees the post-disaster image. Its severity probabilities drive Stage B (InstructPix2Pix, generating a post-storm scenario of the same street) and Stage C (expected severity per segment or block, benchmarked against FEMA flood zones). Stage B is evaluated on Milton only.]

## 4.2. Stage A: predicting damage severity

Image features are frozen embeddings from DINOv2 ViT-B/14, a self-supervised vision transformer (Oquab et al., 2024). Panoramas were resized to 224 × 448 pixels to preserve their aspect ratio, and the normalized class token and mean patch token were concatenated into a 1,536-dimensional vector. Handcrafted color and texture statistics serve as a baseline. Hazard features comprise distance to the forecast track, coverage by the cone and wind radii, wind-speed probabilities, peak-surge aggregates, and point-sampled surge inundation categories. Context and AlphaEarth features are those of Section 3.2.

Class-balanced logistic regression and random forests (Breiman, 2001; Pedregosa et al., 2011) were compared across feature sets ranging from single sources to all sources combined. Performance is summarized by macro-F1, the unweighted mean of the three per-class F1 scores, so that each severity class counts equally, and by balanced accuracy. Two references frame the results. The *oracle* is the same classifier trained on DINOv2 features of the post-disaster image; it represents what an observer of the outcome could discriminate and is itself bounded by label noise. A *retrieval baseline* assigns each sample the majority label of its three nearest neighbors in the pre-disaster image embedding space and represents matching to historical visual analogs without a learned decision function. An independent check on the oracle comes from a ResNet-50 (He et al., 2016) fine-tuned end to end on post-disaster images.

To examine damage types, seven categories were weakly labeled with negation-aware keyword rules applied to the human scene descriptions: fallen trees, structural damage, debris, power infrastructure, flooding, road blockage, and accessibility. Their out-of-fold (OOF) ROC-AUC was compared between street-view and AlphaEarth predictors; categories with fewer than five positive OOF samples were not evaluated. Feature contributions were measured by family-wise permutation importance (Fisher et al., 2019): all columns of a feature family are permuted jointly and the drop in macro-F1 is recorded.

## 4.3. Stage B: generating severity-conditioned scenarios

Stage B fine-tunes InstructPix2Pix (Brooks et al., 2023), built on Stable Diffusion 1.5 (Rombach et al., 2022), on 1,789 Milton training pairs at 512 × 256 pixels for 12,000 steps. On 5% of training steps the instruction is withheld (conditioning dropout). Because Milton's forecast is nearly constant across the town, the storm enters as a global instruction. The unconditioned variant uses one instruction describing Milton's forecast conditions. A severity-conditioned variant uses three instructions that differ only in a severity clause (e.g., "with MILD damage: vegetation and buildings mostly intact, scattered small debris only, roads passable"). During training the instruction is indexed by the true label; at deployment it is indexed by the Stage A prediction, so held-out generation uses only pre-event inputs.

Each generated image was evaluated on a held-out test split of 384 samples against the observed post-disaster image and two reference candidates. The copied pre-disaster image is a no-change floor, and the observed post-disaster image of the retrieval neighbor is a no-learning baseline. Place fidelity was measured with the learned perceptual image patch similarity (LPIPS; R. Zhang et al., 2018) and the structural similarity index (SSIM; Wang et al., 2004). Severity consistency is the macro-F1 obtained when a linear probe, that is, a linear classifier trained on frozen DINOv2 features of real post-disaster images, reads the severity of each candidate. The fine-tuned ResNet-50 served as a second, independent probe.

## 4.4. Stage C: integration and benchmarking against flood maps

Stage C converts OOF class probabilities into expected severity for each unit *k* with sample set *S*~k~:

[EQUATION \hat{r}_k = \frac{1}{|S_k|} \sum_{i \in S_k} \sum_{c=0}^{2} c\, \hat{p}_{ic} | (3)]

where *c* = 0, 1, 2 encodes Mild, Moderate, and Severe. Units are the 40 Milton street segments and the 166 Ian blocks with at least five samples. Rankings were scored against observed mean severity with the Spearman rank correlation ρ, top-*k* hit rates, and the Jaccard index of the top-20% hotspot sets. Model rankings were compared with two terrain heuristics, ranking by low elevation and by low foundation height, and with the FEMA map read in the two ways practitioners use it. These are the share of a unit's samples inside the SFHA and its mean zone tier (X minimal = 0, X 0.2% = 1, AE = 2, VE = 3). Finally, an augmentation test appended the zone tier and SFHA flag to each feature set and repeated the cross-validation, measuring the information the map adds beyond the other sources. This benchmark does not require the image backbone, so its model rows were re-estimated from AlphaEarth, hazard, and context features under the same folds; they differ from the corresponding main results by less than 0.01 macro-F1.

## 4.5. Validation design

Two forms of leakage were controlled. Temporal leakage was prevented by a filter that excludes every retrospective best-track variable from model inputs, enforced by an automated test. The control matters: in an early run, three best-track columns entered the hazard features and inflated hazard-only macro-F1 from 0.31 to 0.43. Spatial leakage was controlled with five-fold grouped cross-validation (Roberts et al., 2017; Meyer & Pebesma, 2021). Milton samples were grouped by their nearest OpenStreetMap street segment (45 segments), so that no segment, and no image pair, spans training and test folds; Ian samples were grouped by 0.005° spatial block. We report per-fold macro-F1 (mean ± standard deviation) and pooled OOF metrics. Stage B used a fixed segment-level split (1,789 training, 383 validation, and 384 test samples).

Ian was evaluated in two ways. First, on CVIAN's published spatial-block split (3,253 training and 415 test samples), a logistic-regression model on AlphaEarth features was compared with an independently trained post-disaster street-view model through the recovery ratio

[EQUATION R = F1_{pre} / F1_{post} | (4)]

with 95% confidence intervals from 2,000 bootstrap resamples (Efron & Tibshirani, 1993) over samples and over spatial blocks. Logistic regression is reported because random forests overfit the external training set. Second, the Milton protocol was repeated without modification on the 886 samples with pre-event Mapillary imagery: five-fold cross-validation grouped by block, with all models, including a same-fold post-disaster oracle, fitted within the subset. Because Mapillary coverage favors lightly damaged areas, OOF predictions were also reweighted to the label distribution of the full dataset.

# 5. Results

## 5.1. Stage A: predicting street-level damage

For Milton, the combined pre-event model reaches a macro-F1 of 0.599, or 93% of the post-disaster oracle (0.646; Table 3). The oracle itself is bounded by label noise rather than by the classifier. Three-level severity judgments of a 360° scene are ambiguous between Mild and Moderate, so even the model that sees the outcome reaches an F1 of only 0.48 for Mild against 0.79 for Severe, and a ResNet-50 fine-tuned end to end on post-disaster images reaches only 0.659 on the held-out test split. The share of the oracle recovered is therefore a better summary of pre-event skill than the absolute macro-F1, and by that measure the pre-event model approaches what can be read from the outcome itself.

**Table 3.** Milton severity classification under five-fold cross-validation grouped by street segment. Macro-F1 is the fold mean ± standard deviation; per-class F1 is pooled out-of-fold. All models are random forests except the retrieval baseline.

| Feature set | Macro-F1 | Balanced accuracy | F1 Mild / Moderate / Severe |
| --- | --- | --- | --- |
| Hazard forecast only | 0.305 ± 0.052 | 0.325 | 0.27 / 0.39 / 0.27 |
| Handcrafted street-view features | 0.502 ± 0.090 | 0.504 | 0.49 / 0.61 / 0.48 |
| Retrieval, 3-NN on pre-disaster image embeddings | 0.563 (OOF) | 0.552 | 0.53 / 0.62 / 0.54 |
| Deep pre-disaster street view (DINOv2) | 0.564 ± 0.121 | 0.554 | 0.54 / 0.68 / 0.56 |
| Street view + context + hazard | 0.569 ± 0.110 | 0.560 | 0.54 / 0.68 / 0.57 |
| AlphaEarth embedding only (10 m, 2023) | 0.597 ± 0.073 | 0.585 | 0.55 / 0.69 / 0.65 |
| All pre-event sources + AlphaEarth | 0.599 ± 0.110 | 0.584 | 0.57 / 0.71 / 0.62 |
| Oracle: deep post-disaster street view | 0.646 ± 0.095 | 0.634 | 0.48 / 0.74 / 0.79 |

Three patterns stand out. First, the 10-m AlphaEarth embedding is the strongest single source. Alone it reaches 0.597, above the 1,536-dimensional street-view features (0.564) and the combination of street view, context, and hazard (0.569), with the smallest fold-to-fold variation of any feature set. Its advantage is largest for the Severe class (F1 of 0.65 versus 0.56). The point and neighborhood components contribute jointly: under the re-estimation protocol of Section 4.4, the point vector alone reaches 0.577, the 30-m neighborhood alone 0.570, and both together 0.590. Second, among ground-level inputs, deep features outperform handcrafted statistics by about six points, and the retrieval baseline nearly matches the trained street-view classifier (0.563 versus 0.564), so historical visual analogs carry most of the street-view signal. Third, forecasts carry little signal within the town (0.305, against a chance level of 0.333 for balanced accuracy). Within a 1.4-km town struck by one storm, 44 of the 48 hazard variables are constant. Of the four that vary, three are retrospective best-track variables excluded from model inputs (Section 4.5); the only forecast-time variable that varies, distance to the forecast track, spans 0.7 km of a 168-km distance. Even the per-advisory surge rasters, the only forecast product with sub-community structure, place 97% of the town in one inundation class; adding them changes macro-F1 by less than one point for every feature set.

Permutation importance confirms that image and embedding features carry the signal (Fig. 3a). In a logistic model on all pre-event features, permuting the street-view dimensions lowers macro-F1 by 0.154 and permuting the AlphaEarth dimensions by 0.046. Elevation, hazard, land cover, and structure features each change it by less than 0.01. Context features are predictive on their own (macro-F1 of 0.546) but redundant given the imagery.

Overhead and ground views anticipate different damage types (Fig. 3b). The embedding outperforms the street view for fallen trees (ROC-AUC 0.623 versus 0.604) and structural damage (0.613 versus 0.556). Street view keeps an edge for power lines (0.507 versus 0.489), evidence visible only from the ground. Debris is weakly anticipatable from street view (0.541), and flooding and road blockage were too rare in the scene descriptions to evaluate. The two views therefore show view-specific competence rather than a strict ranking.

[FIGURE fig3_importance.png | **Fig. 3.** Hurricane Milton. (a) Family-wise permutation importance: drop in macro-F1 when a feature family is permuted (error bars, one standard deviation across folds). (b) Out-of-fold ROC-AUC of damage types predicted from pre-disaster street view and from the AlphaEarth embedding; the dashed line marks chance.]

Hurricane Ian reproduces the result at county extent (Fig. 4). On the published spatial-block split, the AlphaEarth model reaches a macro-F1 of 0.569 (95% CI 0.520–0.614 over samples; 0.443–0.673 over blocks). That is 87.5% of the post-disaster street-view model (0.650), against 92.5% on Milton. The block-level interval is wide because the fixed test split spans only six blocks, which motivates the protocol-matched analysis in Table 4.

**Table 4.** Ian samples with pre-event Mapillary imagery (n = 886) under five-fold cross-validation grouped by spatial block, with a same-fold post-disaster oracle. Shares are relative to the oracle, before and after reweighting to the full-set label distribution. RF, random forest; LR, logistic regression.

| Feature set | Model | Macro-F1 | Share of oracle | Share (reweighted) |
| --- | --- | --- | --- | --- |
| Oracle: post-disaster image (DINOv2) | LR | 0.603 ± 0.059 | 100% | 100% |
| Hazard + AlphaEarth | RF | 0.562 ± 0.085 | 93.2% | 95.7% |
| All pre-event sources | LR | 0.543 ± 0.051 | 90.1% | 91.7% |
| AlphaEarth only | LR | 0.539 ± 0.073 | 89.4% | 95.8% |
| Pre-disaster Mapillary image | RF | 0.520 ± 0.095 | 86.3% | 84.0% |

On this subset, pre-event feature sets recover 86–93% of the same-fold oracle, and the ordering holds on the 651 highest-quality matches (oracle 0.679; hazard + AlphaEarth 0.629, or 92.6%). The result is robust to coverage bias. Mapillary coverage under-represents the Severe class by 18.8 percentage points (9.7% versus 28.5% in the full dataset). Reweighting to the full distribution raises AlphaEarth alone to 95.8% of the oracle, because the embedding's advantage is largest for Severe damage. Two differences from Milton are informative. Forecast features join the embedding in the strongest model, because the hazard field varies substantially across the 128 Lee County blocks spanned by the matched samples. And the crowdsourced Mapillary image is the weakest pre-event source (86.3%): unlike Milton's same-provider panoramas, the Mapillary images vary in age, viewpoint, and quality.

[FIGURE fig4_ian_replication.png | **Fig. 4.** Replication on Hurricane Ian. (a) AlphaEarth model versus each event's post-disaster image model, with the recovery ratio; error bars show the fold standard deviation (Milton) or the spatial-block bootstrap 95% confidence interval (Ian). (b) Share of the same-fold oracle macro-F1 recovered by pre-event feature sets on the 886 Ian samples with pre-event imagery.]

## 5.2. Stage B: severity-conditioned scenarios

Generated scenes preserve the depicted street (Table 5; Fig. 5). All generated variants are perceptually closer to the observed post-disaster image (LPIPS 0.37–0.39; SSIM 0.46–0.47) than the copied pre-disaster image. They are comparable to the retrieval neighbor's real image, which, however, shows a different place and so cannot support place-specific communication.

**Table 5.** Generation on the Milton test split (n = 384). Severity consistency is the macro-F1 of the DINOv2 probe applied to each candidate.

| Candidate | LPIPS ↓ | SSIM ↑ | Severity consistency ↑ |
| --- | --- | --- | --- |
| Copied pre-disaster image (no-change floor) | 0.454 | 0.399 | 0.097 |
| Retrieval neighbor's post-disaster image | 0.393 | 0.442 | 0.516 |
| Generated, unconditioned | 0.369 | 0.467 | 0.313 |
| Generated, predicted severity (street-view predictor) | 0.393 | 0.463 | 0.366 |
| Generated, predicted severity (AlphaEarth predictor) | 0.391 | 0.462 | 0.396 |
| Generated, true severity | 0.392 | 0.461 | 0.483 |
| Real post-disaster image (oracle, Table 3) | — | — | 0.646 |

Without conditioning, the generator under-represents damage. Both probes read the unconditioned images at low severity consistency (DINOv2 0.313; ResNet-50 0.289), and the error is directional: the ResNet-50 renders 139 of 207 Moderate and 64 of 112 Severe test samples as Mild. With a constant instruction, the model regresses toward the mildest plausible scene. The probes behave as intended on the floor, reading 365 of 384 copied pre-disaster images as Mild.

Severity conditioning corrects this bias without loss of place fidelity. Conditioning on true severity raises consistency from 0.313 to 0.483. The deployable pipeline, in which Stage A selects the instruction, reaches 0.366 with the street-view predictor and 0.396 with the AlphaEarth predictor. These configurations form an error ladder that attributes each gap to a component. The gap between predicted and true conditioning is predictor error. Across the two predictors tested, it transfers almost one to one: a 2.9-point gain in classifier macro-F1 (0.569 to 0.597) yields a 3.0-point gain in generation consistency. The remaining gap between true conditioning and the real-image ceiling (0.48 versus 0.65) reflects the limited expressiveness of three coarse severity instructions. Scenario quality therefore improves with the Stage A predictor, and the conditioning channel is the next target.

[FIGURE fig5_generation.png | **Fig. 5.** Five held-out Horseshoe Beach streets spanning the severity range (columns): pre-disaster input, observed post-storm image, and generations without severity, with true severity, and with predicted severity. All generated rows use only pre-event inputs.]

## 5.3. Stage C: integrated prioritization versus FEMA flood zones

Aggregated to the 40 evaluable Horseshoe Beach segments, the full pre-event model ranks damage at ρ = 0.79 and recovers eight of the ten most damaged segments (Table 6; Fig. 6a–c). The mapped variant without street-level input, AlphaEarth with hazard and context features, reaches ρ = 0.77 (Fig. 6b; Table 7), and AlphaEarth alone ρ = 0.74, so an inspection map can be drafted before any street-view survey. The reference rankings fall well short. Ranking by low foundation height reaches ρ = 0.47. Lower-lying streets were not more damaged (ρ = −0.16 for the low-elevation heuristic) in a town whose elevation spans only 0.9–4.2 m. And the streets that FEMA rates as higher hazard were, on average, less damaged than those rated safer (ρ = −0.27 by zone tier; Fig. 6c).

**Table 6.** Street-segment risk ranking against observed mean severity (40 Milton segments with at least five samples).

| Ranking method | Spearman ρ | Top-5 hit rate | Top-10 hit rate | Top-20% Jaccard |
| --- | --- | --- | --- | --- |
| Model: all pre-event sources + AlphaEarth | 0.792 | 0.60 | 0.80 | 0.60 |
| Model: street view + context + hazard | 0.770 | 0.60 | 0.70 | 0.60 |
| Model: AlphaEarth only | 0.739 | 0.60 | 0.70 | 0.60 |
| Heuristic: low foundation height | 0.465 | 0.20 | 0.50 | 0.33 |
| Heuristic: low elevation | −0.159 | 0.00 | 0.00 | 0.00 |
| FEMA: share inside SFHA | −0.229 | 0.00 | 0.30 | 0.14 |
| FEMA: mean zone tier | −0.270 | 0.00 | 0.00 | 0.00 |

[FIGURE fig6_unit_maps.png | **Fig. 6.** Unit-level risk for both hurricanes. (a–c) Horseshoe Beach street segments and (d–f) Lee County 0.005° blocks: observed mean severity, out-of-fold expected severity from the pre-event model (AlphaEarth, hazard, and context features for Milton; AlphaEarth and hazard features for Ian), and the FEMA rating (zone tier for Milton; SFHA share for Ian). Spearman ρ against observed severity is given in each panel; darker gray marks a higher FEMA rating.]

The flood map fails in Horseshoe Beach for two reasons (Fig. 7). First, it barely discriminates: 99.8% of samples and all 40 evaluable segments lie inside the SFHA, so the only within-town contrast is between zones AE and VE. Second, that contrast runs opposite to damage. Streets in the VE coastal high-hazard zone had a mean severity of 0.74 on the 0–2 scale, with 11.5% of samples rated Severe. The AE interior had a mean of 1.10 and 32.2% Severe. At point level, zone tier is negatively associated with severity (ρ = −0.21; ROC-AUC for Severe 0.41). The inversion is consistent with the map's regulatory function rather than a mapping error. Structures nearest to VE samples have a mean foundation height of 5.8 ft against 3.9 ft in AE, and VE streets have no NLCD tree canopy whereas AE streets average 3.7%. Milton's treefall and debris concentrated in the vegetated interior. A flood map captures surge exposure in a hypothetical 1% event, not the vegetation and construction standards that determined where street-level damage occurred.

Across Lee County, the flood map regains a weak signal, and the model nearly doubles it (Table 7). With samples spanning X, AE, and VE zones, tiers are now ordered with damage at point level (Severe shares of 1.5%, 5.3%, and 30.7% in the X minimal, X 0.2%, and AE zones). The SFHA share ranks the 166 blocks at ρ = 0.47 (Fig. 6f). AlphaEarth alone ranks them at ρ = 0.82 and the hazard-plus-AlphaEarth model at 0.83, concentrating risk on the barrier islands where damage occurred (Fig. 6e), with hotspot Jaccard indices of 0.47–0.50 against 0.12–0.14 for the map. VE is again less damaged than AE (11.4% versus 30.7% Severe), which suggests that the inversion is not specific to Horseshoe Beach, although Ian's VE zone holds few samples. On the 74 blocks of the Mapillary subset, pre-event models rank at ρ = 0.70–0.77, within a few points of the same-fold oracle (0.78–0.79), whereas the flood map reaches 0.27–0.35.

**Table 7.** FEMA flood-zone benchmark: point-level macro-F1 (fold mean ± SD) and unit-level ranking (Spearman ρ; top-20% hotspot Jaccard). Model rows are re-estimated from AlphaEarth, hazard, and context features (Section 4.4); "+ FEMA" appends the zone tier and SFHA flag.

| Feature set or ranking source | Milton macro-F1 | Milton segment ρ (Jaccard) | Ian macro-F1 | Ian block ρ (Jaccard) |
| --- | --- | --- | --- | --- |
| FEMA tier + SFHA only | 0.239 ± 0.065 | −0.27 tier / −0.23 SFHA (0.00 / 0.14) | 0.251 ± 0.050 | 0.42 tier / 0.47 SFHA (0.14 / 0.12) |
| Hazard only | 0.305 ± 0.052 | — | 0.445 ± 0.024 | 0.60 (0.38) |
| AlphaEarth only | 0.590 ± 0.075 | 0.75 (0.78) | 0.534 ± 0.026 | 0.82 (0.47) |
| AlphaEarth + FEMA | 0.588 ± 0.075 | 0.75 (0.78) | 0.536 ± 0.027 | 0.82 (0.50) |
| Best model (Milton: + hazard + context; Ian: + hazard) | 0.603 ± 0.083 | 0.77 (0.78) | 0.535 ± 0.024 | 0.83 (0.47) |
| Best model + FEMA | 0.601 ± 0.080 | 0.77 (0.78) | 0.540 ± 0.021 | 0.83 (0.50) |

Adding flood zones as features changes macro-F1 by less than 0.01 at either event and leaves rankings unchanged. The map's information is therefore already contained in the other pre-event sources: the map defines regulatory exposure, and the learned ranking prioritizes within it.

[FIGURE fig7_fema.png | **Fig. 7.** FEMA flood zones versus observed damage. (a) Horseshoe Beach samples colored by observed severity over zones AE and VE. (b) Severity composition by zone for both hurricanes; labels give the Severe share. (c, d) Spearman ρ between observed mean severity and rankings from the FEMA map (gray) or pre-event models (blue) for 40 Milton segments and 166 Ian blocks.]

# 6. Discussion

## 6.1. Much street-level damage is predictable before landfall (RQ1)

On both hurricanes, information that exists before landfall recovers most of what an observer of the outcome can discriminate: 93% of the post-disaster oracle for Milton and 86–93% for Ian. Because the oracle itself is bounded by label noise (Section 5.1), this relative measure is the more informative summary. The predictions also hold where preparedness needs them, at the level of inspection units: segment and block rankings reach ρ = 0.79 and 0.83.

The most consequential finding concerns the source of the signal. A per-pixel annual satellite embedding, which requires no field collection, predicts street-level damage better than a photograph of the street. One plausible explanation is that an annual 10-m embedding integrates a year of multi-sensor observation of vegetation structure, impervious surface, and surface moisture, properties related to treefall and surge exposure that a single facade-facing photograph cannot capture. For practice, this means that a first-pass inspection map can be drafted for a coastal community before any street-view survey.

## 6.2. Complementary viewpoints and the scale of pre-event signals (RQ2)

The embedding does not make the street view redundant. Each view anticipates different damage types: the overhead embedding is better for processes driven by landscape-scale exposure, such as treefall and structural damage, whereas the street view retains evidence visible only from the ground, such as power lines. Street view also provides the canvas on which scenarios are generated. Its value depends on the provider: same-provider panoramas captured a year before landfall were strong on Milton, whereas heterogeneous crowdsourced images were the weakest source on Ian.

A counterintuitive result is that NHC forecasts, including the surge rasters, carried no discriminative signal within Horseshoe Beach, and that FEMA flood zones behaved the same way. Neither reflects a processing failure: variance was checked variable by variable, a leaked retrospective variable was removed, and the most spatially resolved forecast product was point-sampled. The interpretation is scale-conditional. Forecasts and flood maps determine whether, and how severely, a community is threatened, which is the global condition that justifies running the framework. Within a small community, damage differentiation is carried by what is visible from the ground and from above. Ian provides the contrast. Across Lee County, forecast variables vary and join the embedding in the strongest model, and the flood map regains a positive ranking signal once the sampled area includes both floodplain and non-floodplain neighborhoods. The explanatory value of a variable is thus not a fixed property but depends on how it varies across the units and extent of analysis, an instance of the modifiable areal unit problem (Openshaw, 1984). Studies that compare pre-event predictors should therefore report the extent of analysis relative to the hazard field. Hyperlocal risk maps should combine forecast-driven, event-level scenarios with vulnerability-driven rankings within the community.

## 6.3. From prediction to preparedness

The comparison with flood maps addresses the question practitioners are most likely to ask of a new risk product: does it tell us anything the flood map does not? On both hurricanes the answer is yes, for two reasons. One is resolution. In low-lying coastal towns the map classifies nearly every street identically, and a map that assigns one class to every street cannot prioritize among them. The other is mechanism. A flood map encodes one hazard process, whereas observed damage integrates surge, wind, treefall, and debris with the construction standards that the map induces. Zone VE, where elevated, open-foundation construction is required, was less damaged than the AE interior on both events, so the map's highest tier marked the better-protected streets. None of this means that the learned prediction replaces the map. Adding flood zones to the model changed neither accuracy nor rankings, which indicates that the two products are complementary in function: the map defines regulatory exposure, and the prediction identifies where, within that exposure, damage is most likely. Property-level flood scores remain single-process hazard maps, and we expect, though have not tested, that they would benchmark similarly.

The predict–generate design makes the scenario component improvable by parts. Because generation quality tracks predictor quality, gains in Stage A transfer directly into better-calibrated imagery, while the gap to the real-image ceiling isolates the conditioning channel. This addresses a broader concern that perceptual realism is an insufficient criterion when generated images inform decisions (Ravuri & Vinyals, 2019). A tiered deployment follows. Embeddings alone provide regional triage. Pre-event street imagery, where it exists, adds household-scale evidence and the canvas for scenarios. Forecasts set the event-level scenario and, at regional extent, contribute to the ranking, and flood maps remain the regulatory reference layer. Showing residents generated images of damage on their own street, however, carries risks of alarm, complacency, and misuse out of context (Sheppard, 2005; Morss et al., 2016). Operational use should label scenarios persistently as simulated and display predicted severity and its uncertainty alongside each image. It should show contrasting scenarios rather than a single outcome, present the learned ranking alongside rather than instead of the flood map, and involve emergency managers in designing the interface.

## 6.4. Limitations

Several limitations qualify the findings. First, the evidence covers two Gulf Coast hurricanes, and the full framework, including generation, was evaluated only on Milton; other coasts, storm regimes, and multi-event training are needed before the results generalize. Second, the Ian evaluation involves protocol asymmetries: the fixed test split spans only six blocks, and the matched analysis covers the 21.7% of samples with Mapillary imagery, whose coverage bias reweighting mitigates but cannot remove. Third, the benchmark uses the current NFHL and treats it as a ranking device, which is not its regulatory purpose; it measures how the map performs when read as practitioners commonly read it. Fourth, the pre-disaster panoramas predate landfall by about a year, so seasonal and built-environment change may affect predictions. Fifth, severity consistency of generated images is measured by classifiers, and the damage-type labels derive from keyword rules; a structured evaluation by emergency managers and a manual verification of the weak labels are the next steps. Finally, generation is conditioned on three coarse severity instructions with the storm as a global condition; conditioning on continuous intensity, damage type, or surge depth is a natural extension.

# 7. Conclusion

This study developed a GeoAI framework that integrates multimodal pre-disaster information to predict street-level hurricane impacts, visualize them as post-disaster scenarios, and map them for preparedness in coastal communities, evaluated through case studies of Hurricanes Milton and Ian. The strongest pre-event models achieved 86–93% of the macro-F1 of models that see the post-disaster image, and their spatial damage rankings matched observed severity far more closely than rankings based on the conventionally used FEMA flood zones, which ranked damage in reverse within Horseshoe Beach and only weakly across Lee County. Street-view imagery and overhead foundation-model embeddings provided complementary information about different damage types, with the 10-m embedding the strongest single source, while hurricane forecasts contributed greater predictive value in the more geographically extensive case. The Milton case further demonstrated that severity-conditioned image generation can complement numerical forecasts with visual scenarios of potential post-disaster conditions, with fidelity that improves as the predictor improves.

This work advances spatial analysis by linking multimodal representations of pre-disaster environments to local damage variability, translating point-level predictions into priorities for streets and blocks, and assessing performance through leakage-audited, spatially grouped validation. It also shows that the value of forecasts and flood maps depends on the study extent relative to the hazard field, and provides a reusable benchmark of learned risk against regulatory products. These findings provide a foundation for anticipating and communicating local hurricane impacts before landfall, supporting proactive preparedness and resource prioritization. Future research will examine transferability across additional hurricanes and coastal regions, improve predictive accuracy and scenario fidelity, and evaluate the usefulness of the resulting maps and visualizations with emergency managers.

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

Yang, Y., Zou, L., & Jepson, W. (2026). Satellite-to-Street: Synthesizing post-disaster views from satellite imagery via generative vision models. arXiv preprint arXiv:2603.20697.

Yang, Y., Zou, L., Zhou, B., Li, D., Lin, B., Abedin, J., & Yang, M. (2025). Hyperlocal disaster damage assessment using bi-temporal street-view imagery and pre-trained vision models. Computers, Environment and Urban Systems, 121, Article 102335. https://doi.org/10.1016/j.compenvurbsys.2025.102335

Zhai, W., & Peng, Z.-R. (2020). Damage assessment using Google Street View: Evidence from Hurricane Michael in Mexico Beach, Florida. Applied Geography, 123, Article 102252. https://doi.org/10.1016/j.apgeog.2020.102252

Zhang, F., Zhou, B., Liu, L., Liu, Y., Fung, H. H., Lin, H., & Ratti, C. (2018). Measuring human perceptions of a large-scale urban region using machine learning. Landscape and Urban Planning, 180, 148–160. https://doi.org/10.1016/j.landurbplan.2018.08.020

Zhang, L., Rao, A., & Agrawala, M. (2023). Adding conditional control to text-to-image diffusion models. In Proceedings of the IEEE/CVF International Conference on Computer Vision (pp. 3836–3847).

Zhang, R., Isola, P., Efros, A. A., Shechtman, E., & Wang, O. (2018). The unreasonable effectiveness of deep features as a perceptual metric. In Proceedings of the IEEE Conference on Computer Vision and Pattern Recognition (pp. 586–595).

Zhang, X., Xue, Z., Prevatt, D. O., Bridge, J. A., Xu, S., & Zhao, X. (2026). Post-hurricane building damage assessment using street-view imagery and structured data: A multimodal deep learning approach. Urban Lifeline, 4, Article 14. https://doi.org/10.1007/s44285-026-00070-x
