<!-- Plain-text extraction of 2026-10-13_SAM2027_extended_abstract_final.docx (the version submitted to SAM). The .docx is the source of truth; tables and Equation 1 are omitted. -->

# Seeing Hurricane Damage Before It Happens: Multimodal GeoAI for Street-Level Prediction and Visualization

Yifan Yang1, Lei Zou1

1Department of Geography, Texas A&M University, 3147 TAMU, College Station, TX 77843, USA

Email: {yyang295; lzou}@tamu.edu

## Abstract

Street-view disaster studies remain retrospective, and preparedness products such as Federal Emergency Management Agency (FEMA) flood maps cannot separate damage on adjacent streets. We present a three-stage GeoAI framework that uses multimodal pre-event information, including street-view imagery, 10-m AlphaEarth embeddings, hurricane forecasts, and geospatial context, to predict, generate, and visualize street-level hurricane damage. Stage A predicts damage severity, Stage B generates a severity-conditioned post-disaster image of each street, and Stage C integrates both into risk maps and inspection rankings. On Hurricane Milton (2,556 pre/post street-view pairs), pre-event information recovers 93% of a post-disaster image model’s macro-F1, with AlphaEarth the strongest single source; street-segment rankings reach Spearman ρ = 0.79, whereas FEMA flood zones rank damage in reverse (ρ = −0.27). On Hurricane Ian (4,078 samples), pre-event models recover 86–93% of the post-disaster benchmark and rank spatial blocks at ρ = 0.83, against 0.47 for flood zones.

## 1. Introduction

Hurricane damage varies sharply between neighboring streets (Zhai and Peng 2020; Yang et al. 2025). Street-view images capture ground-level details of facades, vegetation, and utility lines that overhead imagery misses (Biljecki and Ito 2021), and post-disaster street-view imagery has been used to assess hurricane damage (Zhai and Peng 2020; Yang et al. 2025; Zhang et al. 2026), but such assessments cannot inform preparation. Growing hurricane intensity and frequency call for shifting from reactive response toward proactive preparedness: pre-landfall forecasts can help responders and communities anticipate risks, prioritize resources, and act before damage occurs.

Conventional preparedness products, e.g., FEMA’s National Flood Hazard Layer (FEMA 2023), have documented limitations in capturing hurricane and flood losses (Blessing et al. 2017; Wing et al. 2018) and are not designed to forecast street-level damage from an approaching storm. Meanwhile, regularly updated street-view archives, operational hurricane forecasts, and 10-m geospatial foundation-model embeddings (Brown et al. 2025; Mai et al. 2024) are making pre-disaster conditions increasingly observable. Integrating these sources links local built and natural conditions with anticipated storm characteristics, yet no study has attempted to merge them for street-level damage prediction.

This study develops a GeoAI framework that integrates multimodal pre-disaster information with machine learning and generative AI to accomplish three tasks: (1) predict the location and severity of street-level damage before hurricane landfall; (2) generate severity-conditioned street-view images depicting potential post-disaster conditions to support risk awareness; and (3) integrate damage forecasts and generated imagery into risk maps to inform disaster preparedness. This investigation is guided by two research questions: (RQ1) To what extent can pre-hurricane information predict street-level damage? (RQ2) How do different pre-hurricane data sources contribute to street-level damage prediction? By linking damage forecasting, scenario visualization, and risk mapping, this framework translates pre-hurricane information into actionable insights about potential local impacts. These capabilities can support proactive preparedness by helping responders and communities identify vulnerable locations, prioritize resources, and plan protective actions to reduce losses and strengthen resilience.

## 2. Data and Methods

### 2.1 Two hurricane case studies

The two cases differ in extent and imagery availability (Table 1; Figure 1). Horseshoe Beach, a 1.4 km × 1.0 km Gulf Coast town struck by 2024 Hurricane Milton, has pre- and post-hurricane street-view pairs captured in 2023 and 2024 at the same locations (Yang et al. 2025). The 2022 Hurricane Ian case spans Lee County, with post-event Mapillary images, 886 of which have a pre-landfall Mapillary image of the same spot. All samples carry human-labeled damage severities (Mild, Moderate, and Severe). Validation and ranking units are each sample’s nearest OpenStreetMap street segment in Horseshoe Beach and 0.005° (≈500 m) grid blocks in Lee County; units with fewer than five samples are excluded, leaving 40 segments and 166 blocks. FEMA flood zones serve as a benchmark, not as model inputs.

Table 1. Datasets for the two hurricanes.

[Table omitted; see the .docx]

Figure 1. Study areas. (a) Milton and Ian best tracks. (b, c) Samples colored by observed severity.

### 2.2 Predict, generate, and integrate

Stage A (Figure 2) predicts severity with a random forest on four pre-event feature families: DINOv2 features of the pre-disaster image (Oquab et al. 2024); the AlphaEarth embedding at each point and its 10-m neighborhood; National Hurricane Center (NHC) advisory features frozen before landfall; and geospatial context (structures, elevation, land cover, roads). Stage B fine-tunes InstructPix2Pix (Brooks et al. 2023) on the Milton pairs so that a severity-encoded instruction turns a pre-disaster panorama into a post-storm street-view scenario, with severity supplied by Stage A. Stage C integrates both outputs: it aggregates out-of-fold class probabilities pic (c = 0, 1, 2 for Mild, Moderate, Severe) of the samples Sk in each street segment or block k into expected severity (Equation 1) and ranks units for inspection.

Validation controls temporal and spatial leakage. An automated filter excludes retrospective best-track variables. Folds are grouped by street segment (Milton) or spatial block (Ian), so no unit spans training and testing data. Rankings are scored with Spearman ρ against observed mean severity and compared with FEMA zone tier (X < AE < VE) and the share of samples in the Special Flood Hazard Area (SFHA).

Figure 2. The predict–generate–integrate framework: multimodal pre-event inputs feed Stage A, whose severity probabilities drive Stage B (InstructPix2Pix) and Stage C (expected-severity ranking against FEMA flood zones). Stage B is evaluated on Milton only.

## 3. Results

### 3.1 Stage A: Predicting street-level damage

For Milton, the combined pre-event model reaches a macro-F1 of 0.599, or 93% of a post-disaster image oracle (0.646) (Table 2). The oracle itself is bounded by label noise: three-level severity judgments of a 360° scene are ambiguous between Mild and Moderate (oracle F1 0.48 for Mild, 0.79 for Severe), so the share of the oracle recovered is the better summary. Within one town, hurricane forecasts carry little signal (0.31). Pre-disaster images carry much of the signal (0.56), and the 10-m embedding carries the most of any single source (0.60).

Table 2. Milton severity classification, five-fold cross-validation grouped by street segment (fold mean ± SD).

[Table omitted; see the .docx]

Image and embedding features dominate permutation importance; elevation, hazard, land-cover, and structure features each change macro-F1 by less than 0.01 (Figure 3a). The viewpoints complement each other: the overhead embedding better anticipates fallen trees and structural damage, whereas street view retains an edge for power lines visible only from the ground (Figure 3b).

Figure 3. Milton. (a) Feature-family permutation importance. (b) Damage-type ROC-AUC by viewpoint.

Ian reproduces the result at county extent (Figure 4). AlphaEarth alone recovers 87.5% of the post-disaster macro-F1 (Milton: 92.5%), and on the 886 samples with pre-event imagery, pre-event models recover 86–93% of a same-fold oracle. Unlike in Horseshoe Beach, forecasts join the embedding in the strongest model, because Ian’s hazard field varies across the county.

Figure 4. (a) AlphaEarth versus post-disaster image model for both hurricanes. (b) Share of oracle macro-F1 on Ian samples with pre-event imagery.

### 3.2 Stage B: Severity-conditioned scenarios

Generated scenes preserve the depicted street (LPIPS 0.37–0.39, SSIM 0.46–0.47), whereas a retrieval baseline shows a different place (Figure 5). Severity consistency, read by an independent probe, rises from 0.31 without conditioning to 0.40 with predicted severity and 0.48 with true severity, so scenarios improve with the Stage A predictor.

Figure 5. Five held-out Horseshoe Beach streets: input, observed post-storm image, and three generations.

### 3.3 Stage C: Integrated prioritization versus FEMA flood zones

Across 40 Horseshoe Beach segments, the full model ranks damage at ρ = 0.79; the mapped variant reaches 0.77 (Figure 6b). Streets that FEMA rates as higher hazard were, on average, less damaged than streets rated safer (ρ = −0.27; Figure 6c). Across 166 Lee County blocks, the pre-event model concentrates risk on the barrier islands where damage occurred (ρ = 0.83; Figure 6e), whereas the SFHA share ranks blocks at ρ = 0.47 (Figure 6f).

Figure 6. Unit-level risk for both hurricanes. (a–c) Horseshoe Beach street segments and (d–f) Lee County 0.005° blocks: observed severity, pre-event model, and FEMA rating (zone tier; SFHA share).

The flood map fails in Horseshoe Beach for two reasons (Figure 7). It barely discriminates, with 99.8% of points inside the SFHA, and its remaining contrast runs opposite to damage: the VE coastal high-hazard zone had 11.5% Severe samples, the AE interior 32.2%. VE streets have elevated, open-foundation homes and little canopy, whereas treefall and debris concentrated in the vegetated interior. Adding flood zones as features changes macro-F1 by less than 0.01: the map defines regulatory exposure, and the learned ranking prioritizes within it.

Figure 7. (a) Horseshoe Beach flood zones and damage. (b) Severity by zone. (c, d) Ranking skill of FEMA (gray) and models (blue).

## 4. Conclusion

This study developed a GeoAI framework that integrates multimodal pre-disaster information to forecast street-level hurricane impacts in coastal communities, evaluated through case studies of Hurricanes Milton and Ian. The strongest pre-event models achieved approximately 93% of the macro-F1 of models using post-disaster images, while their spatial damage rankings more closely matched observed severity than rankings based on conventionally used FEMA flood zones. Street-view imagery and overhead embeddings provided complementary information about different damage types, while hurricane forecasts contributed greater predictive value in the more geographically extensive case. This work advances spatial analysis by linking multimodal representations of pre-disaster environments to local damage variability and translating point-level predictions into priorities for streets and blocks, with performance assessed through spatially grouped validation. The Milton case further demonstrated how severity-conditioned image generation can complement numerical forecasts with visual scenarios of potential post-disaster conditions. These findings provide a foundation for anticipating and communicating local hurricane impacts before landfall, supporting proactive preparedness and resource prioritization. Future research will examine transferability across additional hurricanes and coastal regions, improve predictive accuracy and scenario fidelity, and evaluate the usefulness of the resulting maps and visualizations with emergency managers.

## References

Biljecki F and Ito K, 2021, Street view imagery in urban analytics and GIS: A review. Landscape and Urban Planning, 215:104217.

Blessing R, Sebastian A and Brody SD, 2017, Flood risk delineation in the United States: How much loss are we capturing? Natural Hazards Review, 18(3):04017002.

Brooks T, Holynski A and Efros AA, 2023, InstructPix2Pix: Learning to follow image editing instructions. In: Proceedings of the IEEE/CVF Conference on Computer Vision and Pattern Recognition, Vancouver, Canada, 18392–18402.

Brown CF, Kazmierski MR, Pasquarella VJ, Rucklidge WJ, Samsikova M, Zhang C, et al., 2025, AlphaEarth Foundations: An embedding field model for accurate and efficient global mapping from sparse label data. arXiv preprint arXiv:2507.22291.

Federal Emergency Management Agency, 2023, National Flood Hazard Layer (NFHL). FEMA Flood Map Service Center, Washington, DC, USA.

Mai G, Huang W, Sun J, Song S, Mishra D, Liu N, et al., 2024, On the opportunities and challenges of foundation models for GeoAI (vision paper). ACM Transactions on Spatial Algorithms and Systems, 10(2):1–46.

Oquab M, Darcet T, Moutakanni T, Vo H, Szafraniec M, Khalidov V, et al., 2024, DINOv2: Learning robust visual features without supervision. Transactions on Machine Learning Research.

Wing OEJ, Bates PD, Smith AM, Sampson CC, Johnson KA, Fargione J and Morefield P, 2018, Estimates of present and future flood risk in the conterminous United States. Environmental Research Letters, 13(3):034023.

Yang Y, Zou L, Zhou B, Li D, Lin B, Abedin J and Yang M, 2025, Hyperlocal disaster damage assessment using bi-temporal street-view imagery and pre-trained vision models. Computers, Environment and Urban Systems, 121:102335.

Zhai W and Peng Z-R, 2020, Damage assessment using Google Street View: Evidence from Hurricane Michael in Mexico Beach, Florida. Applied Geography, 123:102252.

Zhang X, Xue Z, Prevatt DO, Bridge JA, Xu S and Zhao X, 2026, Post-hurricane building damage assessment using street-view imagery and structured data: A multimodal deep learning approach. Urban Lifeline, 4:14.
