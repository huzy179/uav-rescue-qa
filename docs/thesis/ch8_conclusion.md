# Chapter 8. Conclusion and Future Work

> **Draft note (remove in the final document).** English version of `docs/luan_van/chuong6.md`. This chapter introduces **no new numbers**: each answer summarises Chapter 7, and any number is copied from a Chapter 7 table. **[PENDING DECISION #19]** marks the contributions paragraph, to be finalised in the form the advisor approves. Shortened for length.

This chapter answers the research questions (8.1), states the contributions (8.2), the limitations (8.3) and future work (8.4). No new results are introduced.

## 8.1 Answers to the Research Questions

**Research question 1 (accuracy).** Training data matter most. Fine-tuning on urban UAV images [VisDrone; @zhu2022visdrone] strongly improves small people, adding people in water [AFO; @gasienica2021afo] keeps swimmers, and mixing in disaster images with pasted large people [C2A; @nihal2024c2a] costs small people (Section 7.1.2); a P2 head and tiling help little by comparison on medium-resolution images (Section 7.1.3). What matters is the size of the person at the network input: below 8 px no model in this thesis detects people reliably. Under control on maritime images, the main model with tiling detects people well between 6 and 45 px at the input, poorly at 4–6 px and 45–181 px, and not at all below 4 px or from 181 px, while the base model is good only from 45 px (Section 7.1.7). On 4K images with real altitude, altitude-based downscaling keeps people in that range and compensates for the fine-tuned model's weakness with large people (Section 7.1.4). On the flood test set the prediction failed: fine-tuning significantly raises recall below 16 px but not AP50, because of more false alarms, and the base model keeps the highest AP50 (0.269 versus 0.148; Section 7.1.1). Combining the two models at 45 px raises the main model's AP50 from 0.1482 to 0.1681, significantly, but not to the base model's 0.2688. Glare, blur and debris could not be separated on 188 frames, and on-screen text causes no false alarms (Sections 7.1.5 and 7.1.6). From the same ranges, the selected configuration can fly at 24.0–120.0 m over distribution lines, 35.0–120.0 m over houses and 76.0–120.0 m near 500 kV lines (a calculation, not a flight; Section 7.5).

**Research question 2 (speed).** On a T4 GPU with TensorRT [@nvidia2026tensorrt], FP16 is 1.833–3.028 times faster than PyTorch with almost no loss in accuracy; INT8 adds little speed and, at the same threshold, loses half of the operating recall below 8 px; its own threshold of 0.15, chosen on validation data, reduces the loss from 0.109 to 0.033 (Section 7.2). The selected configuration is FP16 with altitude-based downscaling, which both increases accuracy and reduces the tiles of a 4K frame at about 40 m from 32 to 6; the slowest stage left is resizing on the CPU. By simulation estimate, the Jetson Orin NX and Orin Nano Super process only 4 frames per second at 30–50 m, where the highest rate is needed; at high altitude 2 frames per second are enough for every device.

**Research question 3 (system).** When few frames per second are processed, grouping detections on ground coordinates alerts at least as many people as image tracking on three real sequences (clearly more on one) and misses fewer in simulation, at the price of more false alerts; at 10 frames per second image tracking catches up with far fewer false alerts (Section 7.3.2). Computing the rate from altitude and speed reduces misses when flying low and computation when flying high (Section 7.3.1). The 95% search area contains the person when GPS is no worse than assumed (Section 7.3.3), the outbox loses no alert in any simulated outage, its delay being the outage itself (Section 7.3.4), and merging at the station removes duplicate alerts without dropping any (Section 7.3.5). Most of these results come from simulation.

**Cross-cutting argument.** Flight data help at all three stages: choosing the image scale, reducing computation, and confirming people at low rates (Section 7.4). The same dependence is the system's weak point: without telemetry, as in the flood test set, these benefits disappear.

## 8.2 Contributions

1. A self-labelled UAV flood evaluation set and an evaluation by person size with confidence intervals by video: 188 frames from 9 sources, 509 people (88 below 8 px, 205 between 8 and 16 px), locked with a hash before any model was run.
2. A size-aware detection pipeline built on measured size ranges: the range in which each model detects people well, poorly or not at all; altitude-based frame downscaling that keeps people in that range, measured for accuracy and cost together (a direction with prior work, Section 2.2); combining two models by person size when altitude is unknown; and a flight band over common obstacles.
3. A measurement of ground-plane confirmation versus image-space tracking when few frames are processed, for search and rescue.

In addition: a complete system from video to map, simulators for flight, network and device timing, and open-source code with automated tests.

## 8.3 Limitations

- **Small flood set, one annotator.** 188 frames from 9 sources give wide intervals; public flood videos have no altitude, so downscaling could not be evaluated on floods. One frame with a visible crowd has no labels, found after locking and reported with a sensitivity analysis (Section 7.1.1); there was no independent relabelling and there are no ignore regions.
- **No real flights and no edge device.** Speed is compared only relatively on a T4, weak devices are estimated, and confirmation and delivery rest mostly on simulation and three maritime sequences. A simulation can miss the phenomenon that decides the result: counting people by group was better in simulation but worse on real video (Section 7.3.5).
- **Size ranges from one maritime set.** The ranges, the combination threshold and the flight band come from SeaDronesSee, with people made smaller by downscaling; the flight band uses obstacle heights that are partly foreign or regulatory bounds rather than measured heights, an assumed margin and an unconfirmed ceiling.
- **One seed** for most training experiments; no comparison across model generations.
- **Geometry:** nadir camera, flat water and an undistorted lens are assumed.
- **A closed incident absorbs new alerts** within 5 m and 300 s, so a second person found there is not brought back to the operator's attention by itself (Appendix E).
- **No evaluation with users, no security.** The screens were not tested with rescue workers; the link is neither authenticated nor encrypted, and crops have no access control (Section 6.6).
- **Data licences:** flood videos are copyrighted, so only labels and sources are published; AFO is non-commercial, so the main model inherits this restriction.

## 8.4 Future Work

- Measure on a real Jetson, including power and throttling, and recalibrate the timing simulation.
- Extend the flood set, especially with telemetry, to evaluate downscaling on flood scenes.
- Train the main model with public search-and-rescue images on three seeds and test it on a new flood set: one seed fine-tuned with 1,000 such images raised AP50 on held-out search-and-rescue images from 0.1619 to 0.3618 without losing small people elsewhere, but its false alarms on flood frames without people rose from 0.083 to 0.167 per frame, not significantly.
- Reduce the false alarms of fine-tuned models on flood images: a confidence threshold chosen on a separate flood set, or flood images without people as negative training examples. A first attempt at negative examples was stopped before the negative arm was trained: continuing to fine-tune the main model without them already lowered its validation mAP50 from 0.782 to 0.77729 (0.766 with the library's default schedule), so the comparison needs a full training run from the pre-trained weights.
- Resize frames on the GPU of the edge device, the slowest stage of the selected configuration.
- Calibrate the confidence scales of the two models before combining them; choosing one model per frame from altitude alone was tried on SeaDronesSee-MOT and did not differ from the main model.
- Instead of fixed brightening, which did not help, train with brightness augmentation or an enhancement module learned jointly with the detector [@liu2022iayolo]; fusion over a short window of frames did not help because misses persist, so multi-frame information is better used inside the network (feature aggregation over frames), which needs retraining; run test-time augmentation with a larger input size on the ground station for frames that raised an alert; combine thermal and colour images; coordinate several UAVs.
