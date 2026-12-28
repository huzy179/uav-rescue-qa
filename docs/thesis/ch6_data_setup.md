# Chapter 6. Data and Experimental Setup

> **Draft note (remove in the final document).** English version of `docs/luan_van/chuong4.md`. Numbers come from `data/processed/*/stats*.json` and `docs/results/` (`flood_truoc_khoa.md`, `flood.md`, `sds_det.md`, `afo_E1_E2.md`, `E2c.md`, `E2e.md`, `visdrone_tiled_vs_sahi.md`, `rq3_*.md`), `docs/LABELING.md`. Halved for length; the overview figures were dropped.

## 6.1 Training and Evaluation Data

No UAV flood dataset with person labels large enough for training exists, so public datasets each cover one aspect of flood scenes (Table 6.1). Every dataset is converted to a single person class by class name; VisDrone's `pedestrian` and `people` are merged, and its regions marked impossible to label are kept as **ignore regions**, where a detection counts neither as correct nor as a false alarm.

**Table 6.1.** Training data after conversion to a single person class.

| Dataset | Content | Training part | Role |
|---------------------------|-----------------------------|----------------------|-----------------------|
| VisDrone2019-DET [@zhu2022visdrone] | Urban UAV images, many very small people | 6,471 images, 106,396 people | Small people seen from above |
| AFO [@gasienica2021afo] | Swimmers, boards and boats seen from drones | 2,787 images, 22,272 people | People in water |
| C2A [@nihal2024c2a] | Disaster images with pasted people | 6,129 images, 215,821 people | Experiment with larger people |

**Table 6.2.** Public evaluation sets.

| Set | Images | People | Characteristics |
|---------------------|------------|------------|------------------------------------------------------|
| VisDrone val | 548 | 13,969 | Urban, very small people; used to select weights |
| VisDrone test-dev | 1,610 | 27,382 | As above, not used for selection: main set for small people |
| AFO test | 514 | 6,511 | People in water, same source as training |
| SeaDronesSee val [@varga2022seadronessee] | 317 | 1,055 | 11 4K videos of swimmers at sea, **independent** of training; mostly people above 32 px |

The video part of SeaDronesSee [SeaDronesSee-MOT; @akther2025sdsmot] also gives track IDs and real flight metadata (GPS, altitude, heading, gimbal angles), used for research question 3.

Person size is measured by the **short side** of the box and split into four groups, finer than the COCO convention [@lin2014coco]: below 8 px, 8–16 px, 16–32 px and above 32 px.

## 6.2 Self-Labelled Flood Test Set

The flood test set is the **main set** for conclusions about flood scenes: no public set has flooded roofs, muddy water, debris and people clinging to objects. Appendix A gives the labelling guidelines.

- **Sources.** Aerial flood videos from YouTube and online news, each recorded with its link, resolution and copyright note; only labels and sources are published. Frames are at least 2 s apart, near-duplicates are dropped [dHash; @krawetz2013dhash], at most 30 frames come from one video, and frames without people are kept to measure false alarms.
- **Leakage check.** Every frame was compared with the 16,193 training images: no near-duplicate and no shared video. Two videos of the same flood from the same police department were merged into one source, giving **188 frames from 9 sources**; four of the ten videos are below 1080p.
- **Labelling.** In CVAT [@sekachev2020cvat], by hand without any model, with `person` and `ignore` labels, two attributes (*partly submerged*, *occluded*) and four frame tags (*glare*, *weather*, *blur*, *floating debris*). Two videos (37 frames, 72 people) labelled twice on the same day matched 58 of the 72 people at IoU 0.5; tags agreed less (glare 0.649, floating debris 0.595).
- **Locking.** All files were locked with a SHA-256 [@nist2015sha] manifest (566 files) before any model was run. Labels are not edited afterwards; errors found later are reported as limitations.

**Table 6.3.** Statistics of the locked flood test set. People are binned by the short side of the box.

| Video | Frames | Resolution | People | < 8 px | 8–16 px | 16–32 px | > 32 px | Frames without people |
|--------------------------------|---------|-------------|---------|------|-------|--------|------|----------|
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

One source holds 241 of the 509 people, so pooled numbers are dominated by a few sources. The set has no flight altitude, so altitude-based downscaling cannot be evaluated on it.

## 6.3 Metrics

The evaluation tool was written for this thesis, because the library's mAP is not broken down by size, ignores ignore regions and gives no confidence interval; it is checked with hand-computed examples and against the library's number (less than 1% apart without ignore regions).

- **AP50**, 101-point interpolation, from predictions at confidence 0.001, by size group and overall; also at **IoU 0.3**, because for a 6 px person a 1–2 px error pushes IoU below 0.5.
- **Operating recall and precision** at confidence 0.25, the threshold a deployed system would use.
- **95% confidence intervals** from 1,000 bootstrap resamples [@efron1979bootstrap]; for SeaDronesSee and the flood set the bootstrap draws **whole videos** [@field2007clustered]. Two configurations are compared with a **paired bootstrap** (the same resample for both); a difference is **significant** when its interval excludes 0. Overlapping intervals do not mean equality: the own tiler and SAHI have AP50 intervals of 0.437–0.470 and 0.444–0.477, yet their difference is −0.011 to −0.003. The bootstrap captures the choice of test images, not variation between training seeds.
- **System metrics** (research question 3): **miss rate** (people never alerted), false alerts, duplicate alerts, time to alert, position error and delivery delay.
- **Speed**: median (p50) and 95th percentile (p95) of whole-pipeline latency per frame on the same 100 frames of a 4K video; frames per second are computed from p95.

## 6.4 Experiments

**Table 6.4.** Models and configurations for research question 1. All start from YOLO26s pre-trained on COCO.

| Code | Description |
|---------|-------------------------------------------------------------------------------------------|
| E0 | Base model, 640 px |
| E1 | Base model, 1280 px (**base model**) |
| E2 | Fine-tuned on VisDrone |
| E2c | Fine-tuned on VisDrone and AFO (**main model**) |
| E2e | As E2c, plus C2A |
| E3 | As E2c, plus a P2 detection head |
| E4 | Main model with 640 px tiling, with or without altitude-based downscaling |
| E6 | Images downscaled to many levels: recall versus pixels on the person, and size ranges per model |

**Training.** 1280 px images, batch 8, 55 epochs (E2: 60), seed 0 (the main model also with seeds 1 and 2, Section 7.1.3), default augmentation plus vertical flips. At 640 px, random downscaling removes the labels of many very small people (up to 26.9% at scale 0.5 on VisDrone val), so training stays at 1280 px. The techniques of Section 4.4 start from the main model and are compared with it or with a control branch.

**Research question 2.** No Jetson was available. Speed is measured on a Kaggle Tesla T4 with TensorRT FP16 and INT8, whose **ranking** of configurations transfers to the Jetson platform but whose absolute speed does not, and estimated for Jetson Orin devices by the device timing simulation [profiles from @ultralytics2026jetson, calibrated with the T4].

**Research question 3.** Three real SeaDronesSee-MOT sequences with telemetry compare ground-plane confirmation with ByteTrack. Simulations run the pipeline's own code with 3 seeds; common parameters: 60 s flight, 10 m/s, 2 frames per second, 4K, 82° diagonal field of view, confirmation after 3 sightings within 5 s, 3 m radius.

**Environment.** Training and speed measurements run on Kaggle (Tesla T4, 16 GB); evaluation and simulations on the development machine (RTX 5060 under WSL2), whose times are only compared with each other. TensorRT 10.16 is used because INT8 export does not build with TensorRT 11 on the T4.

## 6.5 Ethical Considerations

The people in the flood videos are victims of real disasters and did not consent to this research. Frames are used only for evaluation, not redistributed or reproduced here, and labels contain only boxes and tags. In operation, the system stores each detected person's position and a crop; the prototype has no access control and an unencrypted link, which a deployment must add. A missed person can cost a life and a false alarm takes a boat away from someone else, so the system supports people rather than replacing them: every alert carries a crop to check and every priority shows its reasons.
