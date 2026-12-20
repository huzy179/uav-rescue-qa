# Chapter 7. Results and Discussion

> **Draft note (remove in the final document).** English version of `docs/luan_van/chuong5.md` (24/11/2026), after the flood test set was locked and evaluated (`docs/results/flood.md`). Every number is copied from `docs/results/` (each table names its source file), which in turn copies from CSV files in `runs/`. Results labelled **Preliminary** or **Simulation** keep that label. Tables are numbered consecutively in this chapter (the Vietnamese draft used provisional numbers). Figures 7.1 and 7.3 and the two dispatch screenshots were inserted on 26/11/2026, Figure 7.2 on 5/12/2026 (drawn by the thesis figure tool from the flood evaluation CSV files). Figures 7.4–7.7 (altitude, confirmation, alert gallery, latency) were added on 11/12/2026, drawn by the same tool from `runs/rq3/altitude/summary.csv`, the `track_eval.json` files of sequence v21, `runs/sds/val-m100-DJI_0001-v21/geo/confirmations.jsonl` with the sequence frames, and `runs/rq3/network/summary.csv`. The flood-frames figure was dropped on 11/12/2026 for the submitted version (decision #12: flood frames are copyrighted; they are shown only at the defence); the qualitative SeaDronesSee figure (Figure 7.9) was added after the defence; the dispatch screenshots are Figures 7.10 and 7.11.

This chapter reports the results for the three research questions. Each sub-question (Table 1.2) has its own subsection: the table, what it shows, and its limitations. Data, metrics and experiment codes were defined in Chapter 6 and are repeated here only where needed to read a table correctly.

Three conventions apply throughout the chapter:

- **AP50** is average precision at IoU 0.5, computed from predictions at confidence threshold 0.001. **Operating recall** is the share of people detected at confidence 0.25, the threshold a deployed system would use.
- **95% CI** is a 95% bootstrap confidence interval [@efron1979bootstrap] with 1,000 resamples, resampling images, or whole videos when images come from the same video [SeaDronesSee, flood test set; @field2007clustered].
- When two models are compared, "**significant**" means that the 95% confidence interval of the **difference** (paired bootstrap, the same resampled images for both models) does not contain 0. Two overlapping individual intervals do not mean that two models are equal (Chapter 6, Section 6.3.2).

Table 7.1 gives the main finding for each sub-question before the details. Every number in it is repeated from the table or section named in its last column, where its source and confidence interval are given; the "Evidence" column keeps the labels used in this chapter (measured, preliminary, simulation).

**Table 7.1.** Summary of the results by sub-question (Table 1.2). Main model = fine-tuned on VisDrone and AFO (E2c); base model = YOLO26s pre-trained on COCO (E1); recall = operating recall at confidence 0.25, IoU 0.5.

| Code | Main finding | Evidence | Where |
|----|------------------------------------------|--------------|----------|
| RQ1a | The main model needs about 6–8 px on a person to keep a recall of about 0.5; at 4–6 px it finds 0.256 (base model 0.006). On the flood test set the highest recall below 8 px is 0.216. | Preliminary (SeaDronesSee); measured (flood) | Tables 7.3, 7.4 |
| RQ1b | Data matter most: fine-tuning on VisDrone raises AP50 below 8 px from 0.167 to 0.554; adding AFO recovers people in water (+0.421 on AFO test); adding C2A costs small people. | Measured | Tables 7.6–7.8 |
| RQ1c | On medium-resolution images the P2 head adds only +0.012 AP50 below 8 px, against +0.388 from data; tiling does not beat the full image at 1280 on VisDrone. | Measured | Tables 7.6, 7.10; Section 7.1.3 |
| RQ1d | On 4K images, downscaling to 10 px by altitude beats tiling at original resolution: +0.296 AP50 and +0.205 recall, significant. | Preliminary | Table 7.11 |
| RQ1e | No separate effect of glare, blur or floating debris could be measured on 188 frames; the tags themselves agree only 0.649 and 0.595 between two labelling passes. On-screen text causes no false alarms on the Thai Nguyen video. | Measured | Table 7.12; Section 7.1.5 |
| RQ1f | On flood images the base model has the highest AP50 (0.269 versus 0.148; 0.286 versus 0.233 without the unlabelled frame), as on SeaDronesSee and unlike VisDrone; the main model has higher recall for small people. | Measured | Tables 7.4, 7.5, 7.13 |
| RQ1g | With tiling, the main model detects well at 6–45 px (0.156–1.172% of a 4K frame side) and not at all below 4 px or from 181 px; the base model is good at 45–256 px. From 362 px the main model splits a person into 10.706 extra boxes on average. | Preliminary | Tables 7.14–7.16 |
| RQ1h | Combining the two models at 45 px raises the main model's AP50 on the flood test set from 0.1482 to 0.1681 (significant), still below the base model (0.2688). | Measured (flood, one run); threshold chosen on SeaDronesSee | Table 7.17 |
| RQ2a | TensorRT FP16 is 1.833–3.028 times faster than PyTorch with almost no loss; INT8 loses 0.109 of the recall below 8 px at the same threshold. | Measured (T4, relative) | Tables 7.18, 7.19 |
| RQ2b | Two groups on the Pareto front: full image (39.90–44.58 frames per second at p95, recall 0.443–0.468) and altitude-based downscaling (11.58–11.98 frames per second, recall 0.554–0.580); FP16 with downscaling is selected. | Measured (T4, relative) | Table 7.20 |
| RQ2c | Orin NX and Orin Nano Super process only 4 of 8 frames per second at 30–50 m and miss 0.067 at 30 m: weak devices fall short exactly when flying low. | Simulation; Jetson profiles are estimates | Table 7.21 |
| RQ3a | No single rate suits every altitude; computing the rate from altitude cuts the miss rate at 30 m from 0.567 (fixed rate) to 0.033, and at 120 m runs 71.7 frames in 60 s instead of 120 without misses. | Simulation | Tables 7.22, 7.23 |
| RQ3b | At 2 frames per second, grouping on ground coordinates alerts 12 of 19 people on sequence v21, ByteTrack 2; at 10 frames per second ByteTrack is nearly as good with far fewer false alerts. | Preliminary (real video); simulation | Tables 7.24, 7.25 |
| RQ3c | The 1σ circle contains only 0.278 of the people; the 95% search area (radius 2.448σ) contains every person when GPS σ is up to 3 m, but only 0.763–0.833 at σ 5 m. | Simulation | Table 7.26 |
| RQ3d | With link probing no alert is lost; at packet loss 0.5 the maximum latency falls from 41.167 s to 8.333 s. | Simulation | Tables 7.27, 7.28 |
| RQ3e | Merging at the ground station with a 5 m radius turns 37 alerts into 19 incidents on v21 without dropping any alert. | Preliminary (real video) | Table 7.29 |

## 7.1 Research Question 1: Detecting Small People

### 7.1.1 How Small Can a Person Be Before Being Missed (RQ1a)

**Base model.** Table 7.2 is the starting point: YOLO26s [@ultralytics2026yolo26] pre-trained on COCO [@lin2014coco], run on the full image at two input sizes, on VisDrone val [@zhu2022visdrone].

**Table 7.2.** Base model on VisDrone val, IoU 0.5 (`visdrone_baseline.md`).

| Setting | Size group | AP50 | Operating recall | Maximum recall |
|---|---|---|---|---|
| Full image, 640 input (E0) | all | 0.277 | 0.151 | 0.467 |
| | < 8 px | 0.050 | 0.007 | 0.105 |
| | 8–16 px | 0.255 | 0.105 | 0.462 |
| Full image, 1280 input (E1) | all | 0.497 | 0.322 | 0.720 |
| | < 8 px | 0.167 | 0.053 | 0.401 |
| | 8–16 px | 0.507 | 0.304 | 0.753 |
| | 16–32 px | 0.716 | 0.539 | 0.913 |
| | > 32 px | 0.836 | 0.733 | 0.966 |

Two points follow. First, **input size matters before anything else**: resizing to 640 leaves more than half of the people undetected at any threshold (maximum recall 0.467), as the table of pixels by altitude (Table 1.1) predicts. Second, **the base model "sees" small people but is not confident about them**: at 1280 input, maximum recall for people below 8 px is 0.401 but operating recall only 0.053. Most small people receive a box, but with confidence below the threshold. This is the direct motivation for fine-tuning (Section 7.1.2).

Lowering IoU from 0.5 to 0.3 raises AP for people below 8 px from 0.167 to 0.339 (E1): for a person a few pixels wide, most "misses" at IoU 0.5 are boxes a few pixels off. For rescue, a box a few pixels off around the right person is still useful, so every table for people below 8 px is also reported at IoU 0.3 (Section 6.3.1).

**Recall by pixels on the person.** To locate the miss threshold more precisely than four size groups allow, 4K SeaDronesSee images were downscaled by factors 1, 2, 3, 4 and 6, and tiled so that one image pixel equals one network input pixel at every level. The number of pixels on the person is then the only variable that changes (Table 7.3, Figure 7.1).

**Table 7.3.** Operating recall by the person's short side on downscaled SeaDronesSee. Bootstrap by video (`e6_sds_pilot.md`). **Preliminary.**

| Short side (px) | People | Base model (E1) | Main model (E2c) |
|---|---|---|---|
| 0–4 | 24 | 0.000 | 0.000 |
| 4–6 | 160 | 0.006 | 0.256 |
| 6–8 | 257 | 0.047 | 0.494 |
| 8–11 | 500 | 0.124 | 0.532 |
| 11–16 | 758 | 0.210 | 0.588 |
| 16–23 | 868 | 0.198 | 0.624 |
| 23–32 | 655 | 0.260 | 0.537 |
| 32–45 | 706 | 0.357 | 0.516 |
| 45–64 | 492 | 0.514 | 0.390 |
| 64–91 | 357 | 0.529 | 0.261 |
| ≥ 91 | 498 | 0.637 | 0.133 |

![**Figure 7.1.** Operating recall by person size on downscaled SeaDronesSee. The horizontal axis is the short side of the person after downscaling; shaded bands are 95% confidence intervals from the bootstrap by video (`e6_sds_pilot.md`). **Preliminary.**](figures/fig7_1_recall_by_pixels.png){width=90%}

Below 4 px neither model detects anyone, and at 4–6 px the base model detects almost no one (0.006) while the main model still finds 0.256; for the main model to keep a recall of about 0.5, a person needs at least about 6–8 px. This is an upper bound on flight altitude: with a 4K camera and an 82° field of view it corresponds to a specific maximum altitude (Table 1.1). Table 7.3 also shows something unexpected: **the main model drops sharply for large people** (from 45 px upwards it is worse than the base model). Section 7.1.4 addresses this weakness.

Limitations: 1,055 people appear at five downscaling levels, so the size groups are not independent; there are only 11 videos, so the intervals are very wide (the full table with intervals is in the result files listed in Appendix B; `e6_sds_pilot.md`); downscaling does not reproduce the sensor noise and blur of a real camera.

**On the flood test set.** Table 7.4 is the main result of research question 1 on the target data: five models fixed in advance, each run once after the set was locked (188 frames, 509 people, Section 6.2.2), with bootstrap over the 9 sources (`flood.md`); Figure 7.2 shows the operating recall from the same table.

**Table 7.4.** AP50 and operating recall on the flood test set. Confidence 0.25, IoU 0.5; the last column is AP50 for people below 8 px at IoU 0.3. In brackets: 95% CI.

| Model | Metric | All | < 8 px | 8–16 px | 16–32 px | > 32 px | < 8 px, IoU 0.3 |
|---|---|---|---|---|---|---|---|
| Base (E1) | AP50 | 0.269 (0.183–0.411) | 0.123 (0.015–0.258) | 0.124 (0.092–0.182) | 0.332 (0.182–0.585) | 0.661 (0.515–0.911) | 0.298 (0.070–0.414) |
| | Recall | 0.216 (0.164–0.332) | 0.057 (0.000–0.085) | 0.098 (0.067–0.159) | 0.279 (0.147–0.522) | 0.588 (0.429–0.781) | |
| Fine-tuned on VisDrone (E2) | AP50 | 0.147 (0.062–0.313) | 0.068 (0.012–0.150) | 0.073 (0.049–0.253) | 0.249 (0.063–0.530) | 0.402 (0.225–0.681) | 0.228 (0.076–0.313) |
| | Recall | 0.283 (0.207–0.440) | 0.216 (0.043–0.667) | 0.229 (0.123–0.437) | 0.375 (0.209–0.625) | 0.338 (0.151–0.691) | |
| Main model (E2c) | AP50 | 0.148 (0.070–0.334) | 0.083 (0.043–0.319) | 0.082 (0.061–0.202) | 0.233 (0.060–0.532) | 0.434 (0.282–0.687) | 0.308 (0.131–0.468) |
| | Recall | 0.244 (0.186–0.364) | 0.182 (0.054–0.591) | 0.205 (0.117–0.356) | 0.316 (0.194–0.625) | 0.287 (0.128–0.571) | |
| P2 head (E3) | AP50 | 0.162 (0.079–0.332) | 0.097 (0.024–0.181) | 0.094 (0.071–0.251) | 0.227 (0.042–0.482) | 0.468 (0.324–0.735) | 0.279 (0.093–0.383) |
| | Recall | 0.240 (0.173–0.345) | 0.171 (0.014–0.429) | 0.220 (0.133–0.374) | 0.287 (0.163–0.472) | 0.287 (0.096–0.611) | |
| Main model + tiling (E4tiled) | AP50 | 0.161 (0.058–0.315) | 0.048 (0.015–0.302) | 0.098 (0.066–0.239) | 0.251 (0.049–0.449) | 0.376 (0.218–0.620) | 0.237 (0.080–0.521) |
| | Recall | 0.295 (0.227–0.445) | 0.171 (0.056–0.706) | 0.263 (0.145–0.491) | 0.404 (0.200–0.583) | 0.325 (0.175–0.611) | |
| | People | 509 | 88 | 205 | 136 | 80 | 88 |

![**Figure 7.2.** Operating recall by person size on the locked flood test set. Confidence 0.25, IoU 0.5; bars are 95% confidence intervals from the bootstrap by source (`flood.md`). The numbers are those of Table 7.4.](figures/fig7_2_flood_recall.png){width=90%}

The result **contradicts the prediction recorded before evaluation** (Section 7.1.6): on the locked set the base model has the highest AP50, 0.120 above the main model (interval −0.191 to −0.020 for the difference E2c − E1, significant). Following the procedure set in advance, configurations and labels were checked first. The configurations were correct (the same 1280 input, threshold 0.001 and conventions as on the other sets). The labels contained one error: frame `thainguyen_003120` shows a crowd on a flooded street with many clearly visible people, but has no labels at all. The fine-tuned models report 135–167 boxes with confidence ≥ 0.25 on this frame alone (the base model 14), all counted as false alarms; for the main model this is 152 of the 432 boxes on the whole set. Under the locking rule the labels are not changed; the main numbers remain those of Table 7.4, and a sensitivity analysis repeats the same evaluation without this one frame (the reason for excluding it can be checked from the image and labels alone and does not depend on which model does better).

**Table 7.5.** Overall AP50 without the unlabelled frame. 187 frames; recall is unchanged because the frame has no labels.

| Model | AP50, locked set | AP50, without unlabelled frame | Precision, locked set | Precision, without frame |
|---|---|---|---|---|
| Base (E1) | 0.269 | 0.286 (0.224–0.411) | 0.615 | 0.667 |
| Fine-tuned on VisDrone (E2) | 0.147 | 0.220 (0.141–0.340) | 0.262 | 0.377 |
| Main model (E2c) | 0.148 | 0.233 (0.165–0.349) | 0.287 | 0.443 |
| P2 head (E3) | 0.162 | 0.248 (0.175–0.341) | 0.305 | 0.460 |
| Tiling (E4tiled) | 0.161 | 0.219 (0.128–0.332) | 0.209 | 0.265 |

Without that frame the gap between the main model and the base model narrows to −0.053 (−0.166 to −0.001, p 0.050), still in favour of the base model. Three findings follow; those on recall are identical under both computations, because the excluded frame has no labels:

- **Fine-tuning trades precision for recall on small people.** The main model's operating recall is significantly higher than the base model's for people below 8 px (+0.125; at IoU 0.3 +0.307) and for 8–16 px (+0.107, p 0.050). The base model is more conservative (precision 0.615 versus 0.287) and significantly stronger for people above 32 px (AP50 difference −0.226, recall −0.300): the same weakness with large people already seen on SeaDronesSee (Table 7.3). At IoU 0.3 and without the unlabelled frame, the main model's AP50 for people below 8 px is significantly higher than the base model's (+0.047).
- **Below 8 px remains the limit:** the highest operating recall in this group is 0.216, with a very wide interval.
- **The P2 head does not differ from the main model** in any group; **tiling** raises operating recall (+0.051, significant) but not AP50, and has the lowest precision (0.209).

Section 7.5 breaks these results down by video, by the pixels the network actually sees, by frame resolution and by the attributes of missed people, and derives a flight rule from them.

### 7.1.2 Which Training Data Help (RQ1b)

The three fine-tuning runs use the same YOLO26s architecture and the same 1280 input, and differ only in data:

- **urban UAV images only** (E2): VisDrone;
- **adding people in water** (E2c): VisDrone plus AFO [@gasienica2021afo];
- **adding disaster images with large people** (E2e): VisDrone, AFO plus C2A.

**Urban UAV images help small people strongly** (Table 7.6). On VisDrone val, AP50 for people below 8 px rises from 0.167 to 0.554, and the gain holds on test-dev, which was not used to select weights. The gain shrinks with person size: the base model was already good with large people.

**Table 7.6.** Base model (E1) and fine-tuned on VisDrone (E2). IoU 0.5, paired bootstrap (`visdrone_E2.md`).

| Set | Size group | Base model | Fine-tuned on VisDrone | Difference (95% CI) |
|---|---|---|---|---|
| VisDrone val | all | 0.497 | 0.758 | +0.261 (0.248 to 0.275) |
| | < 8 px | 0.167 | 0.554 | +0.388 (0.361 to 0.411) |
| | 8–16 px | 0.507 | 0.791 | +0.284 (0.266 to 0.303) |
| | > 32 px | 0.836 | 0.884 | +0.048 (0.024 to 0.077) |
| VisDrone test-dev | all | 0.269 | 0.513 | +0.244 (0.231 to 0.262) |
| | < 8 px | 0.086 | 0.247 | +0.161 (0.145 to 0.181) |

The gain in operating recall is larger than the gain in AP: on val, people below 8 px rise from 0.053 to 0.480. The gap between operating and maximum recall narrows (all sizes: from 0.322 versus 0.720 for the base model to 0.687 versus 0.916), so fine-tuning makes the model **more confident** about small people it already saw, and it also finds more of them (maximum recall rises as well). The price is lower operating precision (test-dev, below 8 px: 0.762 down to 0.573): the model emits more boxes on very small objects. False alarms of this kind are the job of multi-frame confirmation (Section 7.3.2), not of the detector.

**But urban images alone lose people in water** (Table 7.7). On AFO test and SeaDronesSee, the model fine-tuned on VisDrone is **worse than even the base model**, significantly so on AFO. Most people in these two sets are larger than 32 px, so small size cannot explain it. Appearance is a plausible cause: VisDrone only has pedestrians on streets seen obliquely; swimmers lie horizontally, partly submerged, against water. The weakness of fine-tuned models with large people (Table 7.3) may also contribute; the two were not separated.

**Table 7.7.** AP50 on data with water, IoU 0.5 (`afo_E1_E2.md`, `E2c.md`, `sds_det.md`).

| Set | Base model | Fine-tuned on VisDrone | Adding people in water |
|---|---|---|---|
| AFO test (514 images) | 0.147 | 0.103 | 0.568 |
| AFO test without images sharing a location with training (363 images) | 0.188 | 0.105 | 0.734 |
| SeaDronesSee (317 images, 11 videos) | 0.535 | 0.186 | 0.468 |

Adding AFO to the training data (E2c) recovers people in water: on AFO test the difference from the base model is +0.421 (+0.391 to +0.454), significant. On SeaDronesSee, a set of people in water **independent** of the training data, E2c is clearly better than the VisDrone-only model (+0.281, +0.053 to +0.506, significant) but **not yet better than the base model** (−0.067, −0.426 to +0.171, not significant). The gain on AFO test therefore cannot be read as a gain on water in general: AFO is also a training source. Removing the test images that share a location with training does not reduce the gain (Table 7.7). The cost on urban images is small: compared with E2, VisDrone val drops by 0.011 (−0.015 to −0.008) and test-dev by 0.006 (−0.010 to −0.002), significant but much smaller than what is recovered on water. **E2c is selected as the main model** for everything that follows.

**Adding disaster images with large people is a negative result** (Table 7.8). C2A was added to fix E2c's weakness with large people (Table 7.3). The prediction was that large people would improve while small people stayed the same. The opposite happened: small people became clearly worse on both VisDrone sets, while on SeaDronesSee, where most people are large, the gain is not significant.

**Table 7.8.** Main model (E2c) and adding C2A (E2e). AP50 at IoU 0.5, paired bootstrap (`E2e.md`).

| Set | Size group | Main model | Adding C2A | Difference (95% CI) | Significant |
|---|---|---|---|---|---|
| VisDrone val | all | 0.747 | 0.718 | −0.029 (−0.035 to −0.023) | yes |
| | < 8 px | 0.546 | 0.492 | −0.053 (−0.067 to −0.040) | yes |
| VisDrone test-dev | all | 0.507 | 0.466 | −0.041 (−0.047 to −0.035) | yes |
| | < 8 px | 0.241 | 0.202 | −0.040 (−0.048 to −0.030) | yes |
| AFO test | all | 0.568 | 0.624 | +0.057 (+0.037 to +0.078) | yes |
| SeaDronesSee | all | 0.468 | 0.509 | +0.041 (−0.167 to +0.167) | no |
| | > 32 px | 0.470 | 0.525 | +0.055 (−0.161 to +0.173) | no |

The conclusion is the same at IoU 0.3. A plausible explanation, not tested separately: C2A makes up 6,129 of 15,387 training images and contains only large people, so the share of small people in the training data falls and the model shifts its capacity to large people. This runs against what the thesis needs, because people in UAV flood images are mostly small. The negative result is kept because it directly answers "do disaster images help": with simple mixing, they do not. Other mixing strategies (sampling part of C2A, balancing by person size) are future work (Section 8.4).

**Answer to RQ1b.** Urban UAV images teach the model small people; images of people in water keep swimmers without losing much on small people; disaster images with pasted large people, mixed in directly, cost small people. On the flood test set this ordering is not repeated in AP50: both fine-tuned models have lower AP50 than the base model, but significantly higher recall for small people; the main model and the VisDrone-only model are almost equal in AP50 (difference +0.002), the main model is better in AP50 for people below 8 px matched at IoU 0.3 (+0.080, significant) and slightly worse in overall recall (−0.039, significant). On flood images, adding people in water therefore brings a mixed result; whether fine-tuning in general helps on flood images depends on the metric (Sections 7.1.1 and 7.1.6).

Common limitations: one seed per configuration (Chapter 6, Section 6.5); the number of epochs differs between fine-tuning runs because of Kaggle's 12-hour limit (60 epochs for E2, 55 for E2c and E2e).

### 7.1.3 Tiling and the P2 Detection Head (RQ1c)

**Tiling.** On VisDrone, 640 px tiling with a full-image pass (SAHI, E4) is **not better** than running the full image at 1280: AP50 0.460 versus 0.497, people below 8 px 0.149 versus 0.167 (`visdrone_baseline.md`), and much slower on the same machine (141.1 versus 19.3 ms per image, RTX 5060). The reason lies in the data: three quarters of the val images are only 1360 px wide, so running the full image at 1280 almost keeps the original resolution; tiling adds no detail but creates boxes cut at tile edges. This conclusion does **not** carry over to 4K video: for a 3840 px image, running the full image at 1280 means downscaling three times, while tiling keeps the original resolution.

The on-board pipeline uses its own tiler instead of SAHI because it runs all tiles of a frame in one batch and can be exported to TensorRT [Section 4.3.2; @nvidia2026tensorrt]. A paired bootstrap against SAHI (Table 7.9) shows small but significant differences, in a direction acceptable for this thesis: worse for large people, slightly better for people below 8 px.

**Table 7.9.** Own tiler versus SAHI, base model, VisDrone val, paired bootstrap (`visdrone_tiled_vs_sahi.md`).

| IoU | Size group | SAHI | Own tiler | Difference (95% CI) |
|---|---|---|---|---|
| 0.5 | all | 0.460 | 0.454 | −0.006 (−0.011 to −0.003) |
| 0.5 | < 8 px | 0.149 | 0.153 | +0.004 (+0.001 to +0.009) |
| 0.5 | > 32 px | 0.749 | 0.706 | −0.043 (−0.071 to −0.015) |
| 0.3 | all | 0.569 | 0.585 | +0.016 (+0.011 to +0.021) |
| 0.3 | < 8 px | 0.300 | 0.324 | +0.024 (+0.017 to +0.030) |

This table also shows why the paired bootstrap is needed: the two individual AP50 intervals (0.437–0.470 and 0.444–0.477) overlap, and read separately would wrongly suggest "equal". At IoU 0.3 the own tiler is **higher**: its boxes find the right place but fit less tightly, because boxes from overlapping tiles are merged by keeping the highest-scoring box rather than fusing coordinates. Coordinate fusion was tried and dropped, because a large low-score box covering a group of people turned each person's box into a box of the whole group.

**P2 head.** Adding a detection level at stride 4 (E3), with the same data and epochs as the main model, gives a significant but very small gain for people below 8 px, at the cost of worse results for large people (Table 7.10).

**Table 7.10.** P2 head (E3) versus the main model (E2c). AP50 at IoU 0.5, paired bootstrap (`E3.md`).

| Set | Size group | Main model | P2 head | Difference (95% CI) | Significant |
|---|---|---|---|---|---|
| VisDrone val | all | 0.747 | 0.747 | −0.000 (−0.005 to +0.005) | no |
| | < 8 px | 0.546 | 0.558 | +0.012 (+0.000 to +0.025) | yes |
| | > 32 px | 0.888 | 0.858 | −0.029 (−0.045 to −0.011) | yes |
| VisDrone test-dev | < 8 px | 0.241 | 0.254 | +0.013 (+0.004 to +0.021) | yes |
| | > 32 px | 0.887 | 0.873 | −0.014 (−0.026 to −0.003) | yes |
| SeaDronesSee | all | 0.468 | 0.408 | −0.060 (−0.104 to +0.013) | no |

At IoU 0.3 the gain for people below 8 px disappears (val −0.008, −0.018 to +0.003): P2 makes boxes of small people **tighter** rather than **finding more people**. Operating recall on VisDrone is even lower (val −0.027, test-dev −0.025). With a computational cost of 115.0 versus 93.9 GFLOPs, and the training batch halved because of out-of-memory errors, P2 is not worth it compared with the main model.

**Answer to RQ1c.** On medium-resolution images, neither tiling nor P2 improves small people meaningfully; the gain from P2 (+0.012 AP50 below 8 px over the main model) is very small compared with the gain from data (+0.388 when fine-tuning on VisDrone over the base model, Table 7.6). Tiling matters for 4K images, and then it must go together with altitude-based downscaling (Section 7.1.4).

### 7.1.4 Altitude-Based Frame Downscaling (RQ1d)

Table 7.3 shows that the main model is strongest for people of about 10–30 px and weak for people above 45 px. A plausible explanation: the training data are resized to 1280 input and further rescaled by augmentation, so most people reach the network small. Label statistics support this: at 1280 input without rescaling, people above 32 px are only 0.0477 of the people in VisDrone train and 0.1833 in AFO train (`e6_sds_pilot.md`). Consequently, tiling a 4K image taken at low altitude at original resolution feeds the model exactly the kind of person it is weak on.

The thesis proposes **altitude-based frame downscaling** (Section 4.4): from altitude and focal length, estimate how many pixels a 0.5 m person will cover, then downscale the frame before tiling so that people come close to a target size; never upscale. Table 7.11 tests this on 4K SeaDronesSee, the only set with both person labels and real flight altitude.

**Table 7.11.** Altitude-based downscaling on 4K SeaDronesSee. Main model and base model, IoU 0.5, bootstrap by video (`scale_by_altitude.md`, `scale_base_model.md`). **Preliminary.**

| Setting | AP50 | 95% CI | Operating recall | Operating precision |
|---|---|---|---|---|
| Base model, full image 1280 | 0.535 | 0.362–0.616 | 0.481 | 0.660 |
| Base model, tiling at original resolution | 0.341 | 0.140–0.424 | 0.450 | 0.469 |
| Base model, tiling, downscaled to an expected 20 px | 0.387 | 0.287–0.564 | 0.419 | 0.570 |
| Base model, tiling, downscaled to an expected 10 px | 0.382 | 0.292–0.533 | 0.285 | 0.681 |
| Main model, full image 1280 | 0.468 | 0.151–0.554 | 0.465 | 0.640 |
| Main model, tiling at original resolution | 0.235 | 0.083–0.551 | 0.374 | 0.065 |
| Main model, tiling, downscaled to an expected 20 px | 0.523 | 0.337–0.660 | 0.510 | 0.690 |
| Main model, tiling, downscaled to an expected 10 px | 0.531 | 0.451–0.684 | 0.579 | 0.656 |

Paired comparisons: downscaling to 10 px versus tiling at original resolution, +0.296 AP50 (+0.061 to +0.412) and +0.205 recall (+0.118 to +0.318), significant; versus the full image, recall is significantly higher (+0.114, +0.053 to +0.392) and AP50 higher but not significantly; versus the base model on the full image, the AP50 difference is −0.005 (−0.115 to +0.273). When the base model is given the same downscaling to 10 px, the main model has significantly higher recall (+0.294, +0.030 to +0.521), while its AP50 is higher but not significantly (+0.149, −0.076 to +0.329); at IoU 0.3 both differences are significant (AP +0.293, +0.046 to +0.483; recall +0.403, +0.206 to +0.656). At 20 px no difference between the two models is significant.

Three points follow. **Tiling at original resolution is the worst option** for a fine-tuned model on low-altitude images: precision 0.065, with very many false alarms on the background. **Altitude-based downscaling fixes most of this**: the main model can no longer be distinguished from the base model on sea water (the interval is wide), and its advantage on small people was measured on VisDrone. No such gain was found for the base model: compared with its own tiling at original resolution, downscaling changes its AP50 by +0.041 (10 px, −0.114 to +0.325) and +0.046 (20 px, −0.060 to +0.353), neither significant, and its best setting remains the full image. The difference between the two gains was not tested directly, and the target sizes were chosen for the main model on this same set, which favours it (`scale_base_model.md`). This is consistent with downscaling repairing a weakness of the fine-tuned model rather than improving detection in general; it does not show that the main model with downscaling is better than the base model on the full image. This gives a better answer to the concern in Section 7.1.2 ("the main model is not better than the base model for people in water"): part of the gap comes from feeding people of the wrong size to the model, not from the model itself. Finally, the method **uses data the UAV already has** (flight altitude) to choose the processing scale instead of fixing it; this is the first part of the cross-cutting argument (Section 7.4).

Two variants of the same idea were tried and not kept: adding a full-image pass after downscaling, to catch large people cut between tiles, does not raise AP50 (−0.013, −0.071 to +0.001) and costs one more inference per frame (`full_pass.md`); in the opposite direction, upscaling the frame when people are expected below 8 px brings no significant improvement at any downscaling level, while the number of tiles more than doubles at the 6× level (`upscale_small.md`). Separate confidence thresholds by box size (lower for small boxes) do not help either: selected on VisDrone val, overall recall on that same set only rises from 0.6655 to 0.6657, because the threshold for 8–16 px people must be raised to keep precision (`conf_by_size.md`). People below about 6–8 px therefore remain the lower limit of detection; in a single frame, the remedy is a larger image of the person, that is, flying lower. This is a statement about recall per frame. The miss rate after confirmation also depends on how many times a person is seen, and flying too low shortens that time (Table 7.22), so the altitude cannot simply be reduced without raising the processing rate (Section 7.3.1).

Limitations: one set, 11 videos, mostly large people; the target sizes 10 and 20 px were chosen after seeing results on this same set, so this is an exploration rather than an independent evaluation; the camera field of view is assumed to be 82°, and the pixel estimate is usually smaller than the labelled person size. The flood test set has no flight altitude (YouTube videos), so the method cannot be evaluated on flood images (Section 6.2.2); further evidence comes from simulation (Section 7.3.1).

### 7.1.5 Flood-Specific Nuisances (RQ1e)

**Table 7.12.** Operating recall and false alarms of the main model by image tag and person attribute. False alarms are per frame; locked flood test set, IoU 0.5 (`flood.md`).

| Subset | People | Recall | Frames | False alarms per frame |
|---|---|---|---|---|
| All | 509 | 0.244 (0.186–0.364) | 188 | 1.638 (0.309–3.624) |
| Glare | 184 | 0.321 (0.000–0.429) | 42 | 1.738 (0.222–4.408) |
| Rain, fog, darkness | 4 | 0.500 | 1 | 1.000 |
| Blur | 223 | 0.305 (0.146–0.469) | 54 | 1.407 (0.257–4.709) |
| Floating debris | 213 | 0.324 (0.164–0.447) | 117 | 0.863 (0.250–1.855) |
| Frames without tags | 262 | 0.191 (0.000–0.204) | 58 | 3.534 (0.100–6.392) |
| Partly submerged people | 70 | 0.243 (0.048–0.461) | | |
| Occluded people | 68 | 0.279 (0.136–0.535) | | |
| People without attributes | 373 | 0.236 (0.165–0.362) | | |

No tag clearly lowers recall compared with the whole set; the intervals are too wide to conclude anything (only one frame has bad weather). Frames with glare, blur or floating debris even have a higher point recall than untagged frames, probably because they tend to be close-up scenes with larger people, not because the nuisance helps the model. Untagged frames have the most false alarms per frame, partly because the unlabelled frame (which also has no tags) falls in this group. The tags themselves are not reliable: when 37 frames were labelled twice, the glare and floating-debris tags agreed only 0.649 and 0.595, and one pass marked glare on 13 frames while the other marked none (Section 6.2.2).

**On-screen text.** The 480p Thai Nguyen news video has the most false alarms per frame of the set (7.621 for the main model, Table 7.30) and carries burnt-in text: a logo and a source line on every frame, and two-line subtitles on 8 of its 29 frames. The text regions were marked on the frames before any prediction was opened. A false alarm (a box with confidence ≥ 0.25 matching no person at IoU 0.5) counts as lying on text when at least half of its area falls inside a text region. **None** of the false alarms of the base model (22), the main model (221) or the main model with tiling (234) on this video lies on text, and no labelled person lies inside a text region. Treating the text as ignore regions changes AP50 by at most 0.0001 (main model 0.1482 to 0.1483) and leaves precision unchanged. The false alarms are instead concentrated in three frames, which hold about 95% of the main model's false alarms on the video: the unlabelled crowd of Section 7.1.1 (152 boxes, 0.688 of the video's false alarms), a frame with 69 labelled people (42 boxes), and `thainguyen_000144` (17 boxes), a dry crossroads with clearly visible people on motorbikes and on foot but no labels, although the labelling guide asks for people on vehicles to be labelled (Appendix A). Under the locking rule the labels are not changed. On-screen text therefore causes no false alarms; most false alarms of this video come from missing labels, so its per-frame rate overstates the model's.

**Answer to RQ1e.** On these 188 frames no separate effect of glare, blur or floating debris on recall could be measured, and on-screen text causes no false alarms.

### 7.1.6 From Urban and Maritime Images to Flood Scenes (RQ1f)

**Table 7.13.** Overall AP50 (IoU 0.5) of the same models on three sets (`E2c.md`, `E3.md`, `sds_det.md`, `flood.md`). The model with C2A was not run on the flood set, because the five models evaluated on it were fixed before the lock (Section 7.1.1).

| Model | VisDrone test-dev | SeaDronesSee | Flood set, locked | Flood set, without unlabelled frame |
|---|---|---|---|---|
| Base (E1) | 0.269 | 0.535 | 0.269 | 0.286 |
| Fine-tuned on VisDrone (E2) | 0.513 | 0.186 | 0.147 | 0.220 |
| Main model (E2c) | 0.507 | 0.468 | 0.148 | 0.233 |
| P2 head (E3) | 0.510 | 0.408 | 0.162 | 0.248 |

The flood set **agrees with SeaDronesSee, not with VisDrone, on which model is first**: the base model leads on both, while on VisDrone it is far behind. The order of the fine-tuned models does not match between the two sets. Nor does water alone decide: on AFO test the main model is far ahead of the base model (Table 7.7), though AFO is also a training source. An urban set, even one with many small people, therefore does not predict which model is best for flood scenes; AP50 on urban images measures the difficulty of "small people on a street background", not false alarms on water, roofs and crowds. Unlike SeaDronesSee, on the flood set the gap between the main model and the VisDrone-only model almost disappears, probably because people in flood images mostly stand or wade rather than swim as in AFO and SeaDronesSee.

The prediction recorded before evaluation, kept here for comparison: the 188 flood frames contain both small people on roofs and medium-sized people in water, so the main model was expected to beat the base model on small people and not to be worse on people in water. If the result contradicted the prediction, the first step would be to check configurations and labels before drawing conclusions (done in Section 7.1.1).

### 7.1.7 Size Ranges and Combining Two Models by Person Size (RQ1g, RQ1h)

Sections 7.1.1 and 7.5.2 locate the lower size limit. This subsection asks the full question: between which sizes does each model detect people well, poorly or not at all, what share of the frame this corresponds to, and whether very large people are missed as well (RQ1g). It then uses the answer to combine the two models (RQ1h). Everything is computed on SeaDronesSee [@varga2022seadronessee] from stored predictions; the flood test set is used only once, for the final check of the combination.

**Method.** The tiled predictions are those of Table 7.3: 4K SeaDronesSee val downscaled by factors 1, 2, 3, 4 and 6 and tiled at 640 px with 20% overlap, so that one image pixel is one network pixel. The full-image predictions are those at 1280 px input, where the network sees a person at short side × 1280 / 3840 px. Each labelled person is matched over the whole image: the person is **found** when a box with confidence ≥ 0.25 matches at IoU ≥ 0.5. A person who is not found is a **near miss** when a box overlaps at IoU 0.3 to below 0.5, **partly detected** when a box lies almost entirely inside the person (at least 0.7 of its area: the model sees only a head, an arm or a life jacket), and **missed** otherwise. Boxes that match no one but lie inside a person are counted as **extra boxes**, and a person with two or more such boxes as **split**. Three levels were fixed before any number was computed, following the stability rule of Section 7.5.2: **good** at recall ≥ 0.5, **poor** from 0.1 to below 0.5, **not detected** below 0.1; groups with fewer than 20 people are not classified. Matching per person over the whole image differs slightly from the per-group matching of Table 7.3, so counts and recalls differ slightly; the conclusions are the same. Intervals resample the 11 videos and are wide; levels follow the point estimate. **Preliminary.**

**Table 7.14.** Operating recall and detection level by person size at the network input, tiling (one image pixel = one network pixel), downscaled SeaDronesSee val (`size_threshold.md`). The share is the person's short side over the side of a 4K frame (3840 px). In brackets: 95% CI by video. **Preliminary.**

| Short side (px) | Share of 4K frame side (%) | People | Base model (E1) | Level | Main model (E2c) | Level |
|---|---|---|---|---|---|---|
| 0–4 | 0.000–0.104 | 28 | 0.000 (0.000–0.000) | not detected | 0.000 (0.000–0.000) | not detected |
| 4–6 | 0.104–0.156 | 159 | 0.006 (0.000–0.010) | not detected | 0.258 (0.000–0.307) | poor |
| 6–8 | 0.156–0.208 | 272 | 0.048 (0.000–0.063) | not detected | 0.511 (0.236–0.631) | good |
| 8–11 | 0.208–0.286 | 502 | 0.127 (0.011–0.202) | poor | 0.528 (0.246–0.798) | good |
| 11–16 | 0.286–0.417 | 760 | 0.211 (0.042–0.382) | poor | 0.593 (0.464–0.809) | good |
| 16–23 | 0.417–0.599 | 872 | 0.200 (0.099–0.379) | poor | 0.617 (0.464–0.734) | good |
| 23–32 | 0.599–0.833 | 644 | 0.259 (0.185–0.624) | poor | 0.543 (0.304–0.696) | good |
| 32–45 | 0.833–1.172 | 703 | 0.361 (0.291–0.557) | poor | 0.516 (0.198–0.608) | good |
| 45–64 | 1.172–1.667 | 484 | 0.519 (0.379–0.635) | good | 0.386 (0.061–0.510) | poor |
| 64–91 | 1.667–2.370 | 354 | 0.528 (0.300–0.621) | good | 0.251 (0.018–0.356) | poor |
| 91–128 | 2.370–3.333 | 261 | 0.716 (0.561–0.811) | good | 0.207 (0.000–0.327) | poor |
| 128–181 | 3.333–4.714 | 95 | 0.663 (0.571–0.700) | good | 0.126 (0.000–0.367) | poor |
| 181–256 | 4.714–6.667 | 79 | 0.506 (0.492–0.562) | good | 0.000 (0.000–0.000) | not detected |
| 256–362 | 6.667–9.427 | 28 | 0.464 (0.464–0.464) | poor | 0.000 (0.000–0.000) | not detected |
| ≥ 362 | ≥ 9.427 | 34 | 0.382 (0.382–0.382) | poor | 0.000 (0.000–0.000) | not detected |

With tiling, **the main model detects well at 6–45 px**, that is, when the person's short side covers about 0.156–1.172% of the side of a 4K frame; it detects poorly at 4–6 px and at 45–181 px, and not at all below 4 px or from 181 px. **The base model is the opposite**: not detected below 8 px, poor at 8–45 px, good at 45–256 px. The two models cross at about 45 px.

**Share of the frame.** A share of the frame determines the network input size only when the whole frame is resized to the network, because every camera then reaches the network with a long side of 1280 px. Table 7.15 therefore gives the share for the full-image pass.

**Table 7.15.** Operating recall by share of the frame, full image at 1280 px, original SeaDronesSee val (`size_threshold.md`). **Preliminary.** Area is the median of box area over frame area. In brackets: 95% CI by video. Groups below 8 px have too few people to classify.

| Network input (px) | Share of frame long side (%) | Area (% of frame, median) | People | Base model | Level | Main model | Level |
|---|---|---|---|---|---|---|---|
| 8–11 | 0.625–0.859 | 0.0196 | 77 | 0.208 (0.000–0.314) | poor | 0.623 (0.000–0.792) | good |
| 11–16 | 0.859–1.250 | 0.0303 | 251 | 0.323 (0.136–0.535) | poor | 0.721 (0.435–0.908) | good |
| 16–23 | 1.250–1.797 | 0.0548 | 224 | 0.393 (0.250–0.494) | poor | 0.339 (0.194–0.747) | poor |
| 23–32 | 1.797–2.500 | 0.1167 | 192 | 0.536 (0.158–0.559) | good | 0.479 (0.182–0.562) | poor |
| 32–45 | 2.500–3.516 | 0.187 | 155 | 0.761 (0.758–1.000) | good | 0.523 (0.000–0.544) | good |
| 45–64 | 3.516–5.000 | 0.3988 | 43 | 0.814 (0.792–1.000) | good | 0.279 (0.000–0.800) | poor |
| 64–91 | 5.000–7.109 | 0.7302 | 45 | 0.667 (0.606–0.833) | good | 0.000 (0.000–0.000) | not detected |
| 91–128 | 7.109–10.000 | 2.1708 | 22 | 0.591 (0.591–0.591) | good | 0.000 (0.000–0.000) | not detected |

In the full-image pass, the main model detects well from a person's short side of about 0.625% of the frame's long side (8 px at the input) and detects no one from 5% (64 px); the base model detects well from 1.797% (23 px). The dip of the main model at 16–32 px is noise between videos rather than a threshold: in this mode each group comes from a few videos, and the interval at 16–23 px spans 0.194–0.747. With tiling, the share of the frame does not decide detection: at the same share, a camera with more pixels gives the person more network pixels.

**Very large people.** Table 7.16 breaks down what happens to people above 91 px in the tiled mode.

**Table 7.16.** Outcome for very large people, tiling, downscaled SeaDronesSee val (`size_threshold.md`). **Preliminary.** Recall, near miss, partly detected and missed sum to 1 for each row; extra boxes are per person; split is the share of people with two or more boxes inside them.

| Short side (px) | Model | Recall | Near miss | Partly detected | Missed | Extra boxes per person | Split |
|---|---|---|---|---|---|---|---|
| 91–128 | Base | 0.716 | 0.161 | 0.054 | 0.069 | 0.226 | 0.023 |
| | Main | 0.207 | 0.023 | 0.080 | 0.690 | 0.107 | 0.004 |
| 181–256 | Base | 0.506 | 0.228 | 0.215 | 0.051 | 0.506 | 0.076 |
| | Main | 0.000 | 0.013 | 0.076 | 0.911 | 0.101 | 0.013 |
| 256–362 | Base | 0.464 | 0.179 | 0.250 | 0.107 | 0.500 | 0.071 |
| | Main | 0.000 | 0.000 | 0.071 | 0.929 | 1.464 | 0.071 |
| ≥ 362 | Base | 0.382 | 0.176 | 0.382 | 0.059 | 0.853 | 0.206 |
| | Main | 0.000 | 0.000 | 0.529 | 0.471 | 10.706 | 0.412 |

**Very large people are missed, and badly so by the main model.** From 181 px the main model finds no one, and most of these people are missed entirely (0.911 at 181–256 px) rather than boxed slightly off. From 362 px it breaks people into pieces: 10.706 extra boxes per person on average, with 0.412 of the people split into two or more boxes, each piece a false alarm lying on a real person. The base model also declines from 256 px in the tiled mode, mostly through partial detections (0.382 at ≥ 362 px), because a 640 px tile cannot hold the whole person. Over the five downscaling levels, the main model also makes 6,435 confident boxes on no person at all, against 812 for the base model.

At the other end, most of the main model's misses on small people are near misses: at 4–6 px, 0.377 of the people have a box at IoU 0.3–0.5, and about 0.29 at 6–11 px. The box is in the right place but of the wrong size, which agrees with the large gain at IoU 0.3 on the flood test set (Section 7.1.1).

**Answer to RQ1g.** With tiling, the main model detects people well between 6 and 45 px at the network input, poorly at 4–6 px and 45–181 px, and not at all below 4 px or from 181 px; the base model is good only from 45 px. A share of the frame is a usable threshold only for the full-image pass, where the main model is good from about 0.625% of the long side and fails from 5%. Very large people are missed, and the main model splits them into many boxes. The practical rule is to bring people into 6–45 px at the network input before running the main model, which altitude-based downscaling to 10 px does (Section 7.1.4); where altitude is unknown, as in the flood videos, large people remain a blind spot of the main model.

**Combining two models by person size.** The two models complement each other at about 45 px, so their boxes can be combined without retraining (Section 4.4.5). Both run on the full image at 1280 px. A threshold T is expressed in network pixels of the predicted box (short side × 1280 / long side of the frame): boxes of the main model below T and of the base model from T are kept, and duplicates **between** the two models (IoU > 0.5) are removed, keeping the more confident box. With T = 0 the result is exactly the base model and with a very large T exactly the main model (AP50 0.5353 and 0.4678 on SeaDronesSee, as in Table 7.13 to three decimals). T was chosen on SeaDronesSee val by a fixed procedure: from the group bounds 0, 8, 11, 16, 23, 32, 45, 64, 91 and 128 px and infinity, take the T with the highest overall AP50. The choice was **T = 45 px**, the crossing point of Table 7.14. The curve is not monotonic, and at T = 45 the combination (AP50 0.5551) is better than neither model significantly on that same set: +0.0198 (−0.0481 to +0.205) over the base model and +0.0873 (−0.0082 to +0.4772) over the main model. T = 45 was then applied, once, to two sets not used for the choice: VisDrone test-dev and the locked flood test set.

**Table 7.17.** Combination at T = 45 px versus each model on the locked flood test set, paired bootstrap by source (`size_ensemble.md`). Difference = combination − model.

| Compared with | IoU | Size group | Metric | Model | Combination | Difference (95% CI) | Significant |
|---|---|---|---|---|---|---|---|
| Main model | 0.5 | all | AP50 | 0.1482 | 0.1681 | +0.0199 (0.0038 to 0.0756) | yes |
| Main model | 0.5 | > 32 px | AP50 | 0.4343 | 0.5391 | +0.1048 (0.0108 to 0.281) | yes |
| Main model | 0.5 | > 32 px | recall | 0.2875 | 0.3875 | +0.1 (0.0098 to 0.2237) | yes |
| Main model | 0.3 | all | AP | 0.2462 | 0.2699 | +0.0237 (0.0041 to 0.0898) | yes |
| Base model | 0.5 | all | AP50 | 0.2688 | 0.1681 | −0.1007 (−0.1437 to −0.0087) | yes |
| Base model | 0.5 | < 8 px | recall | 0.0568 | 0.1818 | +0.125 (0.0426 to 0.5909) | yes |
| Base model | 0.5 | 8–16 px | recall | 0.0976 | 0.2049 | +0.1073 (0.0139 to 0.2134) | yes |
| Base model | 0.5 | > 32 px | recall | 0.5875 | 0.3875 | −0.2 (−0.2991 to −0.0217) | yes |

On the flood test set the combination is **significantly better than the main model** (AP50 0.1482 to 0.1681), mainly through people above 32 px (AP50 +0.1048), while the groups below 32 px are identical to the main model's. It is the first change in this thesis that raises the main model's AP50 on flood images significantly. It **remains below the base model** (−0.1007). Two reasons can be read from the tables: most flood people above 32 px in the frame are still below 45 px at the network input, because 1080p frames are shrunk by 0.667 (Section 7.5.2), so they still come from the main model (recall above 32 px 0.3875 against 0.5875); and the main model's false alarms on small people are unchanged (overall precision 0.2986 against 0.6145), part of them on real but unlabelled people (Section 7.1.5).

On VisDrone test-dev the combination is slightly but significantly worse than the main model: −0.0013 (−0.0031 to −0.0005) overall and −0.0218 (−0.0402 to −0.0127) above 32 px, with no change below 16 px. There the main model has learned the large people of the same dataset, so replacing them with base-model boxes costs a little. The combination helps when large people lie **outside** the main model's training domain, as on sea and flood images.

**Answer to RQ1h.** Combining the two models at 45 px repairs part of the main model's weakness with large people on flood images, with a significant AP50 gain and no loss on small people, but does not reach the base model's AP50. It needs no retraining; its cost is running two models on every frame, not measured here. A cheaper variant, choosing one model per frame from the expected person size given by altitude, was not tested and could not be on the flood videos, which have no altitude.

Limitations: the size levels and T come from one maritime set with 11 videos, and people of different sizes are obtained by downscaling, not by flying higher; the two models have different confidence scales, which the combination does not calibrate, so AP (which ranks by confidence) may be underestimated; one seed per model; the flood test set had already been used for earlier analyses, and only T and the combination rule were fixed before it was run.

## 7.2 Research Question 2: Speed on the Edge Device

Research question 2 is measured on a Kaggle Tesla T4 GPU with TensorRT, because no Jetson was available (Section 6.4.2). T4 numbers are not Jetson numbers; what they show is the **relative ranking** of configurations on the same hardware and **which stage takes the most time**. Timings measured on the development machine in earlier sections (Mac, RTX 5060) are only for relative comparison and do not appear in this section.

### 7.2.1 Model Compression and the Best Configuration (RQ2a, RQ2b)

One option was tried before the T4 measurements: YOLO26 has a one-to-one, NMS-free output head, presented as simpler for edge devices. With the same main-model weights, this head lowers operating recall significantly on VisDrone, most for people below 8 px (val −0.056, test-dev −0.029), while AP50 is almost unchanged and PyTorch time is the same (`nms_free.md`). All configurations below use the default head with NMS. Another way to reduce computation was also tried and dropped: when the UAV hovers, reusing results for tiles that barely change reduces the tiles to run to 0.518–0.852 of the full count, but recall drops by up to 0.238, because swimmers still move and the downscaled tile comparison does not notice (`tile_skip.md`).

Nine configurations were measured on the T4: the main model in PyTorch, TensorRT FP16 and TensorRT INT8, each run on the full image at 1280, with 640 tiling at original resolution, and with tiling after downscaling to an expected 10 px by altitude. Speed is that of **the whole on-board pipeline** (frame reading, downscaling, tiling, inference, box merging, ground projection, confirmation) on 100 frames of a 4K SeaDronesSee video with real telemetry; accuracy is scored on SeaDronesSee val and VisDrone test-dev.

**Table 7.18.** Whole-pipeline speed on 4K frames, Tesla T4 (`rq2_t4.md`). Relative comparison only.

| Configuration | Tiles | Frame downscaling p50 (ms) | Inference p50 (ms) | Total p50 (ms) | Frames per second at p95 |
|---|---|---|---|---|---|
| PyTorch, full image | 1 | 0.00 | 54.37 | 54.71 | 18.01 |
| FP16, full image | 1 | 0.00 | 23.72 | 24.06 | 39.90 |
| INT8, full image | 1 | 0.00 | 20.11 | 20.37 | 44.58 |
| PyTorch, tiling at original resolution | 32 | 0.05 | 385.50 | 386.06 | 2.48 |
| FP16, tiling at original resolution | 32 | 0.05 | 120.10 | 120.57 | 7.50 |
| INT8, tiling at original resolution | 32 | 0.05 | 105.98 | 106.58 | 9.04 |
| PyTorch, downscaled to 10 px | 6 | 46.35 | 90.97 | 138.49 | 6.32 |
| FP16, downscaled to 10 px | 6 | 46.28 | 30.56 | 77.34 | 11.58 |
| INT8, downscaled to 10 px | 6 | 45.74 | 25.84 | 72.10 | 11.98 |

**FP16 loses almost nothing.** Compared with PyTorch in the same setting, FP16 is 1.833–3.028 times faster (at p95). On SeaDronesSee the differences in AP50 and operating recall are not significant; on VisDrone AP50 drops by 0.005 and operating recall for people below 8 px does not differ significantly (`rq2_t4.md`).

**INT8 loses much operating recall and a little AP.** Table 7.19 answers "what does INT8 lose on small people" on VisDrone test-dev (SeaDronesSee val has almost no people below 16 px).

**Table 7.19.** INT8 versus PyTorch, full image at 1280, VisDrone test-dev, IoU 0.5 (`rq2_t4.md`).

| Size group | AP50 PyTorch → INT8 | Operating recall (confidence 0.25) | Maximum recall (any threshold) |
|---|---|---|---|
| < 8 px | 0.241 → 0.223 | 0.217 → 0.108 | 0.477 → 0.461 |
| 8–16 px | 0.623 → 0.592 | 0.572 → 0.407 | 0.853 → 0.834 |
| 16–32 px | 0.823 → 0.808 | 0.783 → 0.664 | 0.951 → 0.945 |
| > 32 px | 0.888 → 0.879 | 0.853 → 0.768 | 0.969 → 0.970 |

The AP50 difference below 8 px is −0.018 (95% CI −0.041 to −0.015), while the operating-recall difference below 8 px is −0.109 (−0.176 to −0.096); at IoU 0.3 these are −0.035 and −0.172. Maximum recall is almost unchanged, while the number of boxes with confidence 0.25 or above falls from 19,423 (FP16) to 10,940 and the 99th percentile of confidence from 0.639 to 0.492. In other words, **INT8 compresses confidence downwards**: the ordering of boxes is nearly preserved so AP falls little (but significantly), while the 0.25 threshold chosen for the uncompressed model cuts away half of the people below 8 px. In exchange, INT8 is only slightly faster than FP16 (Table 7.18). On SeaDronesSee with altitude-based downscaling, INT8 does not differ significantly from PyTorch, but the interval is wide (operating recall −0.025, from −0.100 to +0.010).

**Compared with tiling at original resolution, altitude-based downscaling is both more accurate and faster, and moves the bottleneck to frame resizing.** Compared with the full image it is more accurate but slower (Table 7.20). On these 4K frames, taken at about 40 m, tiling at original resolution runs 32 tiles and gives the lowest AP50 (0.234; INT8 0.164); downscaling to 10 px leaves 6 tiles, with AP50 0.534 in FP16 (difference +0.301, 95% CI +0.060 to +0.414). But resizing one 4K frame on the CPU takes 46.28 ms (median, FP16), more than the inference of 6 tiles (30.56 ms in FP16). From here, further speed-up must come from frame resizing (on the GPU, or by decoding video at a lower resolution), not from further model compression.

**Frame resizing on the GPU (preliminary, measured on the development machine, relative only).** The resizing stage is slow because the Ultralytics library forces OpenCV to run single-threaded when it is loaded. Resizing with torch on the GPU reduces the frame preparation stage on SeaDronesSee val from 21.34 ms to 5.39 ms (median) and the total per image from 50.60 ms to 43.55 ms, with no significant difference in AP50 or recall (AP50 −0.021, 95% CI −0.038 to +0.017; `gpu_resize.md`). It has not been measured on the T4, so the tables above still use CPU resizing.

**Table 7.20.** Pareto front of operating recall versus speed. SeaDronesSee val (`rq2_t4.md`); plotted in Figure 7.3.

| Configuration | Frames per second at p95 | Operating recall | AP50 | On the front |
|---|---|---|---|---|
| INT8, full image | 44.58 | 0.443 | 0.470 | yes |
| FP16, full image | 39.90 | 0.468 | 0.457 | yes |
| PyTorch, full image | 18.01 | 0.466 | 0.468 | |
| INT8, downscaled to 10 px | 11.98 | 0.554 | 0.524 | yes |
| FP16, downscaled to 10 px | 11.58 | 0.580 | 0.534 | yes |
| INT8, tiling at original resolution | 9.04 | 0.290 | 0.164 | |
| FP16, tiling at original resolution | 7.50 | 0.372 | 0.234 | |
| PyTorch, downscaled to 10 px | 6.32 | 0.579 | 0.531 | |
| PyTorch, tiling at original resolution | 2.48 | 0.374 | 0.234 | |

![**Figure 7.3.** Operating recall versus whole-pipeline speed on the T4. Measured on SeaDronesSee val (`rq2_t4.md`). Shape: inference engine; colour: frame preparation; outlined points form the Pareto front. Speeds are for relative comparison only.](figures/fig7_3_pareto.png){width=90%}

**Answer to RQ2a and RQ2b.** On the T4, FP16 is the compression level to use: 1.833–3.028 times faster than PyTorch with accuracy almost unchanged. INT8 adds little speed and, with the current threshold, loses half of the operating recall for people below 8 px because confidence is compressed; using it would require a new threshold chosen on a validation set. The Pareto front has two groups: full image (39.90–44.58 frames per second at p95, operating recall 0.443–0.468) and altitude-based downscaling (11.58–11.98 frames per second, recall 0.554–0.580). Since the rate ceiling needed in Section 7.3.1 is 8 frames per second, the selected configuration is **FP16 with altitude-based downscaling**: the highest recall on the front, and still above the required rate on the T4. The 10 px target was chosen on this same set (Section 7.1.4), so the recall of the selected configuration is optimistic. Whether a weaker device keeps up is the question of Section 7.2.2.

### 7.2.2 Weak Devices (RQ2c)

Without a Jetson, this question is answered with the **device timing simulation** (Section 4.8.3): the pipeline runs on the development machine but is "busy" according to another device's profile, and frames arriving while it is busy are dropped. The profiles are calibrated from the T4 measurements in Section 7.2.1; for Jetson devices they also multiply by the published ratio of inference times (Jetson versus T4), so **every number in this section is an estimate** and is not placed next to measured numbers. When the T4 measurements showed that frame downscaling is costly, the profile was extended with a downscaling time per megapixel; otherwise the simulation would ignore exactly the heaviest part of the selected configuration.

**Table 7.21.** Weak devices on the same flight as Table 7.23. Downscaling to 10 px, the pipeline requesting 8 frames per second (`rq2_t4.md`). **Simulation; Jetson profiles are estimates.**

| Altitude | Device | Latency per frame, median (ms) | Frames processed in 60 s | Miss rate |
|---|---|---|---|---|
| 30 m | T4 (measured profile) | 54.283 | 480 | 0.000 |
| 30 m | AGX Orin | 83.659 | 480 | 0.000 |
| 30 m | Orin NX | 131.878 | 240 | 0.067 |
| 30 m | Orin Nano Super | 145.935 | 240 | 0.067 |
| 50 m | T4 (measured profile) | 69.283 | 480 | 0.000 |
| 50 m | Orin Nano Super | 186.295 | 240 | 0.033 |
| 100 m | T4 (measured profile) | 136.783 | 240 | 0.000 |
| 100 m | Orin Nano Super | 367.915 | 160 | 0.000 |

**Answer to RQ2c.** By estimate, the Orin NX and Orin Nano Super process only 4 of 8 frames per second at 30–50 m, so they miss 0.067 at 30 m, exactly the level of requesting only 4 frames per second; at 100 m no device misses anyone because 2 frames per second are enough (Table 7.23). Weak devices fall short exactly when flying low, when the required rate is highest. At that point each frame has only 2 tiles, so latency is dominated by downscaling the 4K frame, not by inference: further model compression (INT8) helps little, while resizing on the GPU or taking lower-resolution video when flying low is the right direction. GPU resizing is implemented (Section 7.2.1) but measured only on the development machine; the device profiles still assume CPU resizing, so this table does not include its benefit (Section 8.4). These numbers depend on an untested assumption: that the CPU part of a Jetson is slower than the T4 machine by the same ratio as inference.

## 7.3 Research Question 3: Reporting Correctly to the Ground Station

Most results for research question 3 come from **simulation**: a simulated flight with telemetry, people standing at known positions, and a simulated detector whose recall follows the curve measured in Table 7.3. Simulation makes it possible to vary one factor (altitude, GPS, network) while keeping the others fixed, which a few real videos cannot do. The real data are three SeaDronesSee sequences with telemetry (Section 7.3.2). Simulation numbers are means of 3 seeds unless a table states otherwise (Chapter 6, Table 6.7).

One shared assumption must be kept in mind when reading this section: in the simulation, frames are **independent**, so a person hard to see in one frame is not harder to see in the next. In reality errors are correlated over time (waves, glare lasting several seconds), so the simulation is **optimistic** for configurations that rely on many views.

### 7.3.1 How Many Frames per Second Are Enough (RQ3a)

**Altitude and person size.** Flying higher makes people smaller and harder to see in each frame, but keeps them in view longer, so they are seen more often. Table 7.22 and Figure 7.4 show that with the main model the second effect wins.

**Table 7.22.** Miss rate by altitude, 2 frames per second, recall by person size (`rq3_altitude.md`). **Simulation.**

| Altitude | Base model | Main model |
|---|---|---|
| 30 m | 0.767 | 0.567 |
| 50 m | 0.567 | 0.033 |
| 80 m | 0.533 | 0.000 |
| 120 m | 0.600 | 0.000 |
| 160 m | 0.967 | 0.000 |
| 200 m | 0.900 | 0.000 |

This does not contradict the per-frame limit of Section 7.1.4: a person missed in most frames can still be confirmed when seen in many. The zeros at 160–200 m rest on frames being independent and on a recall curve measured on SeaDronesSee, so they are not evidence that such altitudes are safe. The base model is unusable at high altitude (miss rate 0.900 or more from 160 m). The main model misses no one from 80 m to 200 m, but **does badly when flying low**: at 30 m a person stays in only a few frames yet must still be seen 3 times.

![**Figure 7.4.** Miss rate by altitude in simulation. Share of people who never receive an alert, at 2 processed frames per second with the detector's recall taken from the person-size curves of the base and main models (Table 7.22); points are means over 3 seeds and bars ±1 standard deviation, cut at 0 and 1. The main model misses no one from 80 m upwards; flying low is its weak point.](figures/fig7_4_altitude.png){width=100%}

**Altitude-dependent rate.** Instead of a fixed 2 frames per second, the rate is computed so that each person is seen a set number of times (`min_views`): the rate equals the number of views times the speed divided by the footprint length, clamped to a ceiling. Table 7.23 compares this with fixed rates. Its flights are generated at 8 frames per second instead of 2, so the random draws differ from those of Table 7.22 and the fixed-rate values are not identical (50 m: 0.067 versus 0.033).

**Table 7.23.** Miss rate / frames run through the detector in 60 s (`rq3_adaptive.md`). **Simulation.**

| Altitude | Fixed 2 frames/s | Fixed 8 frames/s | 12 views, ceiling 8 |
|---|---|---|---|
| 30 m | 0.567 / 120 | 0.000 / 480 | 0.033 / 279.7 |
| 50 m | 0.067 / 120 | 0.000 / 480 | 0.000 / 169.3 |
| 80 m | 0.000 / 120 | 0.000 / 480 | 0.000 / 106.7 |
| 120 m | 0.000 / 120 | 0.000 / 480 | 0.000 / 71.7 |

The altitude-dependent rate **moves frames from where they are wasted to where they are needed**: flying low, it runs more frames and almost removes misses (30 m: 0.033 versus 0.567); flying high, it runs fewer frames without misses (120 m: 71.7 frames versus 120). The number of views must match the recall: 6 views are too few for the main model's per-frame recall of about 0.5 (miss rate 0.100–0.333 at every altitude, `rq3_adaptive.md`). The rate ceiling is where research question 2 connects: if the device can run only 2 frames per second, every number of views at 30 m is cut back to 2 and the benefit disappears.

When altitude **changes mid-flight** (searching at 120 m, then descending to 40 m), 12 views with ceiling 8 misses 0.033 with 137 frames, close to a fixed 8 frames per second (0.000 with 480 frames); adding downscaling to 10 px misses no one (`rq3_altprofile.md`). In the simulation, altitude-based downscaling gives only a small improvement, because people at 30–120 m fall in the 8–45 px range, where the main model's recall curve is almost flat (Table 7.3); the benefit measured on SeaDronesSee (Table 7.11) comes from people above 45 px and from false alarms when tiling large people, neither of which the simulation contains. Another reason: the simulation assumes a 0.5 m wide person, while labelled person boxes in SeaDronesSee, the source of the recall curve, are about 1.8–2.6 times larger in nadir view. Repeating the simulation with a 1.0 m person, flying at 30 m misses 0.867 and downscaling to an expected 10 px reduces this to 0.400; at 50 m from 0.133 to 0.033 (`person_px_check.md`, **simulation**). The miss rate at low altitude therefore depends strongly on the assumed person size.

**Answer to RQ3a.** No single rate is enough for every altitude. The rate of about 2 frames per second named in research question 2 is enough from 80 m upwards in this simulation, but not at 30 m. The required rate depends on altitude, speed and the detector's recall; computing it from telemetry reduces misses when flying low and computation when flying high. Linking to research question 2: the selected configuration runs at 11.58 frames per second (p95) on the T4 with 4K frames, above the ceiling of 8; weaker devices reach only 4 frames per second at 30–50 m by estimate (Table 7.21).

### 7.3.2 Grouping on Ground Coordinates or Tracking in the Image (RQ3b)

Confirmation sends an alert only after a person has been seen N = 3 times. Two ways of linking sightings are compared: **grouping on ground coordinates** (geo: projecting boxes onto the ground with telemetry and grouping points within a 3 m radius and a 5 s window), and **tracking in the image** (ByteTrack [@zhang2022bytetrack], linking boxes between frames by overlap; with or without camera motion compensation from telemetry). **Preliminary** results on three real SeaDronesSee-MOT sequences with real GPS, altitude, heading and per-frame person labels are shown in Table 7.24.

**Table 7.24.** Confirmation on real video, main model, 2 frames per second (`sds_mot_confirm.md`). **Preliminary.**

| Sequence | Confirmation | People alerted / eligible | Alerts | False | Duplicate | Time to alert (s, median) |
|---|---|---|---|---|---|---|
| v21, 40 m, 34 people | geo | 12 / 19 | 37 | 13 | 12 | 2.00 |
| | ByteTrack | 2 / 19 | 2 | 0 | 0 | 25.25 |
| | ByteTrack with motion compensation | 2 / 19 | 4 | 0 | 2 | 21.00 |
| v5, 122–140 m, 6 people | geo | 6 / 6 | 9 | 3 | 0 | 1.00 |
| | ByteTrack | 6 / 6 | 11 | 0 | 5 | 1.50 |
| v13, 91 m, 2 people | geo | 2 / 2 | 4 | 0 | 2 | 3.00 |
| | ByteTrack | 1 / 2 | 2 | 0 | 1 | 1.00 |

(ByteTrack with track creation threshold 0.1; threshold 0.25 gives the same number of people alerted.)

On the most crowded sequence (v21), grouping on ground coordinates confirms 12 of 19 people, ByteTrack only 2. **The low frame rate explains most of this**: at 2 frames per second, the IoU between the true boxes of the same person in two consecutive processed frames has a median of 0.46 (v21), 0.53 (v5) and only 0.05 (v13), versus 0.93, 0.94 and 0.84 at 30 frames per second. UAV drift, slight rotation, moving swimmers and small boxes keep overlap low even when the UAV is almost hovering; together with low per-frame recall, ByteTrack creates a new track in almost every frame (v21: 314 matches, 299 distinct IDs). Re-run at 10 frames per second, ByteTrack works again: it alerts 12 of 26 people and geo 13 of 26, but geo raises 44 false alerts out of 78 and ByteTrack only 2 out of 39 (Figure 7.5). At the higher rate, with N and the window unchanged, ByteTrack is therefore clearly preferable on this sequence; the advantage of geo is specific to low rates. On v5 the two methods alert the same people at 2 frames per second.

![**Figure 7.5.** Alerts on the real sequence v21, by kind. Each bar splits the alerts of one run into the first alert of each eligible person, duplicate alerts for a person already alerted, and false alerts that match no labelled person (IoU 0.3 or centre inside the box). A person is eligible when labelled in at least 3 processed frames, so the number of eligible people rises from 19 to 26 at 10 frames per second. Main model, N = 3, ByteTrack with track creation threshold 0.1 (Table 7.24).](figures/fig7_5_confirmation.png){width=100%}

The price of geo is **duplicate and false alerts**: one person is split into several clusters when real GPS drifts, and fixed objects detected repeatedly become alerts. Section 7.3.5 deals with duplicates. Figure 7.6 shows what an operator would receive: the first 12 alerts of the geo run at 2 frames per second, in time order, without selection.

![**Figure 7.6.** The first 12 alerts on the real sequence v21, in time order. Grouping on ground coordinates, main model, 2 frames per second, N = 3. Each tile is a square crop around the confirmed box (yellow) in the frame where the alert was raised; the title gives the alert number and its time from the start of the sequence. The border shows the kind under the rule of Figure 7.5: first alert of a labelled person, duplicate of an earlier alert for the same person, or false alert matching no labelled person. In this window every false alert is a box on a boat. Frames from SeaDronesSee-MOT (Apache 2.0).](figures/fig7_6_alerts.png){width=100%}

**Why telemetry-based motion compensation is not enough.** One might expect that shifting the previous frame's boxes by the motion computed from telemetry would save ByteTrack. The simulation in Table 7.25 shows that this breaks under GPS noise, and shows the mechanism: the error of the shift equals **the difference in GPS noise between two frames**, so the faster GPS jumps (small correlation time τ), the more people are missed.

**Table 7.25.** Miss rate by GPS noise, at 50 m (`rq3_cmc_cause.md`). **Simulation.**

| GPS τ | GPS σ | ByteTrack with motion compensation | geo |
|---|---|---|---|
| 5 s | 0.5 m | 0.900 | 0.033 |
| 5 s | 1 m | 1.000 | 0.033 |
| 30 s | 0.5 m | 0.200 | 0.000 |
| 30 s | 1 m | 0.767 | 0.000 |
| 300 s | 0.5 m | 0.033 | 0.000 |
| 300 s | 1 m | 0.033 | 0.000 |

Geo is almost unaffected (miss rate at most 0.033 in every cell of the grid), because it compares ground distance with a 3 m radius, much larger than the GPS difference between two frames. Telemetry-based motion compensation is only usable with GPS that is stable in the short term (RTK, or GPS filtered by the flight controller's state estimator).

**Tilted camera.** The ground projection initially assumed a camera looking straight down. Every SeaDronesSee sequence with a moving UAV was recorded with a tilted gimbal, so the projection was extended to account for the tilt and checked by the spread of positions of almost stationary people (`georef_pitch.md`, **preliminary**). The result is mixed: clearly better when the UAV moves with moderate tilt (for example sequence v8, pitch −48.0°: spread 4.982 m reduced to 1.301 m), but worse when the camera is close to the horizon and when the UAV is almost hovering; overall the median spread increases (1.336 to 1.603 m) and only 0.515 of the tracks improve. The tilt-aware projection is therefore optional and not enabled by default.

**Answer to RQ3b.** When only a few frames per second are processed, grouping on ground coordinates alerts at least as many people as tracking in the image on the three real sequences (clearly more on one, one more person on another, equal on the third), at the price of more false alerts, and misses fewer people in simulation with GPS noise. This is the third part of the cross-cutting argument: the UAV's telemetry replaces the frame-to-frame continuity an image tracker needs. Limitation: three sequences, with the UAV almost hovering; the case of a fast-moving UAV still relies on simulation.

### 7.3.3 Alert Position Error (RQ3c)

Each alert carries the person's coordinates and a 1σ error radius computed by the system from the error-propagation model (Chapter 4, Table 4.1: GPS 3 m, altitude 2 m, heading 2°, tilt 1° by default). Table 7.26 asks two things: how far positions shift when real GPS is good or bad, and whether the attached radius contains the real person.

**Table 7.26.** Position error at each person's first alert, GPS noise only (`rq3_geoerr.md`). **Simulation.**

| Altitude | GPS σ | Median error (m) | Inside 1σ radius | Inside 95% area | Missed |
|---|---|---|---|---|---|
| 50 m | 0 m | 0.250 | 1.000 | 1.000 | 0.000 |
| 50 m | 1 m | 1.282 | 1.000 | 1.000 | 0.000 |
| 50 m | 3 m | 3.956 | 0.278 | 1.000 | 0.033 |
| 50 m | 5 m | 6.591 | 0.181 | 0.833 | 0.100 |
| 100 m | 3 m | 4.275 | 0.274 | 1.000 | 0.033 |
| 100 m | 5 m | 7.362 | 0.241 | 0.763 | 0.033 |

**GPS is the main source of error**: the median error follows GPS σ and barely changes with altitude. **The 1σ circle is too narrow to search with**: when real GPS matches the assumption (σ 3 m), only about a quarter of the people lie inside the 1σ radius (0.278 and 0.274). This is qualitatively what theory predicts: a two-dimensional error has a Rayleigh distribution, and the 1σ circle contains only about 39% of the probability; the simulated share is lower still. The 95% area (radius 2.448σ) contains every person in every cell with GPS σ up to 3 m; the ground station map therefore draws the **95% search area**, not the 1σ circle. When real GPS is worse than assumed (σ 5 m), the 95% area is no longer enough (0.763–0.833): the radius is only right when the error model is set from the UAV's real GPS. The thesis therefore allows GPS σ to be taken from the accuracy the receiver reports in each frame. In the simulation, when the receiver reports correctly, the 95% area contains every person in every cell, even when GPS degrades mid-flight (a fixed σ contains only 0.833–0.933 in that case), and it narrows when GPS is good (50 m, σ 1 m: radius 8.069 down to 4.141 m); if the receiver reports half the real error, the area is too narrow, containing only 0.652–0.963 (`rq3_gpsacc.md`, **simulation**).

**Heading bias causes false splits at high altitude.** With GPS σ 1 m, a fixed 5° compass bias splits one person into several alerts: on average 5.333 false splits per scenario at 100 m, versus 0.333 at 50 m (`rq3_geoerr.md`). A heading bias rotates coordinates around the point below the UAV; the higher the UAV, the further the same angle pushes the projected point, beyond the 3 m grouping radius. The ground station can merge this part into one incident (Section 7.3.5). The thesis adds an on-board self-calibration step: when flying straight, the course computed from GPS is an independent measurement of the heading, so the median of yaw minus course estimates the compass bias (Section 4.2.3). In the simulation, the estimated bias is off by at most 0.228° when flying straight with GPS σ 1 m, and false splits at 100 m with a 5° bias drop from 5.333 to 0.333 per scenario; when the compass is not biased, the cost is a slightly larger position error (1.387 to 1.538 m). This is the most favourable case: in a lawn-mower pattern 3.000 false splits remain (from 8.333), and with GPS σ 3 m flying straight, splits drop from 5.000 to 2.000 while the median position error rises from 4.206 to 4.770 m (`rq3_yawcalib.md`, **simulation**). This is another example of the cross-cutting argument: the UAV's own telemetry is used to correct its telemetry.

Limitations: people are stationary, the camera looks straight down, and the simulated detector places boxes exactly on the person; people whose alert is more than 10 m off are counted as missed and excluded from the "inside" shares, so at σ 5 m those shares are optimistic.

### 7.3.4 Link Outages and Alert Latency (RQ3d)

Alerts are written to disk before being sent and resent with a waiting time that doubles after each failure, up to 30 s (Section 4.7.1). The thesis adds **link probing**: when packets are waiting and nothing has been sent for 2 s, the oldest pending position packet is tried; if it goes through, all pending packets are sent at once. Table 7.27 and Figure 7.7 compare with and without probing.

**Table 7.27.** Alert latency to the ground station (`rq3_network.md`). **Simulation.**

| Packet loss | Outage | Probing | Median latency (s) | Maximum latency (s) | Alerts lost |
|---|---|---|---|---|---|
| 0 | none | no | 0.000 | 0.000 | 0.000 |
| 0 | 15–45 s | no | 8.667 | 36.500 | 0.000 |
| 0 | 15–45 s | yes | 5.917 | 27.500 | 0.000 |
| 0.5 | none | no | 0.250 | 41.167 | 0.000 |
| 0.5 | none | yes | 1.167 | 8.333 | 0.000 |
| 0.5 | 20–35 s | no | 3.000 | 48.000 | 0.033 |
| 0.5 | 20–35 s | yes | 3.417 | 17.333 | 0.000 |
| 0.5 | 15–45 s | no | 10.583 | 60.500 | 0.000 |
| 0.5 | 15–45 s | yes | 9.000 | 29.167 | 0.000 |

**With probing no alert is lost**, even with half the packets lost plus a 30 s outage; without probing one cell loses 0.033 (one alert in three scenarios did not reach the station within 60 s of resending). **Without a long outage the median latency is small and the maximum is the problem**; with a 30 s outage the median itself is 5.917–10.583 s. With a doubling waiting time, a packet that fails just before the link returns can wait almost 30 s more. Probing removes that unnecessary wait (packet loss 0.5: maximum latency 41.167 s down to 8.333 s) at almost no extra data (2.647 versus 2.629 KB per alert with a 20–35 s outage), because each probe is a single position packet. Probing does not lower every figure: with packet loss 0.5 the median rises from 0.250 to 1.167 s without an outage and from 3.000 to 3.417 s with the 20–35 s outage. The remaining delay with probing is mainly the outage itself: an alert created during an outage cannot reach the station before the link returns.

![**Figure 7.7.** Maximum alert latency with and without link probing in simulation. Latency is the time from creating an alert to the station's acknowledgement of its coordinates; each bar is the mean over 3 seeds of the largest latency in a 60 s flight, with ±1 standard deviation cut at 0. The figure includes the packet-loss level 0.2 that Table 7.27 leaves out. Probing never makes the maximum worse, and helps most when packets are lost often.](figures/fig7_7_latency.png){width=100%}

**Burst loss.** Table 7.27 assumes each send fails independently. Real weak links usually last, so burst loss was also simulated with the Gilbert–Elliott model [@gilbert1960burst; @elliott1963burst] (the link switches between a good and a bad state, losing every packet in the bad state) and compared with scattered loss at **the same average loss rate** (Table 7.28; 120 s flights and 5 seeds, so not directly comparable with Table 7.27).

**Table 7.28.** Scattered versus burst loss, average loss rate 0.5, with probing (`rq3_burst.md`). **Simulation.**

| Loss pattern | Median latency (s) | Maximum latency (s) | Alerts lost |
|---|---|---|---|
| Scattered 0.5 | 0.850 | 8.400 | 0.000 |
| Bursts bad 10 s / good 10 s | 4.350 | 15.800 | 0.000 |
| Bursts bad 30 s / good 30 s | 19.900 | 44.400 | 0.000 |

At the same loss rate, longer bursts delay alerts more, because every send within a burst fails; this delay is mainly the remaining length of the burst, which no resending strategy can shorten. Probing still loses no alert in any cell; without probing, the 30 s burst cells lose 0.080–0.180 of the alerts.

Limitations: no real network measurements were available to choose burst lengths; the number of seeds is small relative to the variability of long bursts, so maximum latency varies strongly between seeds (standard deviations are in the result files listed in Appendix B; `rq3_network.md`, `rq3_burst.md`).

### 7.3.5 Merging Alerts into Incidents (RQ3e)

Geo produces duplicate alerts (Table 7.24). Two ways of reducing duplicates were compared on the three real sequences:

- **Dropping on the edge device**: a new alert within 3 m of an alert sent in the last 60 s is not sent. This reduces duplicates (v21: 12 to 7) but **loses people**: v21 has 10 instead of 12 people alerted, because swimmers close together are treated as one (`alert_memory.md`).
- **Merging at the ground station**: every alert is still sent, and the station attaches each alert to the nearest incident within reach. No alert is dropped; an operator opening an incident still sees each alert and its crop.

**Table 7.29.** Merging geo alerts into incidents at the ground station, by merging radius (`alert_memory.md`).

| Sequence | Merging radius | Alerts | Incidents | Incidents mixing more than one person | People split |
|---|---|---|---|---|---|
| v21 (12 people alerted) | 3 m | 37 | 27 | 6 | 6 |
| | 5 m | 37 | 19 | 5 | 6 |
| | 10 m | 37 | 10 | 3 | 3 |
| v5 (6 people) | 3 m | 9 | 9 | 0 | 0 |
| | 5 m | 9 | 8 | 0 | 0 |
| | 10 m | 9 | 4 | 2 | 0 |
| v13 (2 people) | 3 m | 4 | 3 | 0 | 1 |
| | 5 m | 4 | 2 | 0 | 0 |
| | 10 m | 4 | 1 | 1 | 0 |

A 5 m radius is chosen as the default: on the two sparse sequences no person is split and none are mixed, and the crowded sequence v21 goes from 37 alerts to 19 incidents. On v21 no radius removes both splits and mixes, because the swimmers are closer together than the drift of their positions: this is a limit of geolocation, not something a merging rule can fix. Because merging at the station drops no alert, no alert is lost; the cost is that several people can share one incident (on v21 at 5 m, 9 of the 12 alerted people). In rescue, missing a person costs far more than an extra alert, so the thesis **keeps every alert on the edge and merges at the station**.

Limitations: three sequences, matched against labels in image space; the 5 m radius was chosen on the same three sequences it is reported on; merging by the error radius attached to each alert could not be tested because the error radius was still a constant when these runs were made.

**People per incident.** Merging at the station turns a group of people into one incident, so each alert carries an estimated number of people within 5 m (Sections 4.6.3 and 4.7.3); the incident keeps the largest count. Counting from the detections of the confirming frame falls short when the detector misses some of the group in that frame; also counting clusters seen at least twice recently fixes most of this. In a simulation with groups of 4 people and recall 0.7, the share of alerts with the correct count rises from 0.303 to 0.524 (recall 0.9: 0.533 to 0.900), with no change for single people (**simulation**). On the crowded real sequence v21, however, this count is worse than counting per frame (correct count 0.792 down to 0.583, overcounting in 8 of 24 alerts): one person's position drifts with GPS, so that person is split into several clusters, and the extra clusters are counted as other people (`rq3_group.md`). A third method (people seen together in at least two frames) avoids that overcount but is not better either (0.750). The thesis keeps per-frame counting. This is an example of the simulation ignoring exactly the phenomenon that decides the result, so every simulation conclusion in this chapter should be read together with the checks on real video.

## 7.4 Cross-Cutting Argument: Flight Data Help All Three Stages

The results of the three questions share one mechanism: **using telemetry the UAV already has (altitude, GPS, heading) in place of a fixed assumption**.

- **Detection (RQ1d):** altitude tells how many pixels a person will cover, so the frame can be downscaled to the size the model handles best. On 4K SeaDronesSee this raises the main model's AP50 with tiling from 0.235 to 0.531 (Table 7.11).
- **Speed (RQ2):** the same downscaling reduces the number of tiles to run, and the same altitude and speed tell how many frames per second are needed (Table 7.23). On 4K frames taken at about 40 m the tiles drop from 32 to 6 and the median total time in FP16 from 120.57 ms to 77.34 ms on the T4 (Table 7.18), while AP50 rises.
- **Confirmation (RQ3b):** GPS and heading allow sightings to be linked on ground coordinates without boxes overlapping between frames; this confirms people at 2 frames per second, where the image tracker breaks on the crowded sequence and in simulation (Tables 7.24 and 7.25); at 10 frames per second the advantage disappears.

The other side of the argument must also be stated: the system depends on the quality of its telemetry. GPS worse than assumed makes the 95% search area insufficient (Table 7.26), a compass bias causes false splits at high altitude (Section 7.3.3), and noisy gimbal angles make the tilt-aware projection worse on some sequences (Section 7.3.2). Where telemetry is absent, as in the flood test set, altitude-based downscaling cannot be applied and the detector alone decides the result (Section 7.1.1).

## 7.5 Error Analysis

Table 7.4 pools ten videos into four size groups. This section breaks the same locked results down further: by video, by the number of pixels the network actually sees, by frame resolution, and by the attributes of the people who are missed. It ends with a flight rule derived from these results. Nothing is re-run and no parameter is chosen on the flood set: the analysis re-reads the stored predictions and the locked labels (`flood_by_video.md`). A person counts as detected when a box with confidence ≥ 0.25 matches it at IoU ≥ 0.5 in greedy whole-image matching; the totals reproduce Table 7.4 (operating recall of the main model 0.244, 1.638 false alarms per frame).

### 7.5.1 By Video

**Table 7.30.** Detected people by video on the flood test set. Confidence 0.25, IoU 0.5. Scale: factor from the original frame to the 1280 input of the full-image pass. Median sizes are short sides of the labelled boxes, in the original frame and at the network input. In brackets: operating recall. Videos are named as in Table 6.4 without the video ID; Base, Main and Main + tiles are the base model, the main model and the main model with tiling; false alarms are those of the main model.

| Video | Frame | Scale | People | Median px, frame | Median px, input | Base | Main | Main + tiles | False alarms / frame |
|---|---|---|---|---|---|---|---|---|---|
| hue | 1080p | 0.667 | 51 | 14.550 | 9.700 | 17 (0.333) | 24 (0.471) | 30 (0.588) | 1.000 |
| hue-short | 1080p, vertical | 0.667 | 35 | 25.970 | 17.313 | 11 (0.314) | 12 (0.343) | 15 (0.429) | 0.348 |
| nidarx | 1080p | 0.667 | 241 | 14.890 | 9.927 | 44 (0.183) | 48 (0.199) | 63 (0.261) | 2.375 |
| sanangelo | 720p | 1.000 | 5 | 47.640 | 47.640 | 0 (0.000) | 0 (0.000) | 0 (0.000) | 0.733 |
| texas | 720p | 1.000 | 21 | 34.810 | 34.810 | 10 (0.476) | 8 (0.381) | 9 (0.429) | 1.133 |
| thainguyen | 480p | 1.499 | 98 | 7.935 | 11.893 | 11 (0.112) | 27 (0.276) | 27 (0.276) | 7.621 |
| vn-tuoitre | 1080p | 0.667 | 5 | 11.550 | 7.700 | 0 (0.000) | 0 (0.000) | 0 (0.000) | 0.250 |
| washington | 1080p | 0.667 | 53 | 35.730 | 23.820 | 17 (0.321) | 5 (0.094) | 6 (0.113) | 0.133 |
| **All 10 videos** | | | 509 | 14.050 | 11.193 | 110 (0.216) | 124 (0.244) | 150 (0.295) | 1.638 |

Two videos without people (duvall, 854×480; mientrung-short, 1080×1920) contribute only false alarms: 0.000 and 0.174 per frame for the main model. Every video has many missed people. The main model does best on hue (0.471; 0.588 with tiling) and worst on washington (0.094), the video with the largest people, where the base model finds clearly more (0.321): the weakness with large people of Section 7.1.1. The 480p Thai Nguyen video has the smallest people and the most false alarms, largely from the unlabelled crowd frame. One source holds 241 of the 509 people, and four videos have five people or fewer; their rows are illustrations, not estimates.

### 7.5.2 Pixels the Network Sees, and Frame Resolution

When the whole frame is processed at 1280, the detector does not see the person at its size in the original frame. Ultralytics rescales the long side to 1280: a 1080p frame is shrunk by 0.667 and a 480p frame is enlarged by 1.499. Figure 7.8 plots the main model's recall against both measures.

![**Figure 7.8.** Operating recall of the main model on the flood test set by person size, measured in the original frame and as seen by the network (after the rescaling of the full-image pass), with the controlled SeaDronesSee curve of Figure 7.1 for comparison. Size groups with fewer than 10 people are left out; the band is the 95% confidence interval of the network-pixel curve from the bootstrap by source.](figures/fig7_8_network_px.png){width=90%}

Measured in network pixels, recall rises steadily from 0.026 at 4–6 px to 0.379 at 23–32 px; measured in frame pixels, the curve goes up and down (0.215 at 6–8 px, then 0.160 at 8–11 px). The resolution comparison in Table 7.31 points the same way.

**Table 7.31.** Main model, people of 8–16 px, by frame resolution. Detected / people = operating recall.

| Size measured | 1080p (5 videos, scale 0.667) | 480p (Thai Nguyen, scale 1.499) |
|---|---|---|
| 8–16 px in the original frame | 24 / 160 = 0.150 | 16 / 41 = 0.390 |
| 8–16 px as seen by the network | 46 / 169 = 0.272 | 19 / 76 = 0.250 |

At the same frame size, the enlarged 480p people are found more than twice as often; at the same network size, the two resolutions agree. With a single 480p video and different scenes this is suggestive rather than controlled; the controlled experiment is the downscaled SeaDronesSee of Section 7.1.1, whose curve has the same shape. Three answers follow for the main model, in network pixels:

- **Below 8 px it is not usable:** 0.101 at 6–8 px and 0.026 at 4–6 px on flood images; on SeaDronesSee at most 0.256 below 6 px.
- **On flood images it works best at 11–32 px**, with recall between 0.319 and 0.379; no size group reaches 0.5.
- **The stable range measured under control is 8–45 px:** on SeaDronesSee the point estimate stays at or above 0.5 throughout, peaking at 0.624 at 16–23 px (0.494 at 6–8 px). This rule for "stable" was set after the SeaDronesSee curve was known and before the flood breakdown was computed; the intervals by video are wide. Above 45 px the main model drops, while the base model is strong on large people (0.690 at 23–32 px on flood images): the two models complement each other by size.

The flood curve lies about a quarter below the SeaDronesSee curve at every size: the same number of pixels is harder to read in turbid water, among roofs, debris and crowds. Camera resolution helps only if the network sees it: on the 1080p videos, tiling at 1:1 finds 34 of the 160 people of 8–16 px (0.212) against 24 (0.150) for the full-image pass.

### 7.5.3 Why People Are Missed

The main model misses 385 of the 509 people. In network pixels, it misses 105 of the 115 people below 8 px and 182 of the 249 people of 8–16 px; most missed people are smaller than 16 px. Within the same size group, frames tagged with glare, blur or floating debris do not show lower recall (for example 8–16 px: glare 0.301 against 0.243 without; debris 0.311 against 0.228); the tags are per frame and follow the videos, so they cannot be separated from the scene. The exception is large people who are occluded or partly submerged: above 32 px the main model finds 1 of 15 occluded people (0.067, against 0.310 for the rest) and 1 of 14 partly submerged people (0.071, against 0.300), where the base model finds 0.533 and 0.429. Cells are small, so these shares are indications, not statistical conclusions.

### 7.5.4 A Flight Rule

The size thresholds above translate into a maximum flight altitude with the pipeline's own formula (person size × focal length / altitude, 82° diagonal field of view), multiplied by the scale of Section 7.5.2. Table 7.32 uses 8 px, the lowest usable size, and 16 px, the start of the best range on flood images.

**Table 7.32.** Maximum altitude for a 0.5 m person to reach a given size at the network input.

| Camera | Processing | Scale | Person ≥ 8 px | Person ≥ 16 px |
|---|---|---|---|---|
| 4K (3840×2160) | Full image at 1280 | 0.333 | 52.8 m | 26.4 m |
| 4K | Tiles of 640 at 1:1 | 1.000 | 158.4 m | 79.2 m |
| 1080p | Full image at 1280 | 0.667 | 52.8 m | 26.4 m |
| 1080p | Tiles of 640 at 1:1 | 1.000 | 79.2 m | 39.6 m |
| 720p | Full image or tiles | 1.000 | 52.8 m | 26.4 m |

With the full-image pass at 1280, a 4K, a 1080p and a 720p camera put the person at the same size in front of the network: the better camera is wasted. Only tiling turns resolution into altitude, at the cost of more tiles per frame and therefore lower speed (no configuration reaches 8 frames per second, Section 7.2). This is the reason for altitude-based downscaling (Section 7.1.4): keep people in the range the network sees well, and spend no tiles on people who are already large enough. The 0.5 m person is the pipeline's assumption; labelled boxes on SeaDronesSee are about 1.8–2.6 times larger (Section 4.4.4), so with a 1.0 m person every altitude doubles (316.8 m for 4K tiles at 8 px). The rule has not been checked on a real flight.

**A flight band over obstacles.** Table 7.32 gives how high the UAV may fly before people become too small; obstacles give how low it may fly. Combining the good-detection ranges of Section 7.1.7 with obstacle heights gives a band of altitudes for each configuration. Its lower bound is the larger of the highest obstacle plus a safety margin and the altitude below which people exceed the good range; its upper bound is the smaller of the altitude up to which people still reach the good range and the regulatory ceiling. With altitude-based downscaling people are never too large, so only the upper size limit applies. The inputs are: concrete distribution poles of 14 m, the length from which poles are made in joined sections **[CHECK citation: TCVN 5846:1994]** (pole length, so the height above ground is lower); double-circuit 500 kV transmission towers of 66 m, the upper end of a range of 46–66 m **[CHECK citation: CPUC transmission structures fact sheet]** (a US figure, used for reference only); a ceiling of 120 m, the general limit of the EASA open category **[CHECK citation: EASA]**, not confirmed as the Vietnamese national limit; and a safety margin of 10 m above obstacles, which is an assumption. Buildings and trees have no source yet and are not included.

**Table 7.33.** Flight band of the main model by camera and processing, 82° diagonal field of view, nadir view (`flight_band.md`). "Too large below" and "large enough up to" come from the good range of Section 7.1.7 (tiling 6–45 px, full image 8–45 px at the network input). A calculation, not checked on a real flight.

| Camera | Processing | Person | Too large below | Large enough up to | No obstacle | Distribution poles (14 m) | 500 kV towers (66 m) |
|---|---|---|---|---|---|---|---|
| 4K | Full image at 1280 | 0.5 m | 9.4 m | 52.8 m | 9.4–52.8 m | 24.0–52.8 m | **no band** |
| 4K | Full image at 1280 | 1.0 m | 18.8 m | 105.6 m | 18.8–105.6 m | 24.0–105.6 m | 76.0–105.6 m |
| 4K | Tiles of 640 at 1:1 | 0.5 m | 28.2 m | 211.2 m | 28.2–120.0 m | 28.2–120.0 m | 76.0–120.0 m |
| 4K | Tiles of 640 at 1:1 | 1.0 m | 56.3 m | 422.4 m | 56.3–120.0 m | 56.3–120.0 m | 76.0–120.0 m |
| 4K | Tiles, downscaled by altitude | 0.5 m | — | 211.2 m | 0.0–120.0 m | 24.0–120.0 m | 76.0–120.0 m |
| 1080p | Full image at 1280 | 0.5 m | 9.4 m | 52.8 m | 9.4–52.8 m | 24.0–52.8 m | **no band** |
| 1080p | Tiles of 640 at 1:1 | 0.5 m | 14.1 m | 105.6 m | 14.1–105.6 m | 24.0–105.6 m | 76.0–105.6 m |
| 1080p | Tiles, downscaled by altitude | 0.5 m | — | 105.6 m | 0.0–105.6 m | 24.0–105.6 m | 76.0–105.6 m |

For the system's own configuration (4K, tiling, downscaling by altitude, main model) the recommended band is **24.0–120.0 m where there are distribution lines and 76.0–120.0 m near 500 kV lines**, for a 0.5 m person: people stay large enough up to 211.2 m and are never too large, so the upper bound is set by the ceiling, not by the model. The full-image pass gives the narrowest band: a 0.5 m person is large enough only up to 52.8 m with any camera, so it **cannot clear a 500 kV line**, one more reason to tile high-resolution frames. Tiling without downscaling has a lower bound set by the model itself: on 4K, below 28.2 m a 0.5 m person exceeds 45 px, where the main model is poor; flying lower is not always better, and downscaling removes this bound. The base model needs large people and has a much lower band (4K full image, 0.5 m person: only up to 18.4 m); none of its configurations has a band above a 500 kV line. Limitations: the good range was measured on the sea, while on flood images the main model works best at 11–32 px (Section 7.5.2), which narrows the band; obstacle heights are partly sourced and partly foreign; the band does not account for how long a person stays in view or how many frames are processed, both of which worsen when flying low (Section 7.3.1).


### 7.5.5 Illustrative Frames and Label Errors

The illustrative frames are chosen by three rules fixed before the lock (`tools/demo_panels.py`; Section 5.6), comparing the base model with the main model: the frame with the most small people (`thainguyen_002160`, 69 people all below 16 px: the base model finds 11, the main model 27 but adds 42 false alarms versus 7), a typical frame (`nidarx_000300`) and the frame with the most errors (`nidarx_000600`, 67 people: the base model finds 7, the main model 19) (`runs/demo/flood_panels/picks.csv`).

The three frames are not reproduced in this document, because the flood videos remain the copyright of their owners (Copyright Acknowledgements); they are shown, with the boxes of both models, only during the defence.

To give a visual impression without the flood frames, Figure 7.9 applies the same three rules, unchanged, to SeaDronesSee val, whose images may be reproduced (Copyright Acknowledgements). It compares the base model on the full image with the selected configuration of research question 2 (main model, downscaled to an expected 10 px by altitude, then tiled), at confidence 0.25 and IoU 0.5. Each frame is cropped by a fixed rule as well: the smallest rectangle containing every label and every box of both models, widened by a margin and the same for both models. The three frames are single examples, not a measurement; the rates are those of Table 7.11.

![**Figure 7.9.** The base model and the selected configuration on three SeaDronesSee val frames chosen by fixed rules. (a) Typical frame (recall of the main model closest to its overall recall): both find 4 of 7 people; the base model adds one false alarm next to the boat. (b) Frame with the most people below 16 px (no val frame has more than one): both find 2 of 4; the base model adds 2 false alarms. (c) Frame where the main model misses the most people: neither model matches any of the 6 labelled people, even at IoU 0.3. The main model's 6 boxes lie on the swimmers, while every label appears shifted to the left of its swimmer by a similar distance; the frame looks like a label misalignment rather than a detector failure, but this was not verified against the original annotations. Green: found; red: labelled person without a matching box; yellow: box without a matching label.](figures/fig7_9_qualitative.png){width=100%}

The largest single source of false alarms found so far is not the model but the labels: the clearly visible crowd in frame `thainguyen_003120` was not labelled (Section 7.1.1). According to the labelling guide, a crowd in which individuals cannot be separated should be covered by an ignore region; this frame was left empty. Another frame from the same video (`thainguyen_000144`) also has no labels and 17 boxes with confidence ≥ 0.25 from the main model; on inspection it shows clearly visible people on motorbikes and on foot, so it is a second unlabelled frame (Section 7.1.5). The 480p Thai Nguyen video, where all labelled people are below 16 px, also receives the most boxes from the main model; a crop-by-crop error analysis has not been done.

Two kinds of false alarms already seen on data with water are recorded for comparison: on AFO, boards, boats and floating objects are called people (operating precision of the base model 0.300, `afo_E1_E2.md`); on SeaDronesSee, fixed objects detected repeatedly become false alerts (v21: 13 of 37 alerts, Table 7.24).

## 7.6 System Demonstration

This section measures nothing new; it shows the components running together as one system.

- **Simulated flight over a flood area** (Section 4.8.1): the UAV flies a lawn-mower pattern, images are rendered from a synthetic flood scene with roofs, trees, floating debris and people, detections come from a simulated detector that follows the measured recall curve (the model is not run on the synthetic images), the rest of the on-board pipeline runs as on real video, and the ground station shows the UAV position, the scanned area, alerts and 95% search areas on the map. Because the people's positions are known, the map can check every incident against the real people: found, inside the search area, missed, false alarm.
- **Real SeaDronesSee video** with real telemetry: the same interface, with alerts on real 4K images.
- **Two UAVs** reporting to one station (`multi_uav_demo.md`, **illustration**): 37 alerts per UAV merge into 20 incidents, 18 of which are seen by both UAVs; both UAVs replay the same video with different GPS, so this checks the data flow, not merging accuracy.
- **Sandbox** in the experiment console: change altitude, speed, GPS, network and device, re-run the flight and compare runs side by side.

![**Figure 7.10.** Dispatch screen during a scan. It shows the scanned area, camera footprint, incidents with their 95% search areas, and the incident list ranked by priority with the reason for each score. Captured from the defence demonstration script (simulated flight over a synthetic flood scene, outage from 60 s to 90 s of flight time); the interface is in Vietnamese for local operators.](figures/fig7_9_dispatch_scan.png){width=100%}

![**Figure 7.11.** Map after the flight with the ground-truth overlay. The overlay is switched on for illustration only; the official metrics are those of Section 7.3.](figures/fig7_10_dispatch_truth.png){width=100%}

## 7.7 Comparison with Prior Work

The numbers of this chapter cannot be set side by side with published numbers: datasets, splits, metrics and hardware differ, and no earlier work evaluates on the flood test set. The comparison is therefore about direction: where each result agrees with earlier work, where it adds a condition, and where it disagrees.

- **Tiling.** SAHI raises AP on VisDrone and xView by slicing [@akyon2022sahi], while in this thesis tiling on VisDrone is not better than the full image at 1280 px (Section 7.1.3). The two results do not conflict: three quarters of the VisDrone val images are only 1360 px wide, so a 1280 px input already keeps almost native resolution. On 4K frames tiling does matter, but only together with downscaling (Section 7.1.4).
- **Resizing by altitude.** @messmer2022adaptive and @ahmed2025altitude report that resizing UAV images by altitude improves accuracy and speed; on SeaDronesSee, the set used by @ahmed2025altitude, the thesis finds the same direction for the main model (Table 7.11). It adds a condition: the base model given the same downscaling shows no significant gain, so the benefit depends on the size range the detector was trained for. This agrees with the scale-matching argument of TinyPerson [@yu2020scalematch], and the thesis reports it with paired confidence intervals over videos, which neither paper gives.
- **Association in world coordinates.** @wang2025middtd find that adding world coordinates reduces identity switches for every tracker they test, at 30 frames per second. The thesis agrees in direction and shows that the gain depends on the processing rate: at 2 frames per second grouping on ground coordinates alerts far more people than ByteTrack, at 10 frames per second the two alert almost the same number and grouping makes many more false alerts (Table 7.24). Their method combines world coordinates with image-based association and appearance, whereas the thesis groups by position alone; this may be one reason for the false alerts at the higher rate, but it was not tested.
- **Disaster training data.** @nihal2024c2a report that training with C2A helps on disaster scenes (summary of the paper only). In this thesis, adding C2A made small people clearly worse (Table 7.8). The settings differ: the thesis measures small people on VisDrone and SeaDronesSee rather than the C2A test images, and adds C2A to data that is mostly small people. The result is a warning about mixing data of a different size range, not a contradiction of their benchmark.
- **The difficulty itself.** Surveys of aerial search and rescue name the small size of people as a main difficulty [@zhang_sarsurvey; @martinez2025maritime]. The thesis puts a number on it for its models: below about 6–8 px no model detects people reliably (Section 7.1.1).

## 7.8 Requirements Verification

This section closes the loop with Chapter 3: for every functional and non-functional requirement it states whether the requirement is met and where the evidence is. It introduces no new measurements. Four statuses are used: **met** (verified by tests or by the results of this chapter), **met in simulation** (verified only in the simulators of Chapter 4, Section 4.8), **implemented, not evaluated with users** (the function exists and is tested, but its value for rescue workers was not measured), and **partly met** or **not verified** where the evidence falls short.

**Table 7.34.** Verification of the functional requirements (Table 3.2).

| ID | Short name | Status | Evidence |
|--------|------------------|--------------|------------------------------------------|
| FR1 | Video and telemetry input | Met | Telemetry interpolation, DJI `.SRT` parsing and frame timing tests (Chapter 5, Section 5.5); real telemetry of three SeaDronesSee sequences (Section 7.3.2). No DJI flight log of this thesis was available |
| FR2 | Person detection, tiling, altitude-based downscaling | Met | Section 7.1; tiling and box-mapping tests (Section 5.5) |
| FR3 | Pixel-to-GPS mapping and position error | Met, with a limit | Round-trip tests (Section 5.5); the 95% search area contains the real person when GPS is no worse than assumed (Section 7.3.3, simulation). Projection with the gimbal angle is not yet more stable on real video |
| FR4 | Confirmation and alternative tracking | Met | Section 7.3.2, three real sequences and simulation |
| FR5 | Outbox, ordering, retry, link probing | Met | Fault-injection tests (Section 5.5); no alert lost in any outage scenario (Section 7.3.4, simulation) |
| FR6 | Periodic status and trail resend | Met | Status tests (Section 5.5); dispatch screen (Section 7.6) |
| FR7 | Alert intake with acknowledgement and de-duplication | Met | Ground-station API tests (Section 5.5) |
| FR8 | Merging alerts into incidents | Met | Section 7.3.5: duplicates reduced without dropping alerts |
| FR9 | Explainable priority | Implemented, not evaluated with users | Priority tests (Section 5.5); reasons shown on the dispatch screen (Section 5.8) |
| FR10 | Dispatch screen | Met | Section 7.6, Figures 5.1, 7.10 and 7.11 |
| FR11 | Tag, close and reopen incidents | Met | Ground-station API tests (Section 5.5) |
| FR12 | Rescue-team tools | Implemented, not evaluated with users | GPX export test (Section 5.5); Section 5.8 |
| FR13 | Replay and simulators with a fixed seed | Met | Determinism tests (Section 5.5); Chapter 4, Section 4.8 |
| FR14 | Metrics computed from logs | Met | Hand-computed metric examples (Section 5.5); Chapter 6, Section 6.3 |

**Table 7.35.** Verification of the non-functional requirements (Table 3.3).

| ID | Quality | Status | Evidence |
|--------|------------------|--------------|------------------------------------------|
| NFR1 | Accuracy on small people | Partly met | Results are reported by person size throughout Section 7.1, but below about 6–8 px no model detects people reliably, and on the flood test set fine-tuning raised small-person recall without raising AP50 (Section 7.1.1) |
| NFR2 | Throughput on the edge device | Not verified on the target device | On the T4 the selected configuration is above the 8 frames per second ceiling of research question 3 (Table 7.20). Weak Jetson devices reach the 2 frames per second of the proposal only by estimate, and fall short of the higher rate needed when flying low (Table 7.21) |
| NFR3 | Robustness to the network | Met in simulation | Fault-injection tests (Section 5.5); no alert lost and no duplicate shown (Section 7.3.4) |
| NFR4 | Bandwidth | Met | Only coordinates and small crops are sent, never video (Chapter 4, Section 4.7) |
| NFR5 | Offline operation | Met | Test that the dispatch page loads nothing from the internet (Section 5.5) |
| NFR6 | Portability | Partly met | The ground station installs and runs without PyTorch (Docker image, Section 5.7); installation on a Jetson was not possible in this work |
| NFR7 | Reproducible results | Met | Provenance file per run, pinned dependencies, hash-locked test set (Sections 5.4 and 5.6); every table of this chapter names its source (Appendix B) |
| NFR8 | Testability | Met | The whole test suite runs without a model, GPU or dataset (Section 5.5) |
| NFR9 | Explainability for operators | Implemented, not evaluated with users | Priority reasons, crops and search areas on the dispatch screen (Section 5.8) |

Of the 23 requirements, 17 are met (NFR3 only in simulation, FR3 with the limit noted), three are implemented but not evaluated with rescue workers, two are partly met and one, throughput on the target device, could not be verified without a Jetson. The unmet parts are the same ones the thesis lists as limitations (Chapter 8, Section 8.3): no edge device, no evaluation with users, and the lower size limit of detection.

## Chapter Summary

- **Research question 1.** Training data matter most for small people; architecture (P2) and tiling on medium-resolution images help very little. Fine-tuned models are weak with large people; altitude-based downscaling compensates on SeaDronesSee. Adding disaster images with large people by simple mixing costs small people. On the flood test set, fine-tuning raises recall for small people but not AP50: the base model is more conservative and keeps the highest AP50, even when one unlabelled frame is excluded; as on SeaDronesSee and unlike VisDrone, the base model is first; no separate effect of glare, blur or floating debris could be measured. Broken down further (Section 7.5), the size that matters is the size the network sees, not the size in the frame: below 8 px the main model is not usable, it works best at 11–32 px on flood images, and with the full-image pass a higher camera resolution brings no gain; most missed people are smaller than 16 px. Under control on SeaDronesSee, the main model detects well between 6 and 45 px at the network input and fails on very large people, which it often splits into many boxes, while the base model is good only from 45 px (Section 7.1.7). Combining the two at 45 px raises the main model's AP50 on flood images significantly but not to the base model's level. On-screen text causes no false alarms; the worst video's false alarms come mostly from unlabelled people. A flight band follows from the size ranges and obstacle heights: 24.0–120.0 m over distribution lines and 76.0–120.0 m near 500 kV lines for the system's configuration (Section 7.5.4).
- **Research question 2.** On the T4, TensorRT FP16 is 1.833–3.028 times faster than PyTorch with almost no loss in accuracy; INT8 adds little speed and compresses confidence, losing half of the operating recall for people below 8 px at the current threshold. The selected configuration is FP16 with altitude-based downscaling, on the Pareto front with the highest recall. Its most time-consuming stage is downscaling the 4K frame, not inference; by estimate, weak devices fall short exactly when flying low.
- **Research question 3.** At 2 frames per second, grouping on ground coordinates misses fewer people than image tracking in simulation and on the crowded real sequence, with more false alerts; at 10 frames per second ByteTrack alerts nearly as many people (12 versus 13 of 26) with far fewer; an altitude-dependent rate reduces misses when flying low and computation when flying high; the 95% search area contains the real person when GPS is no worse than assumed; link probing loses no alert and cuts maximum latency; merging at the station reduces duplicates without dropping alerts.
- **Requirements.** 17 of the 23 requirements of Chapter 3 are met; the rest are the edge-device throughput (not verifiable without a Jetson), portability to a Jetson and accuracy on the smallest people (partly met), and three operator functions that were not evaluated with rescue workers (Section 7.8).
