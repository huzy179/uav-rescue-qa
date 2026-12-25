# Chapter 7. Results and Discussion

> **Draft note (remove in the final document).** English version of `docs/luan_van/chuong5.md`, after the flood test set was locked and evaluated (`docs/results/flood.md`). Every number is copied from `docs/results/` (each table names its source file), which in turn copies from CSV files in `runs/`. Results labelled **Preliminary** or **Simulation** keep that label. Shortened for length: supporting tables, sensitivity analyses, negative variants and the requirement tables were moved to Appendix D without changing any number. Flood frames are not reproduced (decision #12).

This chapter reports the results for the three research questions, one subsection per sub-question of Table 1.2. Supporting tables are in Appendix D. Three conventions apply throughout:

- **AP50** is average precision at IoU 0.5, computed from predictions at confidence threshold 0.001. **Operating recall** is the share of people detected at confidence 0.25, the threshold a deployed system would use.
- **95% CI** is a 95% bootstrap confidence interval [@efron1979bootstrap] with 1,000 resamples, resampling images, or whole videos when images come from the same video [SeaDronesSee, flood test set; @field2007clustered].
- "**Significant**" means that the 95% confidence interval of the **difference** from a paired bootstrap does not contain 0 (Section 6.3.2).

Table 7.1 gives the main finding for each sub-question; every number in it is repeated from the table or section named in its last column.

**Table 7.1.** Summary of the results by sub-question (Table 1.2). Main model = fine-tuned on VisDrone and AFO (E2c); base model = YOLO26s pre-trained on COCO (E1); recall = operating recall at confidence 0.25, IoU 0.5.

| Code | Main finding | Evidence | Where |
|----|------------------------------------------|--------------|----------|
| RQ1a | The main model needs about 6–8 px on a person to keep a recall of about 0.5; at 4–6 px it finds 0.256 (base model 0.006). On the flood test set the highest recall below 8 px is 0.216. | Preliminary (SeaDronesSee); measured (flood) | Tables 7.2 and D.3 |
| RQ1b | Data matter most: fine-tuning on VisDrone raises AP50 below 8 px from 0.167 to 0.554; adding AFO recovers people in water (+0.421 on AFO test); adding C2A costs small people. Adding 1,000 real search-and-rescue images raises AP50 on held-out search-and-rescue images from 0.1619 to 0.3618 without significant loss elsewhere (candidate); generated small people (shrunken composites, pasting) do not help. | Measured; additions one seed | Tables 7.3, 7.4 and D.5; Section 7.1.7 |
| RQ1c | On medium-resolution images the P2 head adds only +0.012 AP50 below 8 px, against +0.388 from data; tiling does not beat the full image at 1280 on VisDrone. | Measured | Tables 7.3 and D.7; Section 7.1.3 |
| RQ1d | On 4K images, downscaling to 10 px by altitude beats tiling at original resolution: +0.296 AP50 and +0.205 recall, significant. | Preliminary | Table 7.5 |
| RQ1e | No separate effect of glare, blur or floating debris could be measured on 188 frames; the tags themselves agree only 0.649 and 0.595 between two labelling passes. On-screen text causes no false alarms on the Thai Nguyen video; brightening the frame does not help small people (CLAHE hurts). | Measured | Table D.8; Section 7.1.5 |
| RQ1f | On flood images the base model has the highest AP50 (0.269 versus 0.148; 0.286 versus 0.233 without the unlabelled frame), as on SeaDronesSee and unlike VisDrone; the main model has higher recall for small people. | Measured | Tables 7.2, 7.6 and D.4 |
| RQ1g | With tiling, the main model detects well at 6–45 px (0.156–1.172% of a 4K frame side) and not at all below 4 px or from 181 px; the base model is good at 45–256 px. From 362 px the main model splits a person into 10.706 extra boxes on average. | Preliminary | Tables D.9, D.10 and D.12 |
| RQ1h | Combining the two models at 45 px raises the main model's AP50 on the flood test set from 0.1482 to 0.1681 (significant), still below the base model (0.2688); test-time augmentation with an extra 1600 px pass reaches 0.177, at four inferences per frame; merging its passes by weighted NMS adds +0.0159 on VisDrone test-dev and +0.0221 on SeaDronesSee-MOT. | Measured (flood, one run); threshold chosen on SeaDronesSee | Table 7.7 |
| RQ2a | TensorRT FP16 is 1.833–3.028 times faster than PyTorch with almost no loss; INT8 loses 0.109 of the recall below 8 px at the same threshold; its own threshold, chosen on validation data, narrows this to 0.033. | Measured (T4, relative) | Tables 7.8 and D.13 |
| RQ2b | Two groups on the Pareto front: full image (39.90–44.58 frames per second at p95, recall 0.443–0.468) and altitude-based downscaling (11.58–11.98 frames per second, recall 0.554–0.580); FP16 with downscaling is selected. | Measured (T4, relative) | Table D.14 |
| RQ2c | Orin NX and Orin Nano Super process only 4 of 8 frames per second at 30–50 m and miss 0.067 at 30 m: weak devices fall short exactly when flying low. | Simulation; Jetson profiles are estimates | Table 7.9 |
| RQ3a | No single rate suits every altitude; computing the rate from altitude cuts the miss rate at 30 m from 0.567 (fixed rate) to 0.033, and at 120 m runs 71.7 frames in 60 s instead of 120 without misses. | Simulation | Tables 7.10 and D.15 |
| RQ3b | At 2 frames per second, grouping on ground coordinates alerts 12 of 19 people on sequence v21, ByteTrack 2; at 10 frames per second ByteTrack is nearly as good with far fewer false alerts. Fusing detections over frames does not raise recall: misses persist. | Preliminary (real video); simulation | Tables 7.11 and D.16 |
| RQ3c | The 1σ circle contains only 0.278 of the people; the 95% search area (radius 2.448σ) contains every person when GPS σ is up to 3 m, but only 0.763–0.833 at σ 5 m. | Simulation | Table 7.12 |
| RQ3d | With link probing no alert is lost; at packet loss 0.5 the maximum latency falls from 41.167 s to 8.333 s. | Simulation | Tables 7.13 and D.17 |
| RQ3e | Merging at the ground station with a 5 m radius turns 37 alerts into 19 incidents on v21 without dropping any alert. | Preliminary (real video) | Table 7.14 |

## 7.1 Research Question 1: Detecting Small People

### 7.1.1 How Small Can a Person Be Before Being Missed (RQ1a)

**Base model.** Table D.11 is the starting point: YOLO26s [@ultralytics2026yolo26] pre-trained on COCO [@lin2014coco], run on the full image at two input sizes, on VisDrone val [@zhu2022visdrone].

**Input size matters before anything else**: at 640 px more than half of the people are not detected at any threshold (maximum recall 0.467), as Table 1.1 predicts. **The base model sees small people but is not confident about them**: at 1280 px, maximum recall below 8 px is 0.401 but operating recall only 0.053, which motivates fine-tuning (Section 7.1.2). Lowering IoU from 0.5 to 0.3 raises AP below 8 px from 0.167 to 0.339: most "misses" of a few-pixel person are boxes a few pixels off, so every result below 8 px is also reported at IoU 0.3.

**Recall by pixels on the person.** 4K SeaDronesSee images were downscaled by factors 1, 2, 3, 4 and 6 and tiled so that one image pixel equals one network pixel; the number of pixels on the person is then the only variable (Figure 7.1; numbers in Table D.3).

![**Figure 7.1.** Operating recall by person size on downscaled SeaDronesSee. The horizontal axis is the short side of the person after downscaling; shaded bands are 95% confidence intervals from the bootstrap by video (`e6_sds_pilot.md`). **Preliminary.**](figures/fig7_1_recall_by_pixels.png){width=90%}

Below 4 px neither model detects anyone; at 4–6 px the base model finds almost no one (0.006) and the main model 0.256; to keep a recall of about 0.5 the main model needs about 6–8 px. **The main model drops sharply for large people**: from 45 px upwards it is worse than the base model (Sections 7.1.4 and 7.1.7). The intervals are wide (11 videos), and downscaling does not reproduce the noise and blur of a real camera. **Preliminary.**

**On the flood test set.** Table 7.2 is the main result of research question 1 on the target data: five models fixed in advance, each run once after the set was locked (188 frames, 509 people, Section 6.2.2), with bootstrap over the 9 sources. Figure 7.2 shows the operating recall.

**Table 7.2.** AP50 and operating recall on the flood test set. Confidence 0.25, IoU 0.5; the last column is AP50 for people below 8 px at IoU 0.3. In brackets: 95% CI.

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

![**Figure 7.2.** Operating recall by person size on the locked flood test set. Confidence 0.25, IoU 0.5; bars are 95% confidence intervals from the bootstrap by source (`flood.md`). The numbers are those of Table 7.2.](figures/fig7_2_flood_recall.png){width=90%}

The result **contradicts the prediction recorded before evaluation**: the base model has the highest AP50, 0.120 above the main model (difference interval −0.191 to −0.020, significant). Configurations were checked and found correct; the labels contain one error: frame `thainguyen_003120` shows a crowd with many clearly visible people but has no labels, and the fine-tuned models put 135–167 confident boxes on it (152 of the main model's 432 on the whole set). Under the locking rule the labels are not changed; a sensitivity analysis without this frame (Table D.4) narrows the gap to −0.053 (−0.166 to −0.001), still in favour of the base model. Three findings hold under both computations:

- **Fine-tuning trades precision for recall on small people.** The main model's operating recall is significantly higher than the base model's below 8 px (+0.125; at IoU 0.3 +0.307) and at 8–16 px (+0.107). The base model is more conservative (precision 0.615 versus 0.287) and significantly stronger above 32 px (AP50 −0.226, recall −0.300).
- **Below 8 px remains the limit:** the highest operating recall in this group is 0.216.
- **The P2 head does not differ from the main model** in any group; **tiling** raises operating recall (+0.051, significant) but not AP50, and has the lowest precision (0.209).

### 7.1.2 Which Training Data Help (RQ1b)

Three fine-tuning runs share the architecture and the 1280 input and differ only in data: VisDrone (E2), VisDrone plus AFO [@gasienica2021afo] (E2c), and VisDrone, AFO plus C2A (E2e).

**Table 7.3.** Base model (E1) and fine-tuned on VisDrone (E2). IoU 0.5, paired bootstrap (`visdrone_E2.md`).

| Set | Size group | Base model | Fine-tuned on VisDrone | Difference (95% CI) |
|---|---|---|---|---|
| VisDrone val | all | 0.497 | 0.758 | +0.261 (0.248 to 0.275) |
| | < 8 px | 0.167 | 0.554 | +0.388 (0.361 to 0.411) |
| | 8–16 px | 0.507 | 0.791 | +0.284 (0.266 to 0.303) |
| | > 32 px | 0.836 | 0.884 | +0.048 (0.024 to 0.077) |
| VisDrone test-dev | all | 0.269 | 0.513 | +0.244 (0.231 to 0.262) |
| | < 8 px | 0.086 | 0.247 | +0.161 (0.145 to 0.181) |

**Urban UAV images help small people strongly** (Table 7.3): on VisDrone val, AP50 below 8 px rises from 0.167 to 0.554, and the gain holds on test-dev, which was not used to select weights. Operating recall below 8 px rises from 0.053 to 0.480, at the price of lower precision (test-dev, below 8 px: 0.762 down to 0.573). **But urban images alone lose people in water** (Table 7.4): on AFO test and SeaDronesSee the VisDrone-only model is worse than even the base model.

**Table 7.4.** AP50 on data with water, IoU 0.5 (`afo_E1_E2.md`, `E2c.md`, `sds_det.md`).

| Set | Base model | Fine-tuned on VisDrone | Adding people in water |
|---|---|---|---|
| AFO test (514 images) | 0.147 | 0.103 | 0.568 |
| AFO test without images sharing a location with training (363 images) | 0.188 | 0.105 | 0.734 |
| SeaDronesSee (317 images, 11 videos) | 0.535 | 0.186 | 0.468 |

Adding AFO (E2c) recovers people in water (AFO test +0.421 over the base model, significant) and on SeaDronesSee, which is independent of training, it is clearly better than the VisDrone-only model (+0.281, significant) but not better than the base model (−0.067, −0.426 to +0.171). The cost on urban images is small (VisDrone val −0.011, test-dev −0.006). **E2c is selected as the main model.** **Adding C2A is a negative result** (Table D.5): it was meant to fix the weakness with large people, but small people became clearly worse on both VisDrone sets (test-dev below 8 px −0.040), while the gain on SeaDronesSee is not significant. C2A makes up 6,129 of 15,387 training images and contains only large people, so mixing data of another size range shifts the model away from small people.

**Answer to RQ1b.** Urban UAV images teach small people; images of people in water keep swimmers; disaster images with large people, mixed in directly, cost small people. On the flood test set, both fine-tuned models have lower AP50 than the base model but significantly higher recall for small people (Section 7.1.1). Limitations: one seed per configuration; 60 epochs for E2 and 55 for E2c and E2e because of Kaggle's 12-hour limit.

### 7.1.3 Tiling and the P2 Detection Head (RQ1c)

**Tiling.** On VisDrone, 640 px tiling with a full-image pass (SAHI, E4) is **not better** than the full image at 1280: AP50 0.460 versus 0.497, below 8 px 0.149 versus 0.167. Three quarters of the val images are only 1360 px wide, so 1280 px input already keeps almost native resolution; on 4K video the opposite holds, because the full image at 1280 means downscaling three times. The on-board pipeline uses its own batched tiler for TensorRT export (Section 4.3.2); against SAHI it is slightly better below 8 px (0.153 versus 0.149, significant) and worse above 32 px (−0.043) (Table D.6).

**P2 head.** Adding a stride-4 detection level (E3) gives a significant but very small gain below 8 px (+0.012 on VisDrone val, +0.013 on test-dev) and is worse above 32 px (val −0.029) (Table D.7). At IoU 0.3 the gain disappears: P2 makes boxes of small people tighter rather than finding more people. At 115.0 versus 93.9 GFLOPs, P2 is not worth it.

**Answer to RQ1c.** On medium-resolution images neither tiling nor P2 improves small people meaningfully; the gain from P2 (+0.012) is tiny next to the gain from data (+0.388, Table 7.3). Tiling matters for 4K images, and then only together with altitude-based downscaling (Section 7.1.4).

### 7.1.4 Altitude-Based Frame Downscaling (RQ1d)

The main model is weak above 45 px (Figure 7.1), and tiling a 4K frame taken at low altitude at original resolution feeds it exactly such people. Altitude-based downscaling (Section 4.4) estimates from altitude how many pixels a 0.5 m person covers and downscales the frame before tiling so that people come close to a target size, never upscaling. Table 7.5 tests it on 4K SeaDronesSee, the only set with both person labels and real altitude.

**Table 7.5.** Altitude-based downscaling on 4K SeaDronesSee. Main model and base model, IoU 0.5, bootstrap by video (`scale_by_altitude.md`, `scale_base_model.md`). **Preliminary.**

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

**Tiling at original resolution is the worst option** for the fine-tuned model (precision 0.065). **Downscaling to 10 px fixes most of this**: +0.296 AP50 (+0.061 to +0.412) and +0.205 recall (+0.118 to +0.318) over tiling at original resolution, both significant; against the full image, recall is significantly higher (+0.114) and AP50 higher but not significantly. **The base model gains nothing significant** from the same downscaling (+0.041 at 10 px, −0.114 to +0.325), and its best setting remains the full image: downscaling repairs a weakness of the fine-tuned model rather than improving detection in general, and the main model with downscaling cannot be distinguished from the base model on the full image (−0.005, −0.115 to +0.273). Two variants were tried and dropped: a full-image pass after downscaling (no gain, one more inference per frame) and upscaling when people are expected below 8 px (no significant gain, more than twice the tiles); separate confidence thresholds by box size did not help either.

Limitations: one set of 11 videos; the target sizes 10 and 20 px were chosen on this same set, so the result is an exploration; the field of view is assumed to be 82°; the flood videos have no altitude, so the method cannot be evaluated on flood images.

### 7.1.5 Flood-Specific Nuisances (RQ1e)

No image tag clearly lowers recall compared with the whole set (Table D.8): frames with glare, blur or floating debris even have a higher point recall than untagged frames, probably because they tend to be close-up scenes with larger people. The tags themselves are not reliable: on 37 frames labelled twice, glare and floating-debris tags agree only 0.649 and 0.595.

**On-screen text.** The 480p Thai Nguyen news video has the most false alarms per frame (7.621 for the main model) and carries a logo, a source line and, on 8 of its 29 frames, subtitles. Text regions were marked before any prediction was opened. **None** of the false alarms of the base model (22), the main model (221) or the main model with tiling (234) on this video lies on text, and treating text as ignore regions changes AP50 by at most 0.0001 (main model 0.1482 to 0.1483). About 95% of the main model's false alarms on the video fall in three frames: the unlabelled crowd (152 boxes), a frame with 69 labelled people (42) and `thainguyen_000144` (17), a crossroads with clearly visible but unlabelled people on motorbikes and on foot.

**Brightening dark regions.** Whole-frame enhancement was tested as preprocessing for the main model: local contrast equalisation [CLAHE; @zuiderveld1994clahe] at three clip limits and gamma brightening at 0.8 and 0.6. The variant was chosen on VisDrone and SeaDronesSee validation and then run once on the flood test set. CLAHE hurts, and hurts more the stronger it is: on VisDrone validation, operating recall below 8 px drops by 0.028, 0.061 and 0.085 at clip limits 1, 2 and 3, all significant. Gamma 0.8 was the only variant that kept overall AP50 on both validation sets, but it did not raise AP50 below 8 px. On the flood test set it changed no measure significantly at IoU 0.5, and lowered AP50 below 8 px at IoU 0.3 by 0.034. People in dark regions are harder on VisDrone (operating recall 0.573 against 0.693 for medium brightness), yet no enhancement raised their recall: CLAHE at clip limit 2 lowered it by 0.053. On the flood set, people in dark regions are not missed more often (0.237 against 0.213), so darkness is not the main cause of misses there.

**Answer to RQ1e.** On these 188 frames no separate effect of glare, blur or floating debris on recall could be measured, and on-screen text causes no false alarms; most false alarms of the worst video come from missing labels. Brightening or contrast enhancement of the whole frame does not recover missed small people and is not used.

### 7.1.6 From Urban and Maritime Images to Flood Scenes (RQ1f)

**Table 7.6.** Overall AP50 (IoU 0.5) of the same models on three sets (`E2c.md`, `E3.md`, `sds_det.md`, `flood.md`). The model with C2A was not run on the flood set, because the five models evaluated on it were fixed before the lock (Section 7.1.1).

| Model | VisDrone test-dev | SeaDronesSee | Flood set, locked | Flood set, without unlabelled frame |
|---|---|---|---|---|
| Base (E1) | 0.269 | 0.535 | 0.269 | 0.286 |
| Fine-tuned on VisDrone (E2) | 0.513 | 0.186 | 0.147 | 0.220 |
| Main model (E2c) | 0.507 | 0.468 | 0.148 | 0.233 |
| P2 head (E3) | 0.510 | 0.408 | 0.162 | 0.248 |

The flood set **agrees with SeaDronesSee, not with VisDrone, on which model is first** (Table 7.6): the base model leads on both, while on VisDrone it is far behind. An urban set, even one with many small people, does not predict which model is best for flood scenes: AP50 on urban images measures "small people on a street background", not false alarms on water, roofs and crowds. The prediction recorded before evaluation (the main model better on small people and not worse on people in water) holds for recall but not for AP50.

### 7.1.7 Size Ranges and Combining Two Models by Person Size (RQ1g, RQ1h)

This subsection asks between which sizes each model detects people well, poorly or not at all, and whether very large people are missed too (RQ1g), then uses the answer to combine the two models (RQ1h). It re-reads the tiled predictions behind Figure 7.1 person by person: a person is **found** when a box with confidence ≥ 0.25 matches at IoU ≥ 0.5, a **near miss** at IoU 0.3 to below 0.5, **partly detected** when a box lies at least 0.7 inside the person, and **missed** otherwise; boxes inside a person that match no one are **extra boxes**. Three levels were fixed before computing: **good** at recall ≥ 0.5, **poor** at 0.1 to below 0.5, **not detected** below 0.1 (Figure 7.3; full numbers in Tables D.9 and D.10). **Preliminary.**

![**Figure 7.3.** Detection level by person size at the network input, tiling (one image pixel = one network pixel), downscaled SeaDronesSee val. Top: operating recall of both models with 95% confidence intervals by video; the grey lines mark the level thresholds 0.5 and 0.1. Bottom: level of each size group for each model, fixed before computing; groups with fewer than 20 people are not classified (`size_threshold.md`). **Preliminary.**](figures/fig7_size_levels.png){width=100%}

With tiling, **the main model detects well at 6–45 px**, when the person's short side covers about 0.156–1.172% of a 4K frame side; it is poor at 4–6 px and 45–181 px and detects no one below 4 px or from 181 px. **The base model is the opposite**: good only at 45–256 px. A share of the frame is a usable threshold only when the whole frame is resized to the network, because every camera then reaches the network at 1280 px: the main model is good from a short side of about 0.625% of the frame's long side (8 px) and detects no one from 5% (64 px) (Table D.10).

**Very large people are missed, and badly so by the main model** (Table D.12): from 181 px it finds no one, mostly missing them entirely (0.911 at 181–256 px), and from 362 px it breaks a person into 10.706 extra boxes on average, each a false alarm on a real person. The base model also declines from 256 px when tiled, because a 640 px tile cannot hold the whole person. At the small end, most of the main model's misses are near misses (0.377 at 4–6 px): the box is in the right place but of the wrong size.

**Answer to RQ1g.** The main model should see people at 6–45 px; altitude-based downscaling to 10 px does exactly this (Section 7.1.4). Where altitude is unknown, as in the flood videos, large people remain its blind spot.

**Combining two models by person size.** The two models cross at about 45 px, so their boxes can be combined without retraining (Section 4.4.2): boxes of the main model below a threshold T at the network input and of the base model from T, removing duplicates across the two models. T was chosen on SeaDronesSee val from the size-group bounds by overall AP50 (Figure 7.4): **T = 45 px**, the crossing point of Figure 7.3. On that set the gain is in-sample and not significant (AP50 0.5551; +0.0198 over the base model, +0.0873 over the main model). T was then applied once to VisDrone test-dev and to the locked flood test set.

![**Figure 7.4.** Combining two models by person size. Top: boxes below T px at the network input come from the main model, boxes from T px from the base model. Bottom: overall AP50 on SeaDronesSee val for each candidate T; T = 0 is the base model alone and T = ∞ the main model alone (`size_ensemble.md`).](figures/fig7_size_ensemble.png){width=100%}

**Table 7.7.** Combination at T = 45 px versus each model on the locked flood test set, paired bootstrap by source (`size_ensemble.md`). Difference = combination − model.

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

On the flood test set the combination is **significantly better than the main model** (AP50 0.1482 to 0.1681), mainly above 32 px (+0.1048), with the groups below 32 px unchanged; it is the first change in the thesis that raises the main model's AP50 on flood images significantly. It **remains below the base model** (−0.1007): most flood people above 32 px in the frame are still below 45 px at the network input (1080p frames are shrunk by 0.667), and the main model's false alarms on small people are unchanged (precision 0.2986 against 0.6145). On VisDrone test-dev, where the main model learned the large people of the same dataset, the combination is slightly worse above 32 px (−0.0218, significant): it helps only when large people lie outside the main model's training domain.

**Test-time augmentation.** A cheaper way to give small people more pixels is to predict the same frame again at a larger input size and merge the boxes. Four variants were fixed in advance (horizontal flip, an extra pass at 1600 px, both, and the library's built-in augmentation) and chosen on VisDrone and SeaDronesSee validation, then run once on the flood test set. The extra pass at 1600 px does most of the work: flip plus 1600 px raises AP50 below 8 px on VisDrone validation by 0.040 and overall AP50 on SeaDronesSee by 0.018, both significant. The library's built-in augmentation, which shrinks the image, lowers AP50 below 8 px by 0.040. On the flood test set flip plus 1600 px raises the main model's AP50 from 0.148 to 0.177 (significant), more than the combination of two models (0.1681) but still below the base model (0.2688). Part of the higher recall at confidence 0.25 comes from extra boxes: at the precision of the single pass (threshold 0.36, chosen on VisDrone validation) recall on the flood set rises by only 0.026, not significantly. The cost is four inferences per frame: a median of 89.47 ms per image against 15.86 ms on the development machine. This is too slow for the UAV, where no configuration reaches 8 frames per second, but it suits a second look at alerted frames on the ground station (not implemented). The four passes were merged by NMS at IoU 0.7, the library default; merging them instead by weighted NMS at IoU 0.55, chosen on the same two validation sets before testing, raises AP50 further on VisDrone test-dev by 0.0159 (0.0095 below 8 px) and on SeaDronesSee-MOT by 0.0221, all significant (`box_merge.md`). The flood test set was not run again.

**Two cheaper or different combinations (not enabled).** Both were checked only on sets other than the locked flood test set.

- *Choosing one model per frame from the flight altitude* (`size_select_altitude.md`). This runs one inference per frame: the base model is used when the expected person size at the network input is at least 45 px. On SeaDronesSee-MOT with real telemetry, AP50 does not differ from the main model (−0.006) or from the two-model combination (−0.036). Only 0.150 of the frames are flown low enough to choose the base model.
- *Merging the union of both models' boxes* (`box_merge.md`). Three methods were compared on VisDrone and SeaDronesSee validation: NMS, weighted NMS and weighted boxes fusion [@solovyev2021wbf]. Weighted NMS at IoU 0.5 was chosen. On SeaDronesSee-MOT it beats the main model (AP50 +0.0973, significant) by trading precision for recall (recall at 0.25 +0.2182, precision 0.6435 to 0.4954), but it is not significantly better than the combination at 45 px (+0.067). On VisDrone test-dev it is slightly worse than that combination (−0.0061, significant). Weighted boxes fusion was the weakest on crowded VisDrone validation, mostly below 8 px.

**Training on smaller people in water (not adopted).** People in water in the AFO training set reach the network at 14.7 to 35.7 px, so the main model has almost never seen a small person in water, which is the flood case. Following Scale Match [@yu2020scalematch], 1,000 frames were composed of 2 × 2 and 3 × 3 shrunken AFO training images (people at 5.2 to 14.7 px at the input), and the main model was fine-tuned further with them, against a control branch with the same schedule and seed; the decision rule was written down before training and the locked flood set was not used. The model learned small swimmers on frames built the same way (AP50 below 8 px on composed AFO test frames from 0.0489 to 0.3636), but this did not carry over to real small people: on SeaDronesSee validation in the final configuration AP50 changed by −0.0165 (not significant), and on the AFO test set it fell by 0.0162 (significant). The branch fails its rule and was not adopted (one seed, preliminary). Shrunken composites apparently differ from genuinely small people in blur, noise and background.

**Pasting small people onto flood backgrounds (not adopted).** No public dataset has small people in flood scenes, so people cut from the VisDrone and AFO training sets were pasted onto real flood frames that the author had checked to contain nobody: two to six people per frame at 6 to 24 px at the input, with an elliptical mask and Gaussian or Poisson blending chosen at random [@kisantal2019augsmall; @dwibedi2017cutpaste]. The main model was fine-tuned further on 1,000 such frames (138 backgrounds), against the same control branch, with the rule written down before training and without the locked flood set. On test composites built the same way on 156 held-out backgrounds, AP50 rose from 0.1236 to 0.5926; because the test composites share the pasting method, this may partly reflect the pasting itself rather than small people. The real flood frames tell the opposite story: on the same 156 held-out frames without people, boxes per frame at the operating threshold rose from 0.083 to 0.288 (significant), and on VisDrone test-dev below 8 px AP50 fell by 0.0142 against the main model (significant). The branch fails its rule and was not adopted (one seed, preliminary).

**Adding public search-and-rescue images (candidate).** The two failures above used generated small people. The third attempt added real ones: 1,000 drone images from two public search-and-rescue datasets, 500 from HERIDAL [@bozicstulic2019heridal], in the copy repackaged by @pyrro2021air with duplicates between its splits removed, and 500 visual images from WiSARD [@broyles2022wisard]. Only images whose median person reaches the network at 32 px or less were drawn, spread evenly over flights, so that large people would not dominate as they did with C2A. The main model was fine-tuned further against the same control branch, with the rule written before training. On held-out search-and-rescue images (flights and the authors' test split not used for training) AP50 rose from 0.1619 to 0.3618 (significant), and the branch passed every other condition: boxes per frame on the 156 held-out flood frames without people went from 0.083 to 0.167, not significant, with the interval touching zero; SeaDronesSee validation in the final configuration changed by +0.0405 and VisDrone test-dev below 8 px by +0.0005, neither significant, and neither was significantly lower than the main model; AFO test rose by 0.0178. It is a candidate rather than a replacement: one seed, a gain measured mostly on images like those added, and no new flood set to test it on flood scenes (`sar_data.md`).

**Answer to RQ1h.** Combining at 45 px repairs part of the main model's weakness with large people on flood images without loss on small people, but does not reach the base model's AP50; it costs a second inference per frame (not measured). Limitations: levels and T come from one maritime set of 11 videos with people made smaller by downscaling; the two models' confidence scales are not calibrated against each other; one seed per model. Off the flood set, test-time augmentation gains further when its four passes are merged by weighted NMS instead of NMS. Table 7.15 lists every technique tried. Of three ways to add small people to training, only real search-and-rescue images passed their rule; the two that generated small people taught the model traces of the generation, and pasting onto flood frames raised false alarms on flood frames without people.

## 7.2 Research Question 2: Speed on the Edge Device

Research question 2 is measured on a Kaggle Tesla T4 GPU with TensorRT, because no Jetson was available (Section 6.4.2). T4 numbers show the **relative ranking** of configurations and **which stage takes the most time**, not Jetson speed.

### 7.2.1 Model Compression and the Best Configuration (RQ2a, RQ2b)

Nine configurations were measured: the main model in PyTorch, TensorRT FP16 and TensorRT INT8, each on the full image at 1280, with tiling at original resolution, and with tiling after downscaling to an expected 10 px. Speed is that of **the whole on-board pipeline** on 100 frames of a 4K SeaDronesSee video with real telemetry (Table 7.8); accuracy is scored on SeaDronesSee val and VisDrone test-dev.

**Table 7.8.** Whole-pipeline speed on 4K frames, Tesla T4 (`rq2_t4.md`). Relative comparison only.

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

**FP16 loses almost nothing**: 1.833–3.028 times faster than PyTorch at p95, with no significant difference on SeaDronesSee and an AP50 drop of 0.005 on VisDrone. **INT8 compresses confidence downwards**: AP50 below 8 px drops only 0.018, but at the 0.25 threshold chosen for the uncompressed model, operating recall below 8 px falls from 0.217 to 0.108 (Table D.13), for little extra speed. A separate threshold for INT8 recovers most of this. It was chosen on SeaDronesSee validation by a rule fixed in advance: the lowest threshold at which INT8 precision is no lower than PyTorch precision at 0.25. The rule gives 0.15, and gives the same value when re-chosen on either half of the VisDrone test-dev videos. On VisDrone test-dev, at 0.15 the gap in operating recall below 8 px shrinks from −0.109 to −0.033, with no significant change in precision. No threshold closes the gap completely: lowering it to 0.11–0.12 matches PyTorch recall, but precision then drops by 0.038–0.077, because quantisation lowers the precision–recall curve itself. **Downscaling by altitude is both more accurate and faster than tiling at original resolution** (6 instead of 32 tiles; AP50 0.534 versus 0.234 in FP16), and moves the bottleneck to resizing the 4K frame on the CPU (46.28 ms, more than the 30.56 ms of inference). Resizing on the GPU cut this stage from 21.34 ms to 5.39 ms on the development machine (preliminary, relative only). Two ways of saving computation were dropped: YOLO26's NMS-free head (lower recall, not faster) and reusing unchanged tiles when hovering (recall drops by up to 0.238).

![**Figure 7.5.** Operating recall versus whole-pipeline speed on the T4. Measured on SeaDronesSee val (`rq2_t4.md`). Shape: inference engine; colour: frame preparation; outlined points form the Pareto front. Speeds are for relative comparison only.](figures/fig7_3_pareto.png){width=90%}

**Answer to RQ2a and RQ2b.** FP16 is the compression level to use. The Pareto front (Figure 7.5; Table D.14) has two groups: full image (39.90–44.58 frames per second at p95, operating recall 0.443–0.468) and altitude-based downscaling (11.58–11.98 frames per second, recall 0.554–0.580). The selected configuration is **FP16 with altitude-based downscaling**: the highest recall on the front and above the 8 frames per second needed in Section 7.3.1 on the T4. Its recall is optimistic, because the 10 px target was chosen on the same set.

### 7.2.2 Weak Devices (RQ2c)

Without a Jetson, the **device timing simulation** (Section 4.8) runs the pipeline on the development machine but stays busy according to a device profile calibrated from the T4 measurements and published Jetson-to-T4 ratios, dropping frames that arrive while busy. **Every number here is an estimate.**

**Table 7.9.** Weak devices on the same flight as Table 7.10. Downscaling to 10 px, the pipeline requesting 8 frames per second (`rq2_t4.md`). **Simulation; Jetson profiles are estimates.**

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

**Answer to RQ2c.** By estimate, the Orin NX and Orin Nano Super process only 4 of 8 frames per second at 30–50 m and miss 0.067 at 30 m; at 100 m 2 frames per second are enough for every device. Weak devices fall short exactly when flying low, and there the latency is dominated by downscaling the 4K frame, not by inference, so GPU resizing or lower-resolution video helps more than further compression.

## 7.3 Research Question 3: Reporting Correctly to the Ground Station

Most results for research question 3 come from **simulation**: a simulated flight with telemetry, people at known positions, and a simulated detector whose recall follows the curve of Figure 7.1; numbers are means of 3 seeds. Frames are independent in the simulation, while real errors are correlated over time, so the simulation is optimistic for configurations that rely on many views. The real data are three SeaDronesSee sequences with telemetry.

### 7.3.1 How Many Frames per Second Are Enough (RQ3a)

Flying higher makes people smaller but keeps them in view longer. At 2 frames per second, the main model misses no one from 80 m to 200 m but misses 0.567 at 30 m, where a person stays in only a few frames yet must be seen 3 times; the base model is unusable at high altitude (Figure 7.6; Table D.15). The zeros at high altitude rest on independent frames and a maritime recall curve, so they do not show that such altitudes are safe.

![**Figure 7.6.** Miss rate by altitude in simulation. Share of people who never receive an alert, at 2 processed frames per second with the detector's recall taken from the person-size curves of the base and main models (Table D.15); points are means over 3 seeds and bars ±1 standard deviation, cut at 0 and 1. The main model misses no one from 80 m upwards; flying low is its weak point.](figures/fig7_4_altitude.png){width=100%}

**Altitude-dependent rate.** Instead of a fixed rate, the rate is computed so that each person is seen a set number of times: views × speed / footprint length, clamped to a ceiling (Table 7.10).

**Table 7.10.** Miss rate / frames run through the detector in 60 s (`rq3_adaptive.md`). **Simulation.**

| Altitude | Fixed 2 frames/s | Fixed 8 frames/s | 12 views, ceiling 8 |
|---|---|---|---|
| 30 m | 0.567 / 120 | 0.000 / 480 | 0.033 / 279.7 |
| 50 m | 0.067 / 120 | 0.000 / 480 | 0.000 / 169.3 |
| 80 m | 0.000 / 120 | 0.000 / 480 | 0.000 / 106.7 |
| 120 m | 0.000 / 120 | 0.000 / 480 | 0.000 / 71.7 |

The altitude-dependent rate **moves frames from where they are wasted to where they are needed**: at 30 m it almost removes misses (0.033 versus 0.567), at 120 m it runs 71.7 frames instead of 120 without misses. Six views are too few for a per-frame recall of about 0.5. The miss rate at low altitude depends strongly on the assumed person size: with a 1.0 m person, flying at 30 m misses 0.867, and downscaling to 10 px reduces this to 0.400.

**Answer to RQ3a.** No single rate suits every altitude; about 2 frames per second is enough from 80 m upwards in this simulation but not at 30 m. Computing the rate from telemetry reduces misses when flying low and computation when flying high; on weak devices the rate ceiling cuts this benefit (Section 7.2.2).

### 7.3.2 Grouping on Ground Coordinates or Tracking in the Image (RQ3b)

Confirmation alerts after a person has been seen N = 3 times. **Grouping on ground coordinates** (geo: projecting boxes with telemetry and grouping within 3 m and 5 s) is compared with **tracking in the image** (ByteTrack [@zhang2022bytetrack], with or without camera motion compensation from telemetry) on three real SeaDronesSee-MOT sequences (Table 7.11). **Preliminary.**

**Table 7.11.** Confirmation on real video, main model, 2 frames per second (`sds_mot_confirm.md`). **Preliminary.**

| Sequence | Confirmation | People alerted / eligible | Alerts | False | Duplicate | Time to alert (s, median) |
|---|---|---|---|---|---|---|
| v21, 40 m, 34 people | geo | 12 / 19 | 37 | 13 | 12 | 2.00 |
| | ByteTrack | 2 / 19 | 2 | 0 | 0 | 25.25 |
| | ByteTrack with motion compensation | 2 / 19 | 4 | 0 | 2 | 21.00 |
| v5, 122–140 m, 6 people | geo | 6 / 6 | 9 | 3 | 0 | 1.00 |
| | ByteTrack | 6 / 6 | 11 | 0 | 5 | 1.50 |
| v13, 91 m, 2 people | geo | 2 / 2 | 4 | 0 | 2 | 3.00 |
| | ByteTrack | 1 / 2 | 2 | 0 | 1 | 1.00 |

On the crowded sequence v21, geo confirms 12 of 19 people and ByteTrack only 2. **The low frame rate explains most of this**: at 2 frames per second the median IoU between boxes of the same person in consecutive processed frames is 0.46 (v21), 0.53 (v5) and 0.05 (v13), against 0.93, 0.94 and 0.84 at 30 frames per second, so ByteTrack starts a new track in almost every frame (v21: 314 matches, 299 distinct IDs). At 10 frames per second ByteTrack works again: it alerts 12 of 26 people and geo 13, but geo raises 44 false alerts out of 78 against 2 out of 39 (Figure 7.7). The advantage of geo is specific to low rates.

![**Figure 7.7.** Alerts on the real sequence v21, by kind. Each bar splits the alerts of one run into the first alert of each eligible person, duplicate alerts for a person already alerted, and false alerts that match no labelled person (IoU 0.3 or centre inside the box). A person is eligible when labelled in at least 3 processed frames, so the number of eligible people rises from 19 to 26 at 10 frames per second. Main model, N = 3, ByteTrack with track creation threshold 0.1 (Table 7.11).](figures/fig7_5_confirmation.png){width=100%}

The price of geo is **duplicate and false alerts**: one person is split into several clusters when GPS drifts, and fixed objects become alerts. Appendix D (Figure D.2) shows the first 12 alerts an operator receives on v21, in time order, without selection.

**A second look at the ground station does not remove false alerts safely.** The ground station receives a 256 × 256 crop with every alert. Re-running a stock detector on that crop (base model, input 640, threshold 0.25, all fixed before the run) on the 128 geo alerts of the three real sequences removes 51 of the 60 false alerts, but also 26 of the 68 correct ones, and the number of people alerted falls from 33 to 23; the losses are on the two high-altitude sequences and at 10 frames per second, while on v21 at 2 frames per second all 12 people stay alerted. The main model on the enlarged crops removes 65 of the 68 correct alerts. The rule required no person to be lost, so the check is not enabled (preliminary: three sequences, alerts not independent).

**Telemetry-based motion compensation is not enough** for ByteTrack: the error of the shift equals the difference in GPS noise between two frames, so with GPS that jumps quickly it misses most people (correlation time 5 s, σ 1 m: 1.000), while geo misses at most 0.033 in every cell (Table D.16). A tilt-aware projection was also implemented but is not enabled by default, because on real video it improves only 0.515 of the tracks.

**Fusing detections over consecutive frames.** A denser frame rate was also tried at the detection stage: the main model ran at 10 frames per second on all 23 SeaDronesSee-MOT sequences, and each frame received the boxes of the previous k processed frames, grouped by centre distance and rescored by their mean confidence over the window. Using only past frames keeps this usable in real time. The window (k = 2) and the operating threshold were chosen on the 12 training sequences and evaluated on the 11 validation sequences. AP50 rose by 0.026, not significantly, and at the precision of the single-frame detector operating recall fell by 0.030, significantly. The reason is that misses persist: of the 2,251 times a labelled person was missed at confidence 0.25, the same person had been detected in the previous processed frame only 0.162 of the time (0.263 within two frames), so there is little for fusion to fill in. These sequences contain almost no people below 16 px, so the result says nothing about very small people. **Preliminary.**

**Answer to RQ3b.** When only a few frames per second are processed, grouping on ground coordinates alerts at least as many people as image tracking on the three real sequences and misses fewer in simulation with GPS noise, at the price of more false alerts. Limitation: three sequences with the UAV almost hovering; a fast-moving UAV is covered only by simulation.

### 7.3.3 Alert Position Error (RQ3c)

Each alert carries the person's coordinates and a 1σ error radius from the error-propagation model (Chapter 4, Table 4.1).

**Table 7.12.** Position error at each person's first alert, GPS noise only (`rq3_geoerr.md`). **Simulation.**

| Altitude | GPS σ | Median error (m) | Inside 1σ radius | Inside 95% area | Missed |
|---|---|---|---|---|---|
| 50 m | 0 m | 0.250 | 1.000 | 1.000 | 0.000 |
| 50 m | 1 m | 1.282 | 1.000 | 1.000 | 0.000 |
| 50 m | 3 m | 3.956 | 0.278 | 1.000 | 0.033 |
| 50 m | 5 m | 6.591 | 0.181 | 0.833 | 0.100 |
| 100 m | 3 m | 4.275 | 0.274 | 1.000 | 0.033 |
| 100 m | 5 m | 7.362 | 0.241 | 0.763 | 0.033 |

**GPS is the main source of error**: the median error follows GPS σ and barely changes with altitude (Table 7.12). **The 1σ circle is too narrow to search with**: at GPS σ 3 m only 0.278 of the people lie inside it, so the map draws the **95% search area** (radius 2.448σ), which contains every person up to σ 3 m but only 0.763–0.833 at σ 5 m. Taking σ from the accuracy the receiver reports keeps the area correct when GPS degrades mid-flight. A 5° compass bias splits people at high altitude (5.333 false splits per scenario at 100 m); on-board self-calibration from the GPS course reduces this to 0.333 when flying straight (simulation).

### 7.3.4 Link Outages and Alert Latency (RQ3d)

Alerts are written to disk before sending and resent with a doubling wait of up to 30 s; **link probing** tries the oldest pending position packet after 2 s without sending and, if it goes through, sends everything pending (Section 4.7).

**Table 7.13.** Alert latency to the ground station (`rq3_network.md`). **Simulation.**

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

**With probing no alert is lost**, even with half the packets lost and a 30 s outage (Table 7.13). Probing removes the long waits of the doubling back-off (packet loss 0.5: maximum latency 41.167 s down to 8.333 s) at almost no extra data; the remaining delay is the outage itself. Burst losses at the same average rate delay alerts more, but probing still loses none (Table D.17).

### 7.3.5 Merging Alerts into Incidents (RQ3e)

Dropping duplicate alerts on the edge device loses people (v21: 10 instead of 12 alerted), so every alert is sent and the ground station attaches it to the nearest incident within a merging radius (Table 7.14).

**Table 7.14.** Merging geo alerts into incidents at the ground station, by merging radius (`alert_memory.md`).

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

A 5 m radius is the default: no person is split or mixed on the two sparse sequences, and v21 goes from 37 alerts to 19 incidents without dropping any alert. On v21 no radius removes both splits and mixes, because swimmers are closer together than the drift of their positions. Estimating the number of people per incident from clusters seen recently helped in simulation but was worse on v21 (correct count 0.792 down to 0.583), because GPS drift splits one person into several clusters: an example of the simulation ignoring exactly the phenomenon that decides the result. The radius was chosen on the same three sequences.

## 7.4 Cross-Cutting Argument: Flight Data Help All Three Stages

The results of the three questions share one mechanism: **using telemetry the UAV already has (altitude, GPS, heading) in place of a fixed assumption**.

- **Detection (RQ1d):** altitude tells how many pixels a person will cover, so the frame can be downscaled to the size the model handles best; on 4K SeaDronesSee this raises the main model's AP50 with tiling from 0.235 to 0.531 (Table 7.5).
- **Speed (RQ2):** the same downscaling cuts the tiles of a 4K frame at about 40 m from 32 to 6 and the median time in FP16 from 120.57 ms to 77.34 ms (Table 7.8), and altitude and speed set the rate needed (Table 7.10).
- **Confirmation (RQ3b):** GPS and heading link sightings on the ground without boxes overlapping between frames, confirming people at 2 frames per second where the image tracker breaks (Table 7.11).

The system also depends on its telemetry: GPS worse than assumed makes the 95% area insufficient, a compass bias causes false splits, and where telemetry is absent, as in the flood test set, altitude-based downscaling cannot be applied.

## 7.5 Error Analysis

This section breaks the locked flood results down further, re-reading the stored predictions without re-running anything or choosing parameters on the flood set (`flood_by_video.md`).

**By video** (Table D.18): every video has many missed people; the main model does best on hue (0.471) and worst on washington (0.094), the video with the largest people, where the base model finds clearly more (0.321). One source holds 241 of the 509 people, and four videos have five people or fewer.

**Pixels the network sees.** With the full-image pass the network does not see the person at its frame size: a 1080p frame is shrunk by 0.667 and a 480p frame enlarged by 1.499. Measured in network pixels, the main model's recall rises steadily from 0.026 at 4–6 px to 0.379 at 23–32 px, while in frame pixels the curve goes up and down (Figure 7.8). At the same frame size, the enlarged 480p people are found more than twice as often; at the same network size, the two resolutions agree (Table D.20).

![**Figure 7.8.** Operating recall of the main model on the flood test set by person size, measured in the original frame and as seen by the network (after the rescaling of the full-image pass), with the controlled SeaDronesSee curve of Figure 7.1 for comparison. Size groups with fewer than 10 people are left out; the band is the 95% confidence interval of the network-pixel curve from the bootstrap by source.](figures/fig7_8_network_px.png){width=90%}

So on flood images the main model is not usable below 8 px at the network input and works best at 11–32 px, with recall 0.319–0.379; the flood curve lies about a quarter below the SeaDronesSee curve at every size. Most missed people are smaller than 16 px: the main model misses 105 of the 115 people below 8 px. Above 32 px, occluded and partly submerged people are where it fails most (1 of 15 and 1 of 14 found).

**A flight rule.** The thresholds translate into a maximum flight altitude with the pipeline's own formula (Table D.21). With the full-image pass at 1280, a 4K, a 1080p and a 720p camera put the person at the same size in front of the network: **the better camera is wasted**; only tiling turns resolution into altitude, at the cost of more tiles.

**A flight band over obstacles.** Obstacles set how low the UAV may fly. Combining the good ranges of Section 7.1.7 with obstacle heights (spun concrete distribution poles of 14 m, the length from which the Vietnamese standard requires jointed poles [@tcvn5846_1994], double-circuit 500 kV towers of up to 66 m, a Californian figure [@cpuc_transmission], detached houses of 25 m, the height up to which the Vietnamese standard for detached houses applies its fire-safety rules [@tcvn13967_2024], trees of 15 m, the upper bound of medium trees in a Mekong Delta provincial regulation [@bentre2015trees], and an assumed 10 m safety margin) and a ceiling of 120 m (the limit of the European open category [@eu2019_947], not confirmed as the Vietnamese limit) gives a band of altitudes for each configuration (Figure 7.9; Table D.19). For the system's configuration (4K, tiling, downscaling by altitude, main model) the band is **24.0–120.0 m over distribution lines, 25.0–120.0 m over trees, 35.0–120.0 m over houses and 76.0–120.0 m near 500 kV lines** for a 0.5 m person, limited by the ceiling, not by the model. The full-image pass **cannot clear a 500 kV line** (a 0.5 m person is large enough only up to 52.8 m), and tiling without downscaling has a lower bound set by the model itself (28.2 m on 4K). This is a calculation, not a flight test: the good range was measured on the sea, the 500 kV height is foreign, the house height is a regulatory bound rather than a typical height, and large trees can exceed 15 m.

![**Figure 7.9.** Flight band of the main model for a 0.5 m person, by camera and processing. Bars: altitudes at which the person is in the main model's good range at the network input (with downscaling by altitude, never too large); solid lines: obstacle heights; dashed lines: obstacle plus an assumed 10 m margin; grey: above the 120 m ceiling. A calculation from measured ranges, not checked on a real flight (`flight_band.md`).](figures/fig7_flight_band.png){width=100%}

**Illustrative frames.** The flood frames are not reproduced, because the videos remain the copyright of their owners. Figure 7.10 applies the three fixed selection rules (Section 5.5) to SeaDronesSee val, whose images may be reproduced, comparing the base model on the full image with the selected configuration of research question 2. The largest single source of false alarms found on the flood set is the labels: two frames of the Thai Nguyen video contain clearly visible but unlabelled people (Sections 7.1.1 and 7.1.5).

![**Figure 7.10.** The base model and the selected configuration on three SeaDronesSee val frames chosen by fixed rules. (a) Typical frame (recall of the main model closest to its overall recall): both find 4 of 7 people; the base model adds one false alarm next to the boat. (b) Frame with the most people below 16 px (no val frame has more than one): both find 2 of 4; the base model adds 2 false alarms. (c) Frame where the main model misses the most people: neither model matches any of the 6 labelled people, even at IoU 0.3. The main model's 6 boxes lie on the swimmers, while every label appears shifted to the left of its swimmer by a similar distance; the frame looks like a label misalignment rather than a detector failure, but this was not verified against the original annotations. Green: found; red: labelled person without a matching box; yellow: box without a matching label.](figures/fig7_9_qualitative.png){width=100%}

## 7.6 System Demonstration

This section measures nothing new; it shows the components running together: a simulated flight over a synthetic flood scene (Section 4.8), real SeaDronesSee video with real telemetry, two UAVs reporting to one station, and a sandbox to re-run flights with other altitude, GPS, network and device settings. Figure 7.11 shows the dispatch screen during a scan; a map with the ground-truth overlay and the screen during a link outage are in Appendix D.

![**Figure 7.11.** Dispatch screen during a scan. It shows the scanned area, camera footprint, incidents with their 95% search areas, and the incident list ranked by priority with the reason for each score. Captured from the defence demonstration script (simulated flight over a synthetic flood scene, outage from 60 s to 90 s of flight time); the interface is in Vietnamese for local operators.](figures/fig7_9_dispatch_scan.png){width=100%}

## 7.7 Comparison with Prior Work

The numbers of this chapter cannot be set side by side with published numbers (datasets, splits, metrics and hardware differ), so the comparison is about direction.

- **Tiling.** SAHI raises AP on VisDrone and xView [@akyon2022sahi]; here tiling on VisDrone is not better than the full image at 1280, because most VisDrone images are barely larger than 1280 px. On 4K frames tiling matters, together with downscaling.
- **Resizing by altitude.** @messmer2022adaptive and @ahmed2025altitude report gains from resizing by altitude; on SeaDronesSee the thesis finds the same direction for the main model and adds a condition: the base model shows no significant gain, so the benefit depends on the size range the detector was trained for, in line with TinyPerson [@yu2020scalematch]. The thesis also measures that range directly (Section 7.1.7).
- **Association in world coordinates.** @wang2025middtd find that world coordinates reduce identity switches at 30 frames per second; the thesis agrees in direction and shows that the gain depends on the processing rate.
- **Disaster training data.** @nihal2024c2a report that C2A helps on disaster scenes; here, mixing it in made small people worse, a warning about mixing data of a different size range rather than a contradiction. A survey of small object detection also finds that copy-paste augmentation gives inconsistent gains that transfer poorly [@cheng2023sodsurvey], and C2A people are pasted.
- **Pasting and real small people.** @kisantal2019augsmall report that pasting copies of small objects raises their AP on COCO; here pasting small people onto flood frames raised AP50 only on composites made the same way and raised false alarms on real flood frames (0.083 to 0.288 boxes per frame), whereas real search-and-rescue images [@bozicstulic2019heridal; @broyles2022wisard] raised AP50 on held-out search-and-rescue images without a significant rise in flood false alarms. The direction agrees with the survey above: generated examples transfer poorly.
- **IoU on tiny objects.** @xu2022nwd find IoU very sensitive to small location errors on tiny objects and replace it in label assignment for anchor-based detectors; the thesis sees the same effect in evaluation (AP below 8 px rises from 0.167 at IoU 0.5 to 0.339 at IoU 0.3, and most misses at 4–6 px are near misses) and reports IoU 0.3 alongside, without changing training. @cheng2023sodsurvey argue that strict IoU thresholds are too demanding for very small objects when finding them and their rough position is what matters, which is the situation of rescue and the reason Research question 3 counts alerted people.
- **One size range per model.** SNIP shows that detectors suffer when objects reach the network at a size they were not trained for, that objects made too large are misclassified, and that dropping large objects from training loses appearance variety; at inference it keeps, at each image scale, only the boxes inside a valid size range and merges them [@singh2018snip]. Combining detectors trained for different size ranges is an established family of methods [@cheng2023sodsurvey]. The measured size ranges (Section 7.1.7) agree, and combining two models by person size applies the same inference rule with two ready-made models at one scale instead of one retrained model on an image pyramid; altitude-based downscaling uses flight data to choose the scale.
- **Losing large people after fine-tuning.** Fine-tuning on new data alone erodes what a network could do before, more so when the new task differs from the old one, and lowering the learning rate is not enough to prevent it [@li2018lwf]; the main model, fine-tuned on mostly small people, loses the large people the base model finds. That study is on image classification, so it supports the phenomenon rather than a remedy for detectors. Combining the two models repairs part of this without retraining.
- **Model choice across domains.** Detector performance drops on visually distinct, label-scarce domains, and among the families of unsupervised adaptation no single one is consistently best, most being tested only on two-stage detectors [@oza2024udasurvey]; the flood set is such a domain, and the model that is best on urban images is not best there (Section 7.1.6). Adapting with unlabelled flood video is therefore future work with an uncertain gain.
- **Missing labels.** Unlabelled objects are a known problem for detection, mostly studied for training: they lower confidence scores more than ranking [@wu2019softsampling], and one-stage detectors such as YOLO are less robust to them than two-stage ones [@zhang2020brl]; tiny-object benchmarks have been relabelled for missing and misplaced boxes [@xu2022nwd]. The unlabelled crowd frame of the flood set (Section 7.1.1) shows the same problem at evaluation time, where it makes AP look lower than it is.
- **Where to tile.** ClusDet reports that uniform tiling of aerial images multiplies the number of images to process, raises AP for small objects but lowers it for large ones because cut objects produce false alarms, and detects only in clustered regions after estimating their scale [@yang2019clusdet]. Uniform tiling here likewise raises recall but has the lowest precision on the flood set, and downscaling by altitude is a telemetry-based form of the same scale normalisation. Restricting detection to clusters would risk missing isolated people, who matter most in rescue.
- **Frame rate and tracking.** On pedestrian benchmarks resampled to low frame rates, recent trackers lose accuracy sharply; ByteTrack, the strongest at the normal rate, degrades because motion cues become unreliable and boxes of the same person no longer overlap between frames [@feng2024framot]. The thesis measures the same failure at the 2 frames per second of an edge device on UAV video (Section 7.3.2). @feng2024framot repair it with a learned, frame-rate-aware association that relies more on appearance; the thesis uses geometry instead, grouping detections on the ground with telemetry, which needs no tracking data for training but depends on GPS quality.
- **INT8 and confidence.** In a UAV maritime rescue system, INT8 TensorRT kept mAP almost unchanged but moved the F1-optimal confidence threshold down, so the authors chose a threshold per precision and calibrated INT8 on images matching the flight conditions [@ngo2026drowning]; vendor documentation reports missed detections and lower confidence after INT8 for YOLO models [@amd_vitisai_quant], and a bachelor's thesis finds post-training INT8 hurts objects below 12 px more than AP overall [@johannsen2026int8]. The thesis measures the same pattern by person size at a fixed threshold (Section 7.2.1): AP below 8 px barely changes while operating recall halves. As in that study, a separate threshold chosen on validation data recovers most of the operating recall but not all of it; calibration on water images is still untested.
- **The difficulty itself.** Surveys name the small size of people and of objects in general as a main difficulty [@zhang_sarsurvey; @martinez2025maritime; @cheng2023sodsurvey]; the thesis puts numbers on it: good detection at 6–45 px at the network input for the main model, nothing reliable below about 6–8 px.

## 7.8 Requirements Verification

Every functional and non-functional requirement of Chapter 3 was checked against tests and the results of this chapter (Tables D.22 and D.23). Of the 23 requirements, 17 are met (one only in simulation), three are implemented but not evaluated with rescue workers, two are partly met and one, throughput on the target device, could not be verified without a Jetson. The unmet parts are the limitations of Section 8.3: no edge device, no evaluation with users, and the lower size limit of detection.

Table 7.15 brings together every technique tried to find more small people beyond the main model, where it would run and what it gave; each number is repeated from the section named in the first column. Three of the twelve help: combining the two models, test-time augmentation with its passes merged by weighted NMS, both on the ground station, and adding real search-and-rescue images to training, a candidate. The rest do not, and two of them make false alarms worse.

**Table 7.15.** Techniques tried for small people beyond the main model. Gains are differences in AP50 at IoU 0.5 unless stated; "significant" = 95% paired bootstrap interval excludes zero. The locked flood test set was run once per technique, only for the three rows that name it.

| Technique (section) | Runs on | Checked on | Result | Decision |
|---|---|---|---|---|
| P2 detection head (7.1.3) | UAV | VisDrone | +0.012 below 8 px, against +0.388 from data | Not used |
| Brightening, CLAHE or gamma (7.1.5) | UAV | VisDrone val; flood set | CLAHE: recall below 8 px down by up to 0.085; gamma 0.8: no significant change on the flood set | Not used |
| Combining two models at 45 px (7.1.7) | Ground station | Flood set | 0.1482 to 0.1681, significant; base model 0.2688 | Optional |
| Test-time augmentation, flip and 1600 px (7.1.7) | Ground station | Flood set | 0.148 to 0.177, significant; 89.47 against 15.86 ms per image | Optional |
| Merging its passes by weighted NMS 0.55 (7.1.7) | Ground station | VisDrone test-dev; SeaDronesSee-MOT | +0.0159 and +0.0221, significant | With augmentation |
| One model per frame by altitude (7.1.7) | UAV | SeaDronesSee-MOT | −0.006 against the main model, not significant | Not used |
| Union of both models' boxes, weighted NMS (7.1.7) | Ground station | SeaDronesSee-MOT; VisDrone test-dev | +0.067 against the combination, not significant; −0.0061, significant | Not used |
| Fusing detections over frames (7.3.2) | UAV | SeaDronesSee-MOT | recall at equal precision −0.030; only 0.162 of misses detected in the previous frame | Not used |
| Smaller swimmers by shrunken composites (7.1.7) | Training | SeaDronesSee val | −0.0165 against the control branch, not significant | Not used |
| Small people pasted onto flood frames (7.1.7) | Training | 156 flood frames without people | false alarms 0.083 to 0.288 boxes per frame, significant | Not used |
| Real search-and-rescue images (7.1.7) | Training | Held-out search-and-rescue images | 0.1619 to 0.3618, significant; flood false alarms not significantly higher | Candidate (one seed) |
| Second look at alert crops (7.3.2) | Ground station | Alerts on SeaDronesSee-MOT | removes 51 of 60 false alerts but 26 of 68 correct ones | Not used |

## Chapter Summary

- **Research question 1.** Training data matter most for small people; P2 and tiling on medium-resolution images help very little. On the flood test set fine-tuning raises recall for small people but not AP50, and the base model keeps the highest AP50, as on SeaDronesSee and unlike VisDrone. The size that matters is the size at the network input: the main model detects well at 6–45 px and fails on very large people, the base model is good only from 45 px; altitude-based downscaling keeps people in the main model's range, and combining the two models at 45 px raises the main model's flood AP50 significantly but not to the base model's level. Real search-and-rescue images are a candidate addition to the training data; generated small people are not. On-screen text causes no false alarms. With the full-image pass a better camera brings no gain; the system's configuration can fly at 24.0–120.0 m over distribution lines.
- **Research question 2.** On the T4, TensorRT FP16 is 1.833–3.028 times faster than PyTorch with almost no loss; INT8 compresses confidence and halves operating recall below 8 px at the same threshold; a separate threshold of 0.15, chosen on validation data, recovers most but not all of it. FP16 with altitude-based downscaling is selected; its slowest stage is resizing the 4K frame, and by estimate weak devices fall short exactly when flying low.
- **Research question 3.** At 2 frames per second, grouping on ground coordinates alerts more people than image tracking, with more false alerts; at 10 frames per second ByteTrack is nearly as good with far fewer. An altitude-dependent rate reduces misses low and computation high; the 95% search area holds when GPS is as assumed; link probing loses no alert; merging at the station removes duplicates without dropping alerts.
- **Requirements.** 17 of 23 are met; the rest need a Jetson, users or smaller detectable people (Section 7.8).
