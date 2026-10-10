<!-- Plain-text extraction of 2026-10-10_SAM2027_extended_abstract.docx for diffing; the .docx is the source of truth. Tables are flattened and Equation 1 is omitted. -->

# Seeing Hurricane Damage Before It Happens: A Multimodal GeoAI Framework for Predicting, Generating, and Prioritizing Street-Level Impacts

Yifan Yang1, Lei Zou1

1Department of Geography, Texas A&M University, 3147 TAMU, College Station, TX 77843, USA

Email: {yyang295; lzou}@tamu.edu

## Abstract

Street-view disaster studies remain retrospective, and preparedness products such as FEMA flood maps cannot separate damage on adjacent streets. We present a three-stage GeoAI framework that uses only pre-event information: street-view imagery, 10-m AlphaEarth embeddings, hurricane forecasts, and geospatial context. Stage A predicts street-level damage severity, Stage B generates a severity-conditioned post-storm image of each street, and Stage C integrates both into risk maps and inspection rankings. On Hurricane Milton (2,556 pre/post street-view pairs), pre-event information recovers 93% of a post-disaster image model’s macro-F1, with AlphaEarth the strongest single source; street-segment rankings reach Spearman ρ = 0.79, whereas FEMA flood zones rank damage in reverse (ρ = −0.27). On Hurricane Ian (4,078 samples), pre-event models recover 86–93% of the post-disaster benchmark and rank spatial blocks at ρ = 0.83, against 0.47 for flood zones.

## 1. Introduction

Hurricane damage varies sharply between neighboring streets (Zhai and Peng 2020; Yang et al. 2025). Street-view images record facades, vegetation, and utility lines that aerial sensors miss (Biljecki and Ito 2021), yet street-view damage assessment relies on post-event imagery and cannot inform preparation. Pre-event data have meanwhile expanded to street-view archives, operational forecasts, and 10-m geospatial foundation-model embeddings (Brown et al. 2025; Mai et al. 2024), but no study has compared them for street-level damage prediction. The usual preparedness product, FEMA’s National Flood Hazard Layer (FEMA 2023), is a weak regional loss predictor (Blessing et al. 2017; Wing et al. 2018) and is untested at the street scale.

The problem raises two classic spatial-analysis issues: spatial dependence and the scale at which each variable carries signal. RQ1: To what extent can street-level hurricane damage be predicted from pre-event information? RQ2: What complementary information do the sources provide across viewpoints, damage types, and spatial extents, and does it hold across hurricanes? We answer both with a predict–generate–integrate framework validated on Hurricanes Milton and Ian.

## 2. Data and Methods

### 2.1 Two hurricane case studies

The two cases differ in extent and imagery (Table 1; Figure 1). Horseshoe Beach, a 1.4 km × 1.0 km Gulf Coast town struck by Hurricane Milton, has street-view pairs captured in 2023 and 2024 at identical locations and headings (Yang et al. 2025). The Hurricane Ian case spans Lee County, from barrier islands to inland neighborhoods, with post-event Mapillary images, 886 of which have a pre-landfall Mapillary image of the same spot. All samples carry human severity labels (Mild, Moderate, Severe). FEMA flood zones serve as a benchmark, not as model inputs.

Table 1. Datasets for the two hurricanes.

Hurricane Milton (2024)

Hurricane Ian (2022)

Study area

Horseshoe Beach, FL; 1.4 × 1.0 km

Lee County, FL; ≈ 37 × 34 km

Street-view samples

2,556 pre/post pairs

4,078 post-event; 886 with pre-event

Mild / Moderate / Severe

657 / 1,196 / 703

1,394 / 1,522 / 1,162

Pre-event inputs

AlphaEarth 2023; NHC AL142024; context

AlphaEarth 2021; NHC AL092022; context

Validation unit

40 street segments

166 spatial blocks

Stages evaluated

A, B, C

A, C

Figure 1. Study areas. (a) Milton and Ian best tracks. (b, c) Samples colored by observed severity.

### 2.2 Predict, generate, and integrate

Stage A (Figure 2) predicts severity with a random forest on four pre-event feature families: DINOv2 features of the pre-disaster image (Oquab et al. 2024); the AlphaEarth embedding at each point and its 10-m neighborhood; NHC advisory features frozen before landfall; and context from the National Structure Inventory, elevation, NLCD land cover, and OpenStreetMap. Stage B fine-tunes InstructPix2Pix (Brooks et al. 2023) on the Milton pairs so that a severity-encoded instruction turns a pre-disaster panorama into a post-storm scenario, with severity supplied by Stage A. Stage C integrates both outputs: it aggregates out-of-fold class probabilities pic (c = 0, 1, 2 for Mild, Moderate, Severe) of the samples Sk in each street segment or block k into expected severity (Equation 1), ranks units for inspection, and attaches each street’s scenario.

(1)

Validation controls temporal and spatial leakage. An automated filter excludes retrospective best-track variables, which in an early run inflated hazard-only macro-F1 from 0.31 to 0.43. Folds are grouped by street segment (Milton) or spatial block (Ian), so no unit spans training and test data. Rankings are scored with Spearman ρ against observed mean severity and compared with FEMA zone tier (X < AE < VE) and the share of samples in the Special Flood Hazard Area (SFHA).

Figure 2. The predict–generate–integrate framework: four pre-event inputs (top) feed Stages A–C, which deliver street scenarios and a ranked risk map (bottom). Stage B is evaluated on Milton only.

## 3. Results

### 3.1 Stage A: Predicting street-level damage

For Milton, the combined pre-event model reaches a macro-F1 of 0.599, or 93% of a post-disaster image oracle (0.646) (Table 2). Within one town, forecasts carry little signal (0.31); even NHC surge rasters place 97% of the town in one class. Pre-disaster images carry much of the signal (0.56), and the 10-m embedding the most of any single source (0.60).

Table 2. Milton severity classification, five-fold cross-validation grouped by street segment (fold mean ± SD).

Feature set (random forest)

Macro-F1

Balanced acc.

F1 Mild / Moderate / Severe

Hazard forecast only

0.305 ± 0.052

0.325

0.27 / 0.39 / 0.27

Handcrafted street-view features

0.502 ± 0.090

0.504

0.49 / 0.61 / 0.48

Deep pre-disaster street view (DINOv2)

0.564 ± 0.121

0.554

0.54 / 0.68 / 0.56

Street view + environment + hazard

0.569 ± 0.110

0.560

0.54 / 0.68 / 0.57

AlphaEarth embedding only (10 m, 2023)

0.597 ± 0.073

0.585

0.55 / 0.69 / 0.65

All pre-event sources + AlphaEarth

0.599 ± 0.110

0.584

0.57 / 0.71 / 0.62

Oracle: deep post-disaster street view

0.646 ± 0.095

0.634

0.48 / 0.74 / 0.79

Image and embedding features dominate permutation importance; elevation, hazard, land-cover, and structure features each change macro-F1 by less than 0.01 (Figure 3a). The viewpoints are complementary: the overhead embedding better anticipates fallen trees and structural damage, whereas street view keeps an edge for power lines, visible only from the ground (Figure 3b).

Figure 3. Milton. (a) Feature-family permutation importance. (b) Damage-type ROC-AUC by viewpoint.

Ian reproduces the result at county extent (Figure 4). AlphaEarth alone recovers 87.5% of the post-disaster macro-F1 (Milton: 92.5%), and on the 886 samples with pre-event imagery, pre-event models recover 86–93% of a same-fold oracle, robust to reweighting for uneven Mapillary coverage. Unlike in Horseshoe Beach, forecasts join the embedding in the strongest model, because Ian’s hazard field varies across the county.

Figure 4. (a) AlphaEarth versus post-disaster image model for both hurricanes. (b) Share of oracle macro-F1 on Ian samples with pre-event imagery.

### 3.2 Stage B: Severity-conditioned scenarios

Generated scenes preserve the depicted street (LPIPS 0.37–0.39, SSIM 0.46–0.47), whereas a retrieval baseline shows a different place (Figure 5). Severity consistency, read by an independent probe, rises from 0.31 without conditioning to 0.40 with predicted severity and 0.48 with true severity, so scenarios improve with the Stage A predictor.

Figure 5. Five held-out Horseshoe Beach streets: input, observed post-storm image, and three generations.

### 3.3 Stage C: Integrated prioritization versus FEMA flood zones

Across 40 Horseshoe Beach segments, the full model ranks damage at ρ = 0.79 and recovers eight of the ten most damaged segments; the mapped variant reaches 0.77 and AlphaEarth alone 0.74 (Figure 6). Both reference rankings are inverted: lower-lying streets (ρ = −0.16) and streets FEMA rates as higher hazard (ρ = −0.27) were, on average, less damaged than streets rated safer.

Figure 6. Horseshoe Beach segment risk. (a) Observed. (b) Pre-event model. (c) Low elevation. (d) FEMA zone tier.

The flood map fails in Horseshoe Beach for two reasons (Figure 7). It barely discriminates, with 99.8% of points inside the SFHA, and its remaining contrast runs opposite to damage: the VE coastal high-hazard zone had 11.5% Severe samples, the AE interior 32.2%. VE streets have elevated, open-foundation homes and no canopy, whereas Milton’s treefall and debris concentrated in the vegetated interior. Across Lee County, flood zones regain a weak signal over 166 blocks (ρ = 0.47), which the model nearly doubles (0.82–0.83). Adding flood zones as features changes macro-F1 by less than 0.01 at either event: the map defines regulatory exposure, and the learned ranking prioritizes within it.

Figure 7. (a) Horseshoe Beach flood zones and damage. (b) Severity by zone. (c, d) Ranking skill of FEMA (gray) and models (blue).

## 4. Conclusion

Across two hurricanes, much street-level damage is predictable before landfall. Stage A predicts it, Stage B shows each street’s scenario, and Stage C integrates both into an inspection map that, unlike the flood map, ranks streets by the damage they received. For spatial analysis, we contribute a leakage-audited validation protocol grouped by street segment or block, evidence that the value of forecasts and flood maps depends on study extent relative to the hazard field, and a reusable benchmark of learned risk against regulatory products. The full paper will add an evaluation of the scenarios by emergency managers.

## References

Biljecki, F., & Ito, K. (2021). Street view imagery in urban analytics and GIS: A review. Landscape and urban planning, 215, 104217.

Blessing, R., Sebastian, A., & Brody, S. D. (2017). Flood risk delineation in the United States: How much loss are we capturing?. Natural Hazards Review, 18(3), 04017002.

Brooks, T., Holynski, A., & Efros, A. A. (2023, June). Instructpix2pix: Learning to follow image editing instructions. In 2023 IEEE/CVF Conference on Computer Vision and Pattern Recognition (CVPR) (pp. 18392-18402). IEEE.

Brown, C. F., Kazmierski, M. R., Pasquarella, V. J., Rucklidge, W. J., Samsikova, M., Zhang, C., ... & Kohli, P. (2025). Alphaearth foundations: An embedding field model for accurate and efficient global mapping from sparse label data. arXiv preprint arXiv:2507.22291.

Federal Emergency Management Agency, 2023, National Flood Hazard Layer (NFHL). FEMA Flood Map Service Center, Washington, DC, USA.

Mai, G., Huang, W., Sun, J., Song, S., Mishra, D., Liu, N., ... & Lao, N. (2024). On the opportunities and challenges of foundation models for geoai (vision paper). ACM Transactions on Spatial Algorithms and Systems, 10(2), 1-46.

Oquab, M., Darcet, T., Moutakanni, T., Vo, H., Szafraniec, M., Khalidov, V., ... & Bojanowski, P. (2024). DINOv2: Learning robust visual features without supervision. Transactions on Machine Learning Research.

Wing, O. E., Bates, P. D., Smith, A. M., Sampson, C. C., Johnson, K. A., Fargione, J., & Morefield, P. (2018). Estimates of present and future flood risk in the conterminous United States. Environmental Research Letters, 13(3), 034023.

Yang, Y., Zou, L., Zhou, B., Li, D., Lin, B., Abedin, J., & Yang, M. (2025). Hyperlocal disaster damage assessment using bi-temporal street-view imagery and pre-trained vision models. Computers, Environment and Urban Systems, 121, 102335.

Zhai, W., & Peng, Z. R. (2020). Damage assessment using google street view: Evidence from hurricane Michael in Mexico beach, Florida. Applied geography, 123, 102252.
