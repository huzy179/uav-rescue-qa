# Chapter 7. Results and Discussion

> **Draft note (remove in the final document).** English version of `docs/luan_van/chuong5.md`, after the flood test set was locked and evaluated. Every number is copied from `docs/results/` (each table names its source file), which in turn copies from CSV files in `runs/`. Results labelled **Preliminary** or **Simulation** keep that label. Halved for length: the per-sub-question summary table, the former Appendix D and most supporting figures were removed without changing any number; methods moved to Chapter 4 (Section 4.4). Flood frames are not reproduced (decision #12).

This chapter reports the results for the three research questions. **AP50** is average precision at IoU 0.5; **operating recall** is the share of people detected at confidence 0.25; **significant** means that the 95% paired bootstrap interval of a difference excludes 0 (Section 6.3). The **main model** is YOLO26s fine-tuned on VisDrone and AFO (E2c), the **base model** YOLO26s pre-trained on COCO (E1).

## 7.1 Research Question 1: Detecting Small People

### 7.1.1 How Small Can a Person Be, and the Flood Test Set (RQ1a, RQ1f)

**Recall by pixels on the person.** 4K SeaDronesSee images were downscaled by factors 1 to 6 and tiled so that one image pixel equals one network pixel; the pixels on the person are then the only variable (Figure 7.1).

![**Figure 7.1.** Operating recall by person size on downscaled SeaDronesSee. The horizontal axis is the short side of the person after downscaling; shaded bands are 95% confidence intervals from the bootstrap by video (`e6_sds_pilot.md`). **Preliminary.**](figures/fig7_1_recall_by_pixels.png){width=70%}

Below 4 px neither model detects anyone; at 4–6 px the base model finds almost no one (0.006) and the main model 0.256; to keep a recall of about 0.5 the main model needs about 6–8 px. **The main model drops sharply for large people**: from 45 px upwards it is worse than the base model (Section 7.1.3). Lowering IoU from 0.5 to 0.3 raises the base model's AP below 8 px on VisDrone val from 0.167 to 0.339: most "misses" of a few-pixel person are boxes a few pixels off.

**On the flood test set.** Table 7.1 is the main result on the target data: five models fixed in advance, each run once after the set was locked (188 frames, 509 people), with bootstrap over the 9 sources.

**Table 7.1.** AP50 and operating recall on the flood test set. Confidence 0.25, IoU 0.5; the last column is AP50 below 8 px at IoU 0.3. In brackets: 95% CI (`flood.md`).

| Model, metric | All | < 8 px | 8–16 px | 16–32 px | > 32 px | < 8 px, IoU 0.3 |
|-------------------|-----------|-----------|-----------|-----------|-----------|-----------|
| Base (E1), AP50 | 0.269 (0.183–0.411) | 0.123 (0.015–0.258) | 0.124 (0.092–0.182) | 0.332 (0.182–0.585) | 0.661 (0.515–0.911) | 0.298 (0.070–0.414) |
| Base, recall | 0.216 (0.164–0.332) | 0.057 (0.000–0.085) | 0.098 (0.067–0.159) | 0.279 (0.147–0.522) | 0.588 (0.429–0.781) |  |
| Fine-tuned on VisDrone (E2), AP50 | 0.147 (0.062–0.313) | 0.068 (0.012–0.150) | 0.073 (0.049–0.253) | 0.249 (0.063–0.530) | 0.402 (0.225–0.681) | 0.228 (0.076–0.313) |
| Fine-tuned on VisDrone, recall | 0.283 (0.207–0.440) | 0.216 (0.043–0.667) | 0.229 (0.123–0.437) | 0.375 (0.209–0.625) | 0.338 (0.151–0.691) |  |
| Main model (E2c), AP50 | 0.148 (0.070–0.334) | 0.083 (0.043–0.319) | 0.082 (0.061–0.202) | 0.233 (0.060–0.532) | 0.434 (0.282–0.687) | 0.308 (0.131–0.468) |
| Main model, recall | 0.244 (0.186–0.364) | 0.182 (0.054–0.591) | 0.205 (0.117–0.356) | 0.316 (0.194–0.625) | 0.287 (0.128–0.571) |  |
| P2 head (E3), AP50 | 0.162 (0.079–0.332) | 0.097 (0.024–0.181) | 0.094 (0.071–0.251) | 0.227 (0.042–0.482) | 0.468 (0.324–0.735) | 0.279 (0.093–0.383) |
| P2 head, recall | 0.240 (0.173–0.345) | 0.171 (0.014–0.429) | 0.220 (0.133–0.374) | 0.287 (0.163–0.472) | 0.287 (0.096–0.611) |  |
| Main model + tiling (E4tiled), AP50 | 0.161 (0.058–0.315) | 0.048 (0.015–0.302) | 0.098 (0.066–0.239) | 0.251 (0.049–0.449) | 0.376 (0.218–0.620) | 0.237 (0.080–0.521) |
| Main model + tiling, recall | 0.295 (0.227–0.445) | 0.171 (0.056–0.706) | 0.263 (0.145–0.491) | 0.404 (0.200–0.583) | 0.325 (0.175–0.611) |  |
| People | 509 | 88 | 205 | 136 | 80 | 88 |

The result **contradicts the prediction recorded before evaluation**: the base model has the highest AP50, 0.120 above the main model (difference interval −0.191 to −0.020, significant). One labelling error contributes: frame `thainguyen_003120` shows a crowd of clearly visible people without labels, and the fine-tuned models put 135–167 confident boxes on it. Under the locking rule the labels are not changed; without this frame the gap narrows to −0.053 (−0.166 to −0.001), still in favour of the base model. Three findings hold either way:

- **Fine-tuning trades precision for recall on small people.** The main model's operating recall is significantly higher than the base model's below 8 px (+0.125; at IoU 0.3 +0.307) and at 8–16 px (+0.107); the base model is more conservative (precision 0.615 versus 0.287) and stronger above 32 px.
- **Below 8 px remains the limit**: the highest operating recall in this group is 0.216.
- **The P2 head does not differ from the main model** in any group; tiling raises operating recall (+0.051, significant) but not AP50.

**From urban and maritime images to flood scenes.** Table 7.2 shows why the prediction failed: the flood set **agrees with SeaDronesSee, not with VisDrone**, on which model is first. An urban set, even one with many small people, measures "small people on a street background", not false alarms on water, roofs and crowds.

**Table 7.2.** Overall AP50 (IoU 0.5) of the same models on three sets (`E2c.md`, `E3.md`, `sds_det.md`, `flood.md`).

| Model | VisDrone test-dev | SeaDronesSee | Flood set, locked | Flood set, without unlabelled frame |
|-----------------------|---------------|---------------------|--------------|--------------------------|
| Base (E1) | 0.269 | 0.535 | 0.269 | 0.286 |
| Fine-tuned on VisDrone (E2) | 0.513 | 0.186 | 0.147 | 0.220 |
| Main model (E2c) | 0.507 | 0.468 | 0.148 | 0.233 |
| P2 head (E3) | 0.510 | 0.408 | 0.162 | 0.248 |

### 7.1.2 Which Training Data Help (RQ1b)

**Table 7.3.** Base model (E1) and fine-tuned on VisDrone (E2). IoU 0.5, paired bootstrap (`visdrone_E2.md`).

| Set | Size group | Base model | Fine-tuned on VisDrone | Difference (95% CI) |
|---------------|--------------|-----------|-------------------|-----------------------------------------|
| VisDrone val | all | 0.497 | 0.758 | +0.261 (0.248 to 0.275) |
| | < 8 px | 0.167 | 0.554 | +0.388 (0.361 to 0.411) |
| | > 32 px | 0.836 | 0.884 | +0.048 (0.024 to 0.077) |
| VisDrone test-dev | all | 0.269 | 0.513 | +0.244 (0.231 to 0.262) |
| | < 8 px | 0.086 | 0.247 | +0.161 (0.145 to 0.181) |

**Urban UAV images teach small people** (Table 7.3): on VisDrone val, AP50 below 8 px rises from 0.167 to 0.554, and the gain holds on test-dev, not used to select weights. **But urban images alone lose people in water**: on AFO test the VisDrone-only model reaches 0.103 AP50 against 0.147 for the base model, and on SeaDronesSee 0.186 against 0.535 (`afo_E1_E2.md`, `sds_det.md`). **Adding AFO** (the main model) recovers people in water (AFO test 0.568, +0.421 over the base model, significant) at a small cost on urban images (VisDrone val −0.011, test-dev −0.006). **Adding C2A is a negative result** (`E2e.md`): its large pasted people made small people worse on both VisDrone sets (test-dev below 8 px −0.040). Data of another size range shift the model away from small people. Two more seeds of the main model vary little on VisDrone (AP50 range across three seeds 0.0027 on val and 0.0041 on test-dev, `seeds.md`), so the differences above are not seed noise; the other configurations have one seed.

### 7.1.3 Size Ranges and Altitude-Based Downscaling (RQ1c, RQ1d, RQ1g)

**Size ranges.** The tiled predictions behind Figure 7.1 were re-read person by person, with three levels fixed before computing: **good** at recall ≥ 0.5, **poor** at 0.1 to below 0.5, **not detected** below 0.1 (Figure 7.2). With tiling, **the main model detects well at 6–45 px** at the network input, when the person's short side covers about 0.156–1.172% of a 4K frame side, and detects no one below 4 px or from 181 px; **the base model is the opposite**, good only at 45–256 px. Very large people are missed badly by the main model: from 181 px it finds no one, and from 362 px it breaks a person into 10.706 extra boxes on average. At the small end most misses are near misses (0.377 at 4–6 px): the box is in the right place but of the wrong size. **Preliminary.**

![**Figure 7.2.** Detection level by person size at the network input, tiling, downscaled SeaDronesSee val. Top: operating recall of both models with 95% confidence intervals by video. Bottom: level of each size group, fixed before computing (`size_threshold.md`). **Preliminary.**](figures/fig7_size_levels.png){width=80%}

**Tiling on medium-resolution images.** On VisDrone, 640 px tiling with SAHI is **not better** than the full image at 1280 (AP50 0.460 versus 0.497), because most VisDrone images are barely wider than 1280 px; on 4K frames the opposite holds. The thesis's batched tiler is slightly better than SAHI below 8 px (0.153 versus 0.149, significant).

**Altitude-based downscaling.** Tiling a low-altitude 4K frame at native resolution feeds the main model exactly the large people it misses. Table 7.4 tests downscaling on 4K SeaDronesSee, the only set with both person labels and real altitude.

**Table 7.4.** Altitude-based downscaling on 4K SeaDronesSee. IoU 0.5, bootstrap by video (`scale_by_altitude.md`, `scale_base_model.md`, `seeds.md`). Single rows are seed 0; the last two rows are means over seeds 0, 1 and 2, with the range of the three seeds in place of a confidence interval. **Preliminary.**

| Setting | AP50 | 95% CI | Operating recall | Operating precision |
|------------------------------------|-----------|--------------------|-----------------|-----------------|
| Base model, full image 1280 | 0.535 | 0.362–0.616 | 0.481 | 0.660 |
| Base model, tiling, downscaled to 10 px | 0.382 | 0.292–0.533 | 0.285 | 0.681 |
| Main model, full image 1280 | 0.468 | 0.151–0.554 | 0.465 | 0.640 |
| Main model, tiling at original resolution | 0.235 | 0.083–0.551 | 0.374 | 0.065 |
| Main model, tiling, downscaled to 20 px | 0.523 | 0.337–0.660 | 0.510 | 0.690 |
| Main model, tiling, downscaled to 10 px | 0.531 | 0.451–0.684 | 0.579 | 0.656 |
| Main model, tiling at original resolution, 3 seeds | 0.2334 | 0.2295–0.2363 (seeds) | 0.3934 | 0.04 |
| Main model, tiling, downscaled to 10 px, 3 seeds | 0.4631 | 0.4255–0.5307 (seeds) | 0.5573 | 0.5978 |

**Tiling at original resolution is the worst option** for the main model (precision 0.065). **Downscaling to 10 px fixes most of this**: +0.296 AP50 and +0.205 recall over tiling at original resolution, both significant; against the full image, recall is significantly higher (+0.114). **The base model gains nothing significant** from the same downscaling: it repairs a weakness of the fine-tuned model rather than improving detection in general, as the size ranges predict. Limitations: one set of 11 videos, on which the target sizes were also chosen; the flood videos have no altitude, so the method cannot be evaluated on them.

**Three seeds of the main model** (`seeds.md`). Seed 0, used everywhere else, is the best of three on SeaDronesSee: with downscaling to 10 px, AP50 is 0.5307, 0.4331 and 0.4255 (mean 0.4631), and seed 1 is significantly below seed 0. Tiling at original resolution hardly changes (0.2295–0.2363). Downscaling beats tiling at original resolution in all three seeds (+0.2962, +0.2036, +0.1892), but **at IoU 0.5 the gain is significant only for seed 0**. At IoU 0.3 the three seeds are alike (0.8151, 0.8362, 0.8217) and the gain over tiling at original resolution is significant in all three (+0.4973, +0.4902, +0.4834). The spread between seeds is therefore mostly how tightly the box fits a small swimmer, not whether the swimmer is found; for rescue, finding matters more, but the IoU 0.5 figure of 0.531 should be read as the upper end of the seed range.

### 7.1.4 Techniques Tried for Small People (RQ1c, RQ1e, RQ1h)

Table 7.5 brings together the twelve techniques of Sections 4.3.2 and 4.4, where each would run and what it gave. **Three help**: combining the two models, test-time augmentation with its passes merged by weighted NMS, both on the ground station, and adding real search-and-rescue images to training, a candidate. The rest do not, and two make false alarms worse.

**Table 7.5.** Techniques tried for small people beyond the main model. Gains are differences in AP50 at IoU 0.5 unless stated; "significant" = 95% paired bootstrap interval excludes zero. The locked flood test set was run once per technique, only for the three rows that name it.

| Technique | Runs on | Checked on | Result | Decision |
|---------------------|------------|-----------------|-----------------------------------|------------|
| P2 detection head | UAV | VisDrone | +0.012 below 8 px, against +0.388 from data | Not used |
| Brightening, CLAHE or gamma | UAV | VisDrone val; flood set | CLAHE: recall below 8 px down by up to 0.085; gamma 0.8: no significant change on the flood set | Not used |
| Combining two models at 45 px | Ground station | Flood set | 0.1482 to 0.1681, significant; base model 0.2688 | Optional |
| Test-time augmentation, flip and 1600 px | Ground station | Flood set | 0.148 to 0.177, significant; 89.47 against 15.86 ms per image | Optional |
| Merging its passes by weighted NMS 0.55 | Ground station | VisDrone test-dev; SeaDronesSee-MOT | +0.0159 and +0.0221, significant | With augmentation |
| One model per frame by altitude | UAV | SeaDronesSee-MOT | −0.006 against the main model, not significant | Not used |
| Union of both models' boxes, weighted NMS | Ground station | SeaDronesSee-MOT; VisDrone test-dev | +0.067 against the combination, not significant; −0.0061, significant | Not used |
| Fusing detections over frames | UAV | SeaDronesSee-MOT | recall at equal precision −0.030; only 0.162 of misses detected in the previous frame | Not used |
| Smaller swimmers by shrunken composites | Training | SeaDronesSee val | −0.0165 against the control branch, not significant | Not used |
| Small people pasted onto flood frames | Training | 156 flood frames without people | false alarms 0.083 to 0.288 boxes per frame, significant | Not used |
| Real search-and-rescue images | Training | Held-out search-and-rescue images | 0.1619 to 0.3618, significant; flood false alarms not significantly higher | Candidate (one seed) |
| Second look at alert crops | Ground station | Alerts on SeaDronesSee-MOT | removes 51 of 60 false alerts but 26 of 68 correct ones | Not used |

**Combining two models by person size.** The two models cross at about 45 px (Figure 7.2), and T = 45 px was also the best threshold on SeaDronesSee val, where the gain is in-sample and not significant (AP50 0.5551). Applied once to the flood set (Table 7.6), the combination is **significantly better than the main model**, mainly above 32 px (+0.1048), with small people unchanged; it is the first change that raises the main model's flood AP50 significantly. It **remains below the base model** (−0.1007), because most flood people are still below 45 px at the network input and the main model's false alarms on small people remain (precision 0.2986 against 0.6145). On VisDrone test-dev, where the main model learned large people of the same dataset, the combination is slightly worse above 32 px (−0.0218): it helps only when large people lie outside the main model's training domain.

**Table 7.6.** Combination at T = 45 px on the locked flood test set, paired bootstrap by source (`size_ensemble.md`). Difference = combination − model.

| Compared with | Size group | Metric | Model | Combination | Difference (95% CI) |
|---------------|--------------|------------|------------|--------------------|---------------------------|
| Main model | all | AP50 | 0.1482 | 0.1681 | +0.0199 (0.0038 to 0.0756) |
| Main model | > 32 px | AP50 | 0.4343 | 0.5391 | +0.1048 (0.0108 to 0.281) |
| Base model | all | AP50 | 0.2688 | 0.1681 | −0.1007 (−0.1437 to −0.0087) |
| Base model | < 8 px | recall | 0.0568 | 0.1818 | +0.125 (0.0426 to 0.5909) |

**Test-time augmentation.** The extra pass at 1600 px does most of the work: flip plus 1600 px raises AP50 below 8 px on VisDrone validation by 0.040 and overall AP50 on SeaDronesSee by 0.018, both significant, while the library's built-in augmentation, which shrinks the image, lowers AP50 below 8 px by 0.040. On the flood set flip plus 1600 px raises the main model's AP50 from 0.148 to 0.177 (significant), more than the combination of two models but still below the base model. Part of the gain at confidence 0.25 comes from extra boxes: at the precision of the single pass, flood recall rises by only 0.026, not significantly. Merging the four passes by weighted NMS instead of NMS adds a further +0.0159 on VisDrone test-dev and +0.0221 on SeaDronesSee-MOT, significant; the flood set was not run again. At four inferences per frame (a median of 89.47 ms against 15.86 ms on the development machine) it is too slow for the UAV but suits a second look on the ground station.

**Other inference-time techniques.** Choosing one model per frame from altitude does not differ from the main model (−0.006); only 0.150 of the frames are flown low enough to choose the base model. Merging the union of both models' boxes beats the main model on SeaDronesSee-MOT by trading precision for recall, but is not better than the combination at 45 px. **Brightening does not help** (RQ1e): CLAHE lowers operating recall below 8 px on VisDrone validation by 0.028, 0.061 and 0.085 at clip limits 1, 2 and 3; gamma 0.8 kept overall AP50 but changed no flood measure significantly at IoU 0.5. People in dark regions of the flood set are not missed more often (0.237 against 0.213), so darkness is not the main cause of misses there.

**Changing the network or the training data.** The **P2 head** gives a significant but very small gain below 8 px (+0.012 on VisDrone val, +0.013 on test-dev), disappears at IoU 0.3 and costs 115.0 versus 93.9 GFLOPs. Of three ways to add small people to training, each against a control branch with the same schedule and seed:

- **Shrunken composites** taught the model small swimmers on frames built the same way (AP50 below 8 px on composed AFO test frames from 0.0489 to 0.3636) but not real small people (SeaDronesSee −0.0165, AFO test −0.0162, significant).
- **Pasting onto flood frames** raised AP50 on composites built the same way from 0.1236 to 0.5926, but on real flood frames without people boxes per frame rose from 0.083 to 0.288 (significant), and VisDrone test-dev below 8 px fell by 0.0142.
- **Real search-and-rescue images** raised AP50 on held-out search-and-rescue images from 0.1619 to 0.3618 (significant) and passed every other condition: flood false alarms 0.083 to 0.167, not significant; SeaDronesSee +0.0405 and VisDrone test-dev below 8 px +0.0005, neither significant; AFO test +0.0178. It is a candidate rather than a replacement: one seed, and no new flood set to test it on (`sar_data.md`).

Generated small people taught the model traces of the generation; real small people transferred.

**Several frames and a second look.** Fusing detections over the previous frames raised AP50 by 0.026, not significantly, and lowered recall at equal precision by 0.030, significantly, because **misses persist**: of 2,251 misses at confidence 0.25, the same person had been detected in the previous processed frame only 0.162 of the time. Re-running the base model on alert crops at the ground station removed 51 of 60 false alerts but also 26 of 68 correct ones, and the rule required no person to be lost.

**Answer to RQ1c, RQ1e and RQ1h.** Changing the network (P2) or the pixels (brightening) does not find more small people; data, the size at the network input and more inference at a larger size do. On the flood set two techniques raise the main model's AP50 significantly (combination 0.1681, augmentation 0.177), neither reaching the base model, and real search-and-rescue images are the only training addition that passed.

### 7.1.5 Flood-Specific Nuisances (RQ1e)

No image tag clearly lowers recall: frames with glare, blur or floating debris even have a higher point recall than untagged frames, probably because they tend to be close-up scenes, and the tags themselves agree only 0.649 and 0.595 between two labelling passes. **On-screen text** causes no false alarms: on the 480p Thai Nguyen news video, with a logo and subtitles, none of the false alarms of the base model (22), the main model (221) or the main model with tiling (234) lies on text, and treating text as ignore regions changes AP50 by at most 0.0001. About 95% of the main model's false alarms on that video fall in three frames, two of them with clearly visible but unlabelled people.

## 7.2 Research Question 2: Speed on the Edge Device

Research question 2 is measured on a Kaggle Tesla T4 with TensorRT, because no Jetson was available; T4 numbers show the **relative ranking** of configurations and **which stage takes the most time**, not Jetson speed. Nine configurations were measured on the whole pipeline, on 100 frames of a 4K SeaDronesSee video with real telemetry (Table 7.7).

**Table 7.7.** Whole-pipeline speed on 4K frames, Tesla T4 (`rq2_t4.md`). Relative comparison only.

| Configuration | Tiles | Frame downscaling p50 (ms) | Inference p50 (ms) | Total p50 (ms) | Frames per second at p95 |
|--------------------------|-----------|--------------------|-----------------|------------|--------------|
| PyTorch, full image | 1 | 0.00 | 54.37 | 54.71 | 18.01 |
| FP16, full image | 1 | 0.00 | 23.72 | 24.06 | 39.90 |
| INT8, full image | 1 | 0.00 | 20.11 | 20.37 | 44.58 |
| PyTorch, tiling at original resolution | 32 | 0.05 | 385.50 | 386.06 | 2.48 |
| FP16, tiling at original resolution | 32 | 0.05 | 120.10 | 120.57 | 7.50 |
| INT8, tiling at original resolution | 32 | 0.05 | 105.98 | 106.58 | 9.04 |
| PyTorch, downscaled to 10 px | 6 | 46.35 | 90.97 | 138.49 | 6.32 |
| FP16, downscaled to 10 px | 6 | 46.28 | 30.56 | 77.34 | 11.58 |
| INT8, downscaled to 10 px | 6 | 45.74 | 25.84 | 72.10 | 11.98 |

**FP16 loses almost nothing**: 1.833–3.028 times faster than PyTorch at p95, with no significant difference on SeaDronesSee and an AP50 drop of 0.005 on VisDrone. **INT8 compresses confidence downwards**: AP50 below 8 px drops only 0.018, but at the 0.25 threshold operating recall below 8 px falls from 0.217 to 0.108. A separate INT8 threshold of 0.15, chosen on SeaDronesSee validation by a rule fixed in advance, shrinks the gap on VisDrone test-dev from −0.109 to −0.033 without a significant change in precision; no threshold closes it completely. **Downscaling by altitude is both more accurate and faster than tiling at original resolution** (6 instead of 32 tiles; AP50 0.534 versus 0.234 in FP16), and moves the bottleneck to resizing the 4K frame on the CPU (46.28 ms, more than the 30.56 ms of inference). Resizing on the GPU cut this stage from 21.34 ms to 5.39 ms on the development machine (preliminary).

![**Figure 7.3.** Operating recall versus whole-pipeline speed on the T4, SeaDronesSee val (`rq2_t4.md`). Shape: inference engine; colour: frame preparation; outlined points form the Pareto front. Speeds are for relative comparison only.](figures/fig7_3_pareto.png){width=70%}

**Answer to RQ2a and RQ2b.** FP16 is the compression level to use. The Pareto front (Figure 7.3) has two groups: full image (39.90–44.58 frames per second at p95, operating recall 0.443–0.468) and altitude-based downscaling (11.58–11.98 frames per second, recall 0.554–0.580). **FP16 with altitude-based downscaling** is selected; its recall is optimistic, because the 10 px target was chosen on the same set.

**Weak devices (RQ2c).** The device timing simulation charges each frame the time of a Jetson profile (Table 4.2). **Every number below is an estimate.**

**Table 7.8.** Weak devices, downscaling to 10 px, the pipeline requesting 8 frames per second (`rq2_t4.md`). **Simulation; Jetson profiles are estimates.**

| Altitude | Device | Latency per frame, median (ms) | Frames processed in 60 s | Miss rate |
|---------------|---------------------|--------------------------------|---------------------|-----------|
| 30 m | T4 (measured profile) | 54.283 | 480 | 0.000 |
| 30 m | AGX Orin | 83.659 | 480 | 0.000 |
| 30 m | Orin NX | 131.878 | 240 | 0.067 |
| 30 m | Orin Nano Super | 145.935 | 240 | 0.067 |
| 100 m | Orin Nano Super | 367.915 | 160 | 0.000 |

By estimate, the Orin NX and Orin Nano Super process only 4 of 8 frames per second at 30–50 m and miss 0.067 at 30 m; at 100 m 2 frames per second are enough for every device. **Weak devices fall short exactly when flying low**, where latency is dominated by downscaling the 4K frame, so GPU resizing helps more than further compression.

## 7.3 Research Question 3: Reporting Correctly to the Ground Station

Most results here come from **simulation** with a detector whose recall follows Figure 7.1, as means of 3 seeds; frames are independent in simulation, so it is optimistic for configurations relying on many views. The real data are three SeaDronesSee-MOT sequences with telemetry.

### 7.3.1 How Many Frames per Second Are Enough (RQ3a)

Flying higher makes people smaller but keeps them in view longer. At 2 frames per second the main model misses no one from 80 m upwards but misses 0.567 at 30 m, where a person stays in only a few frames. The **altitude-dependent rate** (Section 4.5) moves frames from where they are wasted to where they are needed (Table 7.9).

**Table 7.9.** Miss rate / frames run through the detector in 60 s (`rq3_adaptive.md`). **Simulation.**

| Altitude | Fixed 2 frames/s | Fixed 8 frames/s | 12 views, ceiling 8 |
|---------------|---------------------|---------------------|-------------------------------------------|
| 30 m | 0.567 / 120 | 0.000 / 480 | 0.033 / 279.7 |
| 50 m | 0.067 / 120 | 0.000 / 480 | 0.000 / 169.3 |
| 80 m | 0.000 / 120 | 0.000 / 480 | 0.000 / 106.7 |
| 120 m | 0.000 / 120 | 0.000 / 480 | 0.000 / 71.7 |

At 30 m the adaptive rate almost removes misses (0.033 versus 0.567); at 120 m it runs 71.7 frames instead of 120 without misses. The zeros at high altitude rest on independent frames and a maritime recall curve, so they do not show that such altitudes are safe.

### 7.3.2 Grouping on Ground Coordinates or Tracking in the Image (RQ3b)

**Table 7.10.** Confirmation on real video, main model, 2 frames per second (`sds_mot_confirm.md`). **Preliminary.**

| Sequence | Confirmation | People alerted / eligible | Alerts | False | Duplicate | Time to alert (s, median) |
|--------------|--------------------|--------------|------------|----------|----------------|-------------|
| v21, 40 m, 34 people | geo | 12 / 19 | 37 | 13 | 12 | 2.00 |
| | ByteTrack | 2 / 19 | 2 | 0 | 0 | 25.25 |
| v5, 122–140 m, 6 people | geo | 6 / 6 | 9 | 3 | 0 | 1.00 |
| | ByteTrack | 6 / 6 | 11 | 0 | 5 | 1.50 |
| v13, 91 m, 2 people | geo | 2 / 2 | 4 | 0 | 2 | 3.00 |
| | ByteTrack | 1 / 2 | 2 | 0 | 1 | 1.00 |

On the crowded sequence v21, grouping on ground coordinates (geo) confirms 12 of 19 people and ByteTrack only 2. **The low frame rate explains this**: at 2 frames per second the median IoU between boxes of the same person in consecutive processed frames is 0.46 on v21, against 0.93 at 30 frames per second, so ByteTrack starts a new track in almost every frame (314 matches, 299 distinct IDs). At 10 frames per second ByteTrack works again: it alerts 12 of 26 people and geo 13, but geo raises 44 false alerts out of 78 against 2 out of 39. Telemetry-based motion compensation does not rescue ByteTrack: with GPS that jumps quickly it misses most people in simulation, while geo misses at most 0.033.

**Answer to RQ3b.** At low processing rates, grouping on ground coordinates alerts at least as many people as image tracking, at the price of more false and duplicate alerts; its advantage is specific to low rates. Limitation: three sequences with the UAV almost hovering.

### 7.3.3 Position Error and Link Outages (RQ3c, RQ3d)

**Table 7.11.** Position error at each person's first alert, GPS noise only, 50 m (`rq3_geoerr.md`). **Simulation.**

| GPS σ | Median error (m) | Inside 1σ radius | Inside 95% area |
|--------|---------------------------------|---------------------------------|--------------------------|
| 1 m | 1.282 | 1.000 | 1.000 |
| 3 m | 3.956 | 0.278 | 1.000 |
| 5 m | 6.591 | 0.181 | 0.833 |

**GPS is the main source of error**, and **the 1σ circle is too narrow to search with**: at GPS σ 3 m only 0.278 of the people lie inside it, while the **95% search area** contains every person up to σ 3 m but only 0.833 at σ 5 m (0.763 at 100 m). A 5° compass bias splits people at high altitude (5.333 false splits per scenario at 100 m); self-calibration from the GPS course reduces this to 0.333.

**Table 7.12.** Alert latency to the ground station (`rq3_network.md`). **Simulation.**

| Packet loss | Outage | Probing | Median latency (s) | Maximum latency (s) | Alerts lost |
|------------|--------------|--------------|----------------------|--------------------------|------------|
| 0.5 | none | no | 0.250 | 41.167 | 0.000 |
| 0.5 | none | yes | 1.167 | 8.333 | 0.000 |
| 0.5 | 20–35 s | no | 3.000 | 48.000 | 0.033 |
| 0.5 | 20–35 s | yes | 3.417 | 17.333 | 0.000 |

**With link probing no alert is lost**, even with half the packets lost and a 30 s outage; probing removes the long waits of the back-off (packet loss 0.5: maximum latency 41.167 s down to 8.333 s), and the remaining delay is the outage itself.

### 7.3.4 Merging Alerts into Incidents (RQ3e)

Dropping duplicate alerts on board loses people (v21: 10 instead of 12 alerted), so every alert is sent and the ground station merges them (`alert_memory.md`). With a 5 m radius, v21 goes from 37 alerts to 19 incidents without dropping any alert, and no person is split or mixed on the two sparse sequences; on v21 no radius removes both splits and mixes, because swimmers are closer together than the drift of their positions. Estimating the number of people per incident helped in simulation but was worse on v21 (correct count 0.792 down to 0.583), because GPS drift splits one person into several clusters: the simulation ignored exactly the phenomenon that decides the result.

## 7.4 Cross-Cutting Argument: Flight Data Help All Three Stages

- **Detection:** altitude tells how many pixels a person will cover, so the frame can be downscaled to the main model's range; on 4K SeaDronesSee this raises its AP50 with tiling from 0.235 to 0.531 (Table 7.4; mean of three seeds 0.4631, and the gain is significant in all three seeds at IoU 0.3).
- **Speed:** the same downscaling cuts the tiles of a 4K frame at about 40 m from 32 to 6 and the median time in FP16 from 120.57 ms to 77.34 ms (Table 7.7), and altitude and speed set the rate needed (Table 7.9).
- **Confirmation:** GPS and heading link sightings on the ground, confirming people at 2 frames per second where the image tracker breaks (Table 7.10).

The system also depends on its telemetry: worse GPS makes the 95% area insufficient, a compass bias causes false splits, and without telemetry, as in the flood test set, downscaling cannot be applied.

## 7.5 Error Analysis and Flight Band

**By video**, every flood video has many missed people: the main model does best on hue (0.471) and worst on washington (0.094), the video with the largest people. **The size that matters is the size at the network input**: with the full-image pass a 1080p frame is shrunk by 0.667 and a 480p frame enlarged by 1.499, and measured in network pixels the main model's recall rises steadily from 0.026 at 4–6 px to 0.379 at 23–32 px. The main model misses 105 of the 115 flood people below 8 px at the network input. With the full-image pass at 1280, a 4K, a 1080p and a 720p camera put the person at the same size in front of the network: **the better camera is wasted**; only tiling turns resolution into altitude.

**A flight band over obstacles.** Combining the good ranges of Section 7.1.3 with obstacle heights (14 m distribution poles [@tcvn5846_1994], 66 m double-circuit 500 kV towers [@cpuc_transmission], 25 m houses [@tcvn13967_2024], 15 m trees [@bentre2015trees]), an assumed 10 m margin and a 120 m ceiling [@eu2019_947] gives a band of altitudes per configuration (Figure 7.4). For the system's configuration (4K, tiling, downscaling by altitude, main model) the band is **24.0–120.0 m over distribution lines, 25.0–120.0 m over trees, 35.0–120.0 m over houses and 76.0–120.0 m near 500 kV lines** for a 0.5 m person. The full-image pass **cannot clear a 500 kV line** (a 0.5 m person is large enough only up to 52.8 m), and tiling without downscaling has a lower bound set by the model itself (28.2 m). This is a calculation, not a flight test: the range was measured at sea, and the obstacle heights are partly foreign or regulatory bounds.

![**Figure 7.4.** Flight band of the main model for a 0.5 m person, by camera and processing. Bars: altitudes at which the person is in the good range at the network input; solid lines: obstacle heights; dashed lines: obstacle plus an assumed 10 m margin; grey: above the 120 m ceiling. A calculation from measured ranges (`flight_band.md`).](figures/fig7_flight_band.png){width=80%}

## 7.6 System Demonstration

This section measures nothing new; it shows the components running together on a simulated flight over a synthetic flood scene, on real SeaDronesSee video with real telemetry, and with two UAVs reporting to one station (Figure 7.5).

![**Figure 7.5.** Dispatch screen during a scan: scanned area, camera footprint, incidents with their 95% search areas, and the incident list ranked by priority with the reason for each score. Simulated flight with an outage from 60 s to 90 s; the interface is in Vietnamese for local operators.](figures/fig7_9_dispatch_scan.png){width=80%}

## 7.7 Comparison with Prior Work

Published numbers use other datasets, splits and hardware, so the comparison is about direction.

- **Tiling and resizing by altitude.** SAHI [@akyon2022sahi], @messmer2022adaptive and @ahmed2025altitude report gains; here tiling matters only on 4K frames, and resizing by altitude helps the main model but not the base model, so the benefit depends on the size range the detector learned, in line with TinyPerson [@yu2020scalematch] and SNIP [@singh2018snip]. Combining two models by size range applies SNIP's rule with two ready-made models, and repairs the large people lost by fine-tuning on new data alone [@li2018lwf].
- **Generated versus real training data.** Pasting small objects raises AP on COCO [@kisantal2019augsmall], but here pasted and composed people did not transfer to real ones, as surveys warn [@cheng2023sodsurvey], while real search-and-rescue images [@bozicstulic2019heridal; @broyles2022wisard] did.
- **IoU on tiny objects** is very sensitive to small location errors [@xu2022nwd]; the thesis sees this in evaluation (AP below 8 px from 0.167 at IoU 0.5 to 0.339 at IoU 0.3).
- **Frame rate and tracking.** ByteTrack degrades at low frame rates [@feng2024framot]; the thesis measures the same failure on UAV video and repairs it with telemetry rather than learned appearance, agreeing with world-coordinate association for vehicles [@wang2025middtd].
- **INT8** keeps mAP but moves the best confidence threshold down [@ngo2026drowning] and hurts objects below 12 px most [@johannsen2026int8]; the thesis measures the same pattern by person size.
- **Domain shift and missing labels.** Detection drops on visually distinct, label-scarce domains [@oza2024udasurvey], and missing labels lower confidence more than ranking [@wu2019softsampling]; the flood set shows both.

## 7.8 Requirements Verification

**Table 7.13.** Verification of the requirements of Tables 3.2 and 3.3.

| Status | Requirements | Evidence |
|------------------------|---------------------------|-------------------------------------------------|
| Met | FR1–FR8, FR10, FR11, FR13, FR14; NFR4, NFR5, NFR7, NFR8 | Tests (Section 5.3) and Sections 7.1–7.3; FR3 only when GPS is no worse than assumed |
| Met in simulation | NFR3 | No alert lost or duplicated in any simulated outage (Section 7.3.3) |
| Implemented, not evaluated with users | FR9, FR12, NFR9 | Priority reasons, rescue-team tools and crops on the dispatch screen |
| Partly met | NFR1, NFR6 | No model detects people reliably below about 6–8 px; the ground part installs without PyTorch, but installation on a Jetson was not possible |
| Not verified | NFR2 | The selected configuration exceeds 8 frames per second on the T4; weak Jetson devices fall short when flying low, by estimate (Table 7.8) |

Of the 23 requirements, 17 are met (one only in simulation), three are implemented but not evaluated with rescue workers, two are partly met and one, throughput on the target device, could not be verified without a Jetson.

## Chapter Summary

- **Research question 1.** Training data and the size at the network input matter most: fine-tuning on urban UAV images raises small-person AP50 strongly, but on the flood set it raises recall, not AP50, and the base model keeps the highest AP50. The main model detects well at 6–45 px and fails on very large people; altitude-based downscaling keeps people in its range on 4K images, a gain that holds in direction across three training seeds (significant in all three at IoU 0.3, in one at IoU 0.5). Of twelve further techniques, three help: combining the two models at 45 px (flood AP50 0.1482 to 0.1681), test-time augmentation with a 1600 px pass (0.148 to 0.177) and real search-and-rescue images in training (a candidate); P2, brightening, frame fusion and generated small people do not.
- **Research question 2.** On the T4, FP16 is 1.833–3.028 times faster than PyTorch with almost no loss; INT8 halves operating recall below 8 px at the same threshold. FP16 with altitude-based downscaling is selected; weak devices fall short when flying low, by estimate.
- **Research question 3.** At 2 frames per second, grouping on ground coordinates alerts more people than image tracking, with more false alerts; an altitude-dependent rate reduces misses low and computation high; the 95% search area holds when GPS is as assumed; link probing loses no alert; merging at the station removes duplicates without dropping alerts.
