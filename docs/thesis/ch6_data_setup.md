# Chapter 6. Data and Experimental Setup

> **Draft note (remove in the final document).** English version of `docs/luan_van/chuong4.md`. Numbers come from `data/processed/*/stats*.json` and `docs/results/` (`flood_truoc_khoa.md`, `flood.md`, `sds_det.md`, `afo_E1_E2.md`, `E2c.md`, `E2e.md`, `visdrone_tiled_vs_sahi.md`, `rq3_*.md`), `docs/LABELING.md`, `docs/TECHNICAL.md` §5, 13–16. Shortened for length: labelling details are in Appendix A, two supporting tables in Appendix D.

This chapter describes the data, the metrics and the experiments behind every number in Chapter 7, so that each can be read correctly and reproduced. Figure 6.1 gives an overview.

![**Figure 6.1.** Data, models and evaluation. The models are fine-tuned from the base model on public training data; C2A is used by one variant only. Each research question is answered on its own evaluation data; the self-labelled flood test set is locked before any model is run on it.](figures/fig6_1_data_overview.png){width=100%}

## 6.1 Training Data

No UAV flood dataset with person labels large enough for training has been published, so the thesis combines public datasets, each covering one aspect of flood scenes (Table 6.1). Every dataset is converted to a single person class, selected by class **name** rather than index; VisDrone's `pedestrian` and `people` are merged, and its regions marked impossible to label are kept as **ignore regions**, where a detection counts neither as correct nor as a false alarm. People riding bicycles or motorbikes are labelled as vehicles in VisDrone and are therefore absent, a recorded limitation.

**Table 6.1.** Training data after conversion to a single person class.

| Dataset | Content | Training part | Role |
|---|---|---|---|
| VisDrone2019-DET [@zhu2022visdrone] | Urban UAV images, many very small people; no water | 6,471 images, 106,396 people | Small people seen from above |
| AFO [@gasienica2021afo] | Swimmers, boards and boats on lakes and sea, seen from drones | 2,787 images, 22,272 people | People in water |
| C2A [@nihal2024c2a] | Real disaster images (floods, fires, collapsed buildings) with pasted people | 6,129 images, 215,821 people | Experiment adding larger people (training only) |
| HydroVigilance [@usman2026hydrovigilance] | Swimmers with only the head above muddy river water | 627 training, 179 validation images | Converted but not used (experiment cut for time) |

Person size is measured by the **short side** of the box and split into four groups: below 8 px, 8–16 px, 16–32 px and above 32 px, finer than the COCO convention [@lin2014coco], because most people in UAV flood imagery fall into what COCO calls small. Most people in VisDrone are below 16 px (Table D.1), whereas most people in AFO and SeaDronesSee are above 32 px; C2A images are small and enlarged about three times at 1280 px, making its people larger still.

## 6.2 Evaluation Data

### 6.2.1 Public Evaluation Sets

**Table 6.2.** Public evaluation sets.

| Set | Images | People | Characteristics | Used for |
|---|---|---|---|---|
| VisDrone val | 548 | 13,969 | Urban, very small people; 76 videos | Comparison with other work; biased because weights are selected on it |
| VisDrone test-dev | 1,610 | 27,382 | As above, not used for weight selection | Main table for small people |
| AFO test | 514 | 6,511 | People in water; images from 1280 × 720 to 3840 × 2160 | People in water, same source as the training part |
| AFO test, shared locations removed | 363 | | Two image groups sharing scenes with the training part removed | Checking whether gains come from shared scenes |
| SeaDronesSee val [@varga2022seadronessee] (detection version) | 317 | 1,055 | 11 4K videos of swimmers at sea; median short side 65 px; 976 people above 32 px | People in water, **independent** of the training data; larger people |

For SeaDronesSee, one frame in 15 is taken to reduce near-duplicates, and swimmers with or without a life jacket count as people. Its video part [SeaDronesSee-MOT, used here in a sampled version; @akther2025sdsmot] also provides a track ID for each person and real flight metadata (GPS position, altitude, heading, gimbal angles), used for research question 3.

### 6.2.2 Self-Labelled Flood Test Set

The flood test set is the **main set** for conclusions about flood scenes and one of the contributions of the thesis: none of the public sets has flooded roofs, muddy water, floating debris and people clinging to objects as in real floods. Figure 6.2 summarises how it was built; Appendix A gives the full labelling guidelines.

![**Figure 6.2.** Building the flood test set. Frames are extracted from aerial flood videos, reviewed for leakage and duplicate sources before labelling, labelled by hand without a model, and locked with a SHA-256 manifest; each final configuration is then evaluated on the set once.](figures/fig6_2_flood_set.png){width=100%}

- **Sources and frames.** Aerial flood videos from YouTube and online news, each recorded with its link, date, resolution and copyright note; only labels and sources are published. Frames are at least 2 s apart, near-duplicates are dropped [dHash; @krawetz2013dhash], each video contributes at most 30 frames, and about 10–20% of frames without people are kept to measure false alarms.
- **Review before labelling.** Every frame was compared with the 16,193 training images: no near-duplicate and no shared video. Two videos turned out to be footage of the same flood from the San Angelo police and were merged into one source. The set has **188 frames from 9 sources**; four of the ten videos are below 1080p.
- **Labelling.** In CVAT [@sekachev2020cvat], by hand and without any model, with `person` and `ignore` labels, two person attributes (*partly submerged*, *occluded*) and four frame tags (*glare*, *weather*, *blur*, *floating debris*). Two videos (37 frames, 72 people) were labelled twice on the same day: 58 of the 72 people matched at IoU 0.5, with a median IoU of 0.738; attributes and some tags agreed less (glare 0.649, floating debris 0.595). Because both passes were made on the same day, this is only an indication of consistency.
- **Locking.** All images, labels and tags were locked with a SHA-256 [@nist2015sha] manifest (566 files) before any model was run; the evaluation tool refuses to run if a hash differs. Labels are not edited afterwards: errors found later are reported as limitations. Every parameter (confidence threshold, target person size, number of sightings) is chosen on other datasets, and each final configuration runs on the set once.

**Table 6.3.** Statistics of the flood test set after locking (`docs/results/flood.md`). People are binned by the short side of the box.

| Video | Frames | Resolution | People | < 8 px | 8–16 px | 16–32 px | > 32 px | Frames without people |
|---|---|---|---|---|---|---|---|---|
| duvall-2HE-TIf4Lk0 | 15 | 854×480 | 0 | 0 | 0 | 0 | 0 | 15 |
| hue-BIxBHs0dZ3s | 22 | 1920×1080 | 51 | 2 | 27 | 21 | 1 | 7 |
| hue-short-Ak83K9FSBTY | 23 | 1080×1920 | 35 | 4 | 5 | 16 | 10 | 9 |
| mientrung-short-A-i9t2kJMlU | 23 | 1080×1920 | 0 | 0 | 0 | 0 | 0 | 23 |
| nidarx-flood-1 | 8 | 1920×1080 | 241 | 22 | 116 | 81 | 22 | 0 |
| sanangelo-police | 15 | 1280×720 | 5 | 0 | 0 | 0 | 5 | 13 |
| texas-xBvDRr6vy-k | 15 | 1280×720 | 21 | 3 | 4 | 3 | 11 | 7 |
| thainguyen-6W-QUHCh4ok | 29 | 854×480 | 98 | 57 | 41 | 0 | 0 | 20 |
| vn-tuoitre-1 | 8 | 1920×1080 | 5 | 0 | 3 | 2 | 0 | 6 |
| washington-D4xd0xNP9Gg | 30 | 1920×1080 | 53 | 0 | 9 | 13 | 31 | 9 |
| **Total** (9 sources, 10 videos) | 188 | | 509 | 88 | 205 | 136 | 80 | 109 |

One source contributes 241 of the 509 people in only 8 frames and two videos contain no person, so pooled numbers are dominated by a few sources; this is one reason for the bootstrap by source below. The set has no flight altitude, so altitude-based downscaling cannot be evaluated on it.

## 6.3 Metrics

### 6.3.1 Detection Accuracy

The evaluation tool was written for this thesis, because the training library's mAP is not broken down by person size, ignores ignore regions and has no confidence interval. It is checked with hand-computed examples and against the library's number (less than 1% apart without ignore regions). The conventions are fixed for all experiments:

- **AP50**, 101-point interpolation, from predictions at confidence 0.001 with at most 1,000 boxes per image, by person size group and overall.
- **IoU 0.3 in addition to 0.5**: for a 6 px person an error of 1–2 px pushes IoU below 0.5 although the detection is in the right place.
- **Operating recall and precision** at confidence 0.25, the threshold a deployed system would use.

### 6.3.2 Uncertainty

Every metric comes with a 95% confidence interval from 1,000 bootstrap resamples [@efron1979bootstrap] of images. Images from the same video share scene and altitude, so for SeaDronesSee (11 videos) and the flood set (9 sources) the bootstrap draws whole videos [@field2007clustered]; on VisDrone val the interval is 0.034 wide when resampling images and 0.061 when resampling videos. Two configurations are compared with a **paired bootstrap**:

```
repeat 1,000 times:
    draw n images (or n videos) with replacement, the same sample for A and B
    difference = metric of B on the sample − metric of A on the sample
95% confidence interval of the difference = 2.5th and 97.5th percentiles
```

A difference is significant when its interval does not contain 0. Overlapping individual intervals do not mean equality: the own tiler and SAHI [@akyon2022sahi] have AP50 intervals of 0.437–0.470 and 0.444–0.477, yet their difference is −0.011 to −0.003. The bootstrap captures the choice of test images, not variation between training seeds.

### 6.3.3 System Metrics and Speed

Research question 3 matches each alert to the nearest real person within 10 m and reports: **miss rate** (people without any alert until 10 s after leaving the frame), **false alarms per minute**, **wrong merges and splits**, **time to alert**, **position error** (with the share of people inside the alert's 1σ radius and 95% search area), **delivery delay**, **loss rate** and **bytes per alert**.

Speed is measured per pipeline stage. On the T4 every configuration processes the same 100 frames of a 4K video with real telemetry; the median (p50) and 95th percentile (p95) of frame latency are reported, and frames per second are computed from p95. TensorRT engines are built for 1280 px (full image) and 640 px (tiles); INT8 is calibrated on 640 px tiles from the validation images used to select weights. Times on the development machine are used only to compare configurations on the same machine.

## 6.4 Experiments

### 6.4.1 Research Question 1: Detecting Small People

All models start from YOLO26s [@ultralytics2026yolo26] pre-trained on COCO. Table 6.4 defines the codes used in Chapter 7.

**Table 6.4.** Experiments for research question 1.

| Code | Description | Question it answers |
|---|---|---|
| E0 | Base model, images resized to 640 px | Starting point when used as usual |
| E1 | Base model, 1280 px images | How much input resolution helps |
| E2 | Fine-tuned on VisDrone | How much fine-tuning on UAV images helps compared with the COCO model |
| E2c | Fine-tuned on VisDrone and AFO (**main model**) | Whether adding people in water keeps performance on water scenes |
| E2e | As E2c, plus C2A | Whether adding larger people fixes the weakness with large people |
| E3 | As E2c, plus a P2 detection head | Whether a higher-resolution detection level helps very small people, and whether it is worth the cost |
| E4 | Main model with 640 px tiling, 20% overlap | Whether tiling helps when the image is really large |
| | E4 with altitude-based downscaling | Bringing people to the size the model handles best, using flight altitude |
| E5 | As E2c but with YOLO11s | Whether results depend on the model generation. **Not run** (cut for time); recorded as a limitation |
| E6 | Images downscaled to many levels; recall versus pixels on the person | How high the UAV can fly while people remain detectable |
| | E6 predictions re-read per person: detection level, share of the frame, very large people | Between which sizes each model detects well, poorly or not at all, and whether very large people are missed |
| | E1 and E2c combined by person size at the network input | Whether the base model can cover the main model's weakness with large people without retraining |

**Training.** 1280 px images, batch size 8, 55 epochs (E2: 60), seed 0, default augmentation plus vertical flipping. Images are kept at 1280 px because at 640 px random downscaling removes the labels of many very small people (up to 26.9% when downscaling by 0.5 on VisDrone val). Weights are selected on VisDrone val plus AFO val, so the main table for small people uses VisDrone test-dev.

**Evaluation.** Full image at 1280 px, except for tiled configurations, which use the own batched tiler. Altitude-based downscaling brings an expected 0.5 m person to about 10 px before tiling (Section 4.4).

**Size-aware analyses.** Four analyses re-read stored predictions and run no model: (i) *size ranges*, classifying each person as found, near miss, partly detected or missed, with the levels good (recall ≥ 0.5), poor (0.1 to below 0.5) and not detected fixed before computing; (ii) *combining two models by person size*, with the threshold chosen on SeaDronesSee val and then applied once to VisDrone test-dev and the flood test set; (iii) *on-screen text*, with text regions marked on the frames before predictions were opened; (iv) *flight band*, a calculation from the measured ranges, the camera geometry and sourced obstacle heights (Section 4.4.3).

### 6.4.2 Research Question 2: Speed on the Edge Device

No Jetson was available. Research question 2 is answered by measurement on a Kaggle Tesla T4 with TensorRT [@nvidia2026tensorrt] in FP16 and INT8, whose **ranking** of configurations transfers to the Jetson platform but whose absolute speed does not, and by a **device timing simulation** with Jetson Orin profiles estimated from Ultralytics' published benchmarks [@ultralytics2026jetson] and calibrated with the T4 measurements. Every simulated number is called an estimate.

### 6.4.3 Research Question 3: Confirmation, Geolocation and Alert Delivery

Flood videos from the internet carry no positions of people, so two other sources are used. **Real SeaDronesSee-MOT video** with track IDs and telemetry compares ground-plane confirmation with ByteTrack [@zhang2022bytetrack], with and without camera motion compensation; a person is eligible when seen in at least 3 processed frames. **Simulation** runs the pipeline's own code with simulated flights, people on the water, Gauss–Markov GPS noise with a 30 s correlation time, compass and altitude biases and an unreliable network; detection follows the main model's measured recall by person size. Each combination runs with 3 seeds (grids in Table D.2). Common parameters: 60 s flight, 10 m/s, 2 frames per second, 4K, 82° diagonal field of view, confirmation after 3 sightings within 5 s, 3 m grouping radius.

## 6.5 Environment and Reproducibility

Training and the main speed measurements run on Kaggle (Tesla T4, 16 GB); evaluation and simulations run on the development machine (RTX 5060 under WSL2). The C2A run exceeded the 12-hour session limit and was resumed with its optimiser state and schedule. Library versions are pinned exactly (Python 3.12, PyTorch 2.14, Ultralytics 8.4.174 on the development machine; TensorRT 10.16 on Kaggle, because INT8 export does not build with TensorRT 11 on the T4). Every run writes a provenance file with the command, parameters, versions, weight hash and commit (Section 5.3); time comes from frame timestamps and every random element uses a fixed seed, so simulations are exactly repeatable. Every training experiment used a single seed (seed 0) because of the GPU budget; the planned extra seeds were not run (Section 8.3).

## 6.6 Ethical Considerations

**Images of real people.** The people in the flood videos are victims of real disasters and did not consent to this research. Frames are used only for evaluation, not redistributed or reproduced here, and labels contain only boxes, attributes and tags, with no attempt to identify anyone. No human participants took part in the research.

**Personal data in operation.** The system sends each detected person's position and a small crop to the ground station, which stores them. The prototype has no access control, no retention limit and an unencrypted link (Section 3.3); a deployment must add these and follow the applicable data protection rules.

**Consequences of errors.** A missed person can cost a life, and a false alarm takes a boat away from someone else. The system supports people rather than replacing them: every alert carries a crop to check, every priority shows its reasons, and the visiting order is only a suggestion. Every simulated or estimated number is labelled as such.

## Chapter Summary

The thesis trains on public datasets and evaluates on four public sets and one self-labelled flood test set (188 frames, 509 people, 9 sources), locked with a hash before any model was run. Accuracy is measured by person size at two IoU thresholds, with bootstrap confidence intervals that resample whole videos and paired comparisons. System stages are measured on real video with tracks and in simulations running the pipeline's own code; speed is measured on a T4 and simulated for Jetson devices.
